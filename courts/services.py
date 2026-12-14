"""Admin actions on prices and court blocks (RF-05, RF-14)."""

from django.db import transaction

from bookings.models import Booking, SystemReason
from bookings.services.booking import cancel_by_system
from common.clock import now
from common.errors import DomainError
from courts.models import Court, CourtBlock, CourtType


@transaction.atomic
def set_price(actor, court_type, price):
    """New price for every court of this type; existing bookings keep theirs (RF-05)."""
    court_type = CourtType.objects.select_for_update().get(pk=court_type.pk)
    court_type.price = price
    court_type.save()
    return court_type


@transaction.atomic
def block_court(actor, court, start, end):
    """Make the court unbookable from `start` to `end` and cancel the bookings not started yet (RF-14).

    Return the block and the list of bookings it cancelled, so the admin can be told how many.
    """
    # Same lock as create_booking: a booking and a block on this court cannot cross (RNF-04).
    court = Court.objects.select_for_update().get(pk=court.pk)
    if start <= now():
        raise DomainError("slot_in_past")
    block = CourtBlock.objects.create(court=court, start=start, end=end)
    overlapping = Booking.objects.filter(court=court, start__lt=end, end__gt=start)
    cancelled = cancel_by_system(overlapping, SystemReason.COURT_BLOCKED)
    return block, cancelled


@transaction.atomic
def remove_block(actor, block):
    """The court is bookable again; cancelled bookings stay cancelled (RF-14)."""
    Court.objects.select_for_update().get(pk=block.court_id)
    CourtBlock.objects.filter(pk=block.pk).delete()
