"""Cancellations by the member and by the admin (specifiche-tecniche, section 3; RF-15 - RF-20)."""

import datetime

from django.core.exceptions import PermissionDenied
from django.db import transaction

from accounts.models import User
from audit.services import log_action
from bookings.models import ADMIN_REASON_MAX_LENGTH, Booking, Movement, Strike
from bookings.services.booking import booking_money_snapshot
from bookings.services.payments import notify_if_debt_opened
from bookings.services.sanctions import block_if_second_strike, record_strike
from common.clock import now
from common.errors import DomainError
from notifications.models import Notification
from notifications.services import booking_params, notify

# Members cancel for free while 2 hours or more are left before the start (RF-15, RF-16).
FREE_CANCELLATION_NOTICE = datetime.timedelta(hours=2)


def is_free_cancellation(booking):
    """True while 2 hours or more are left before the start: exactly 2 hours still counts (RF-15)."""
    return booking.start - now() >= FREE_CANCELLATION_NOTICE


def member_can_cancel(booking):
    """The member may cancel: booked, paid or offered, and 2 hours or more before the start."""
    return booking.status in Booking.ACTIVE_STATUSES and is_free_cancellation(booking)


def admin_can_cancel(booking):
    """The admin may cancel: booked, paid or offered, and the slot has not ended yet (RF-19)."""
    return booking.status in Booking.ACTIVE_STATUSES and now() < booking.end


@transaction.atomic
def cancel_booking(actor, booking, reason="", charge=False, strike=False):
    """Cancel `booking` as `actor`, member or admin.

    Member: only own bookings, without a reason, 2 hours or more before the start -> cancelled.
    Admin: until the end of the slot, with an optional reason -> cancelled before the last 2 hours,
    admin_cancelled afterwards (RF-17, RF-19). Only for admin_cancelled the admin chooses whether to
    charge the price (not for offered bookings) and whether to add a strike.
    Raises DomainError with the code of the broken rule.
    """
    reason = reason.strip()
    by_admin = actor.is_admin
    if not by_admin and (actor.pk != booking.member_id or reason):
        # Members cancel only their own bookings, and without a reason (RF-18).
        raise PermissionDenied
    if len(reason) > ADMIN_REASON_MAX_LENGTH:
        raise ValueError(f"The reason is longer than {ADMIN_REASON_MAX_LENGTH} characters.")

    # Lock order user -> booking; read the status again after the lock (RNF-04).
    User.objects.select_for_update().get(pk=booking.member_id)
    booking = Booking.objects.select_for_update(of=("self",)).select_related("court").get(pk=booking.pk)

    if booking.status not in Booking.ACTIVE_STATUSES:
        raise DomainError("invalid_transition")
    free = is_free_cancellation(booking)
    if by_admin:
        if now() >= booking.end:
            raise DomainError("invalid_transition")
        status = Booking.Status.CANCELLED if free else Booking.Status.ADMIN_CANCELLED
    else:
        if not free:
            raise DomainError("too_late_to_cancel")
        status = Booking.Status.CANCELLED

    late = status == Booking.Status.ADMIN_CANCELLED
    if (charge or strike) and not late:
        raise ValueError("Charge and strike can be chosen only when the admin cancels in the last 2 hours.")
    if charge and booking.status == Booking.Status.OFFERED:
        # Nothing to charge on an offered booking (decision of 2026-12-09).
        raise ValueError("An offered booking cannot be charged.")

    before = booking_money_snapshot(booking)
    booking.status = status
    booking.cancelled_by = actor
    booking.cancelled_at = now()
    booking.admin_reason = reason
    booking.save()
    if charge:
        # On a paid booking the payment covers the charge: no debt and no refund (RF-17, RF-48).
        Movement.objects.create(
            member_id=booking.member_id,
            booking=booking,
            kind=Movement.Kind.CHARGE,
            amount=booking.price,
            created_by=actor,
        )
    new_strike = record_strike(booking, Strike.Kind.LATE_CANCELLATION) if strike else None
    if by_admin:
        log_action(actor, "booking_cancelled", booking, before=before, after=booking_money_snapshot(booking))
        notify(booking.member_id, Notification.Kind.BOOKING_CANCELLED, reason=reason, **booking_params(booking))
    if charge:
        # A paid booking has no debt: the payment covers the charge (RF-17).
        notify_if_debt_opened(booking)
    if new_strike is not None:
        block_if_second_strike(actor, booking.member_id, new_strike)
    return booking
