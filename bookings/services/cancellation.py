"""Cancellations by the member and by the admin (specifiche-tecniche, section 3; RF-15 - RF-20)."""

import datetime

from django.core.exceptions import PermissionDenied
from django.db import transaction

from accounts.models import User
from audit.services import log_action
from bookings.models import ADMIN_REASON_MAX_LENGTH, Booking
from bookings.services.booking import booking_snapshot
from common.clock import now
from common.errors import DomainError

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
def cancel_booking(actor, booking, reason=""):
    """Cancel `booking` as `actor`, member or admin.

    Member: only own bookings, without a reason, 2 hours or more before the start -> cancelled.
    Admin: until the end of the slot, with an optional reason -> cancelled before the last 2 hours,
    admin_cancelled afterwards (RF-17, RF-19). Charge and strike of RF-17 arrive with piece 5.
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

    before = booking_snapshot(booking)
    booking.status = status
    booking.cancelled_by = actor
    booking.cancelled_at = now()
    booking.admin_reason = reason
    booking.save()
    if by_admin:
        log_action(actor, "booking_cancelled", booking, before=before, after=booking_snapshot(booking))
    return booking
