"""Strikes, blocking at the second strike and unblocking (RF-27 - RF-29, RF-39, RF-52)."""

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from accounts.services import member_snapshot
from audit.services import log_action
from bookings.models import Booking, Strike, SystemReason
from bookings.services.booking import cancel_by_system
from common.clock import now
from notifications.models import Notification
from notifications.services import booking_params, notify

STRIKES_TO_BLOCK = 2


def active_strikes(member):
    """Strikes not removed yet. They never expire (RF-29)."""
    return Strike.objects.filter(member=member, removed_at__isnull=True)


def record_strike(booking, kind):
    """Record a strike for the booking's member. Then call block_if_second_strike().

    Call it inside the caller's transaction, after locking the member's row.
    """
    return Strike.objects.create(member_id=booking.member_id, booking=booking, kind=kind)


def block_if_second_strike(actor, member_id, new_strike=None):
    """With 2 active strikes the account is blocked (RF-28); a blocked account only records the strike.

    `new_strike` is the strike just recorded, if any: when it is the only active one on an account
    not blocked, the member gets the first-strike warning (RF-27).
    """
    member = User.objects.select_for_update().get(pk=member_id)
    if member.is_blocked:
        return
    active = active_strikes(member).count()
    if active >= STRIKES_TO_BLOCK:
        _block(actor, member)
    elif new_strike is not None and active == 1:
        notify(
            member,
            Notification.Kind.FIRST_STRIKE,
            strike_kind=new_strike.kind,
            **booking_params(new_strike.booking),
        )


def _block(actor, member):
    """The member can no longer book; bookings not started yet are cancelled by the system (RF-28)."""
    before = member_snapshot(member)
    member.is_blocked = True
    member.save()
    log_action(actor, "user_blocked", member, before=before, after=member_snapshot(member))
    notify(member, Notification.Kind.ACCOUNT_BLOCKED)
    admin = User.objects.filter(role=User.Role.ADMIN).first()
    if admin is not None:
        notify(
            admin,
            Notification.Kind.MEMBER_BLOCKED,
            member_id=member.pk,
            name=f"{member.first_name} {member.last_name}",
            card_code=member.card_code,
        )
    cancel_by_system(Booking.objects.filter(member=member), SystemReason.ACCOUNT_BLOCKED, actor)


def withdraw_strike(strike, cause):
    """Mark an active strike as removed. Removing a strike never unblocks the account (RF-29)."""
    strike.removed_at = now()
    strike.removal_cause = cause
    strike.save()


def withdraw_active_strike(booking, cause):
    """Remove the booking's active strike, if any. Returns it, or None."""
    strike = Strike.objects.select_for_update().filter(booking=booking, removed_at__isnull=True).first()
    if strike is not None:
        withdraw_strike(strike, cause)
    return strike


def _strike_snapshot(strike):
    return {
        "booking": strike.booking_id,
        "kind": strike.kind,
        "removed_at": strike.removed_at and timezone.localtime(strike.removed_at),
        "removal_cause": strike.removal_cause,
    }


@transaction.atomic
def remove_strike(actor, strike):
    """The admin removes a strike by hand; the account stays blocked (RF-52)."""
    if not actor.is_admin:
        raise PermissionDenied
    User.objects.select_for_update().get(pk=strike.member_id)
    strike = Strike.objects.select_for_update().get(pk=strike.pk)
    if not strike.is_active:
        return strike
    before = _strike_snapshot(strike)
    withdraw_strike(strike, Strike.RemovalCause.MANUAL)
    log_action(actor, "strike_removed", strike, before=before, after=_strike_snapshot(strike))
    return strike


@transaction.atomic
def unblock_member(actor, member):
    """Only the admin unblocks: active strikes are cleared, the debt stays (RF-29)."""
    if not actor.is_admin:
        raise PermissionDenied
    member = User.objects.select_for_update().get(pk=member.pk)
    if not member.is_blocked:
        return member
    before = member_snapshot(member)
    member.is_blocked = False
    member.save()
    removed = []
    for strike in active_strikes(member).select_for_update().order_by("pk"):
        withdraw_strike(strike, Strike.RemovalCause.UNBLOCK)
        removed.append(strike.pk)
    after = member_snapshot(member) | {"strikes_removed": removed}
    log_action(actor, "user_unblocked", member, before=before, after=after)
    notify(member, Notification.Kind.ACCOUNT_UNBLOCKED)
    return member
