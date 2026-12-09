"""Outcomes of a booking and their correction (RF-21 - RF-25, RF-49 - RF-51)."""

from django.core.exceptions import PermissionDenied
from django.db import transaction

from accounts.models import User
from audit.services import log_action
from bookings.models import Booking, Movement, Strike
from bookings.services.booking import booking_money_snapshot
from bookings.services.payments import notify_if_debt_opened
from bookings.services.sanctions import block_if_second_strike, record_strike, withdraw_active_strike
from common.clock import now
from common.errors import DomainError

S = Booking.Status

OUTCOME_STATUSES = [S.PAID, S.OFFERED, S.NO_SHOW, S.UNPAID]
# Outcomes that need the slot to have started (RF-49); they charge the price and add a strike (RF-24, RF-25).
SANCTIONED = {S.NO_SHOW: Strike.Kind.NO_SHOW, S.UNPAID: Strike.Kind.UNPAID}


def _too_early(booking, status):
    return status in SANCTIONED and now() < booking.start


def _is_settled(booking):
    return Movement.objects.filter(booking=booking, kind=Movement.Kind.SETTLEMENT, voided_at__isnull=True).exists()


def allowed_outcomes(booking):
    """Outcomes the admin can set now on a booked booking, in display order."""
    if booking.status != S.BOOKED:
        return []
    return [status for status in OUTCOME_STATUSES if not _too_early(booking, status)]


def allowed_corrections(booking):
    """Outcomes an existing outcome can be corrected to now (RF-49, RF-50, decision of 2026-12-09)."""
    if booking.status not in OUTCOME_STATUSES:
        return []
    settled = _is_settled(booking)
    return [
        status
        for status in OUTCOME_STATUSES
        if status != booking.status
        and not _too_early(booking, status)
        and not (settled and status not in SANCTIONED)
    ]


def bookings_to_close():
    """Ended bookings still without an outcome, oldest first (Funzioni admin, punto 4)."""
    return Booking.objects.filter(status=S.BOOKED, end__lte=now()).select_related("member", "court").order_by(
        "start", "court"
    )


def to_close_count():
    """How many bookings are waiting for an outcome: the counter in the admin menu."""
    return Booking.objects.filter(status=S.BOOKED, end__lte=now()).count()


def _lock(actor, booking, status):
    if not actor.is_admin:
        raise PermissionDenied
    if status not in OUTCOME_STATUSES:
        raise ValueError(f"Not an outcome: {status}")
    # Lock order user -> booking; read the status again after the lock (RNF-04).
    User.objects.select_for_update().get(pk=booking.member_id)
    return Booking.objects.select_for_update(of=("self",)).select_related("court").get(pk=booking.pk)


def _create(actor, booking, kind):
    Movement.objects.create(
        member_id=booking.member_id, booking=booking, kind=kind, amount=booking.price, created_by=actor
    )


def _void(booking, kind):
    Movement.objects.filter(booking=booking, kind=kind, voided_at__isnull=True).update(voided_at=now())


def _apply(actor, booking, status):
    """Money and strike of a new outcome (RF-22 - RF-25). Offered has none (RF-23).

    Returns the new strike, or None.
    """
    if status == S.PAID:
        _create(actor, booking, Movement.Kind.PAYMENT)
    elif status in SANCTIONED:
        _create(actor, booking, Movement.Kind.CHARGE)
        return record_strike(booking, SANCTIONED[status])
    return None


def _undo(booking, status):
    """Void the money and remove the active strike of the previous outcome."""
    if status == S.PAID:
        _void(booking, Movement.Kind.PAYMENT)
    elif status in SANCTIONED:
        _void(booking, Movement.Kind.CHARGE)
        withdraw_active_strike(booking, Strike.RemovalCause.CORRECTION)


def _save_outcome(actor, booking, status):
    booking.status = status
    booking.outcome_by = actor
    booking.outcome_at = now()
    booking.save()


@transaction.atomic
def set_outcome(actor, booking, status):
    """First outcome of a booked booking: paid or offered at any time, no-show or unpaid after the start."""
    booking = _lock(actor, booking, status)
    if booking.status != S.BOOKED:
        raise DomainError("invalid_transition")
    if _too_early(booking, status):
        raise DomainError("outcome_too_early")
    before = booking_money_snapshot(booking)
    _save_outcome(actor, booking, status)
    new_strike = _apply(actor, booking, status)
    log_action(actor, "booking_outcome_set", booking, before=before, after=booking_money_snapshot(booking))
    notify_if_debt_opened(booking)
    # A new strike may block the account (RF-28), logged after the outcome itself.
    block_if_second_strike(actor, booking.member_id, new_strike)
    return booking


@transaction.atomic
def correct_outcome(actor, booking, status):
    """Replace a wrong outcome: debt and strike follow the new one (RF-50); never unblocks (RF-29)."""
    booking = _lock(actor, booking, status)
    old = booking.status
    if old not in OUTCOME_STATUSES or status == old:
        raise DomainError("invalid_transition")
    if _too_early(booking, status):
        raise DomainError("outcome_too_early")
    if _is_settled(booking) and status not in SANCTIONED:
        # Cash already counted on the day of the settlement (decision of 2026-12-09).
        raise DomainError("outcome_settled")
    before = booking_money_snapshot(booking)
    _save_outcome(actor, booking, status)
    new_strike = None
    if old in SANCTIONED and status in SANCTIONED:
        # Between no-show and unpaid the charge stays; the strike changes kind only while still active.
        # Same debt and same number of strikes: nothing new to tell the member.
        if withdraw_active_strike(booking, Strike.RemovalCause.CORRECTION) is not None:
            record_strike(booking, SANCTIONED[status])
    else:
        _undo(booking, old)
        new_strike = _apply(actor, booking, status)
    log_action(actor, "booking_outcome_corrected", booking, before=before, after=booking_money_snapshot(booking))
    if new_strike is not None:
        notify_if_debt_opened(booking)
    block_if_second_strike(actor, booking.member_id, new_strike)
    return booking
