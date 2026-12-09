"""Money tied to bookings: debts, settlements and refunds (RF-26, RF-39, RF-48, RF-54).

Every figure is computed from valid movements (not voided):
- debt of a booking = charge - payment - settlement, never below zero (decision of 2026-12-09);
- refund due = cancelled booking with a payment, no charge and no refund yet (RF-48).
"""

import datetime
from dataclasses import dataclass
from decimal import Decimal

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from audit.services import log_action
from bookings.models import Booking, Movement, Strike
from bookings.services.booking import booking_money_snapshot
from bookings.services.sanctions import withdraw_active_strike
from common.errors import DomainError
from notifications.models import Notification
from notifications.services import booking_params, notify

ZERO = Decimal("0")


def _valid_amounts(booking):
    """Amount of each valid movement of the booking, by kind (at most one per kind)."""
    return dict(
        Movement.objects.filter(booking=booking, voided_at__isnull=True).values_list("kind", "amount")
    )


def _debt(amounts):
    charge = amounts.get(Movement.Kind.CHARGE)
    if charge is None:
        return ZERO
    paid = amounts.get(Movement.Kind.PAYMENT, ZERO) + amounts.get(Movement.Kind.SETTLEMENT, ZERO)
    return max(charge - paid, ZERO)


def _refund(booking, amounts):
    if booking.status not in Booking.CANCELLED_STATUSES:
        return None
    if Movement.Kind.CHARGE in amounts or Movement.Kind.REFUND in amounts:
        return None
    return amounts.get(Movement.Kind.PAYMENT)


def booking_debt(booking):
    """What the member still owes for this booking (RF-26)."""
    return _debt(_valid_amounts(booking))


def refund_amount(booking):
    """The cash to give back for this booking, or None if nothing is due (RF-48)."""
    return _refund(booking, _valid_amounts(booking))


def _amounts_by_booking(**filters):
    """Valid movements matching the filters, grouped by booking."""
    by_booking = {}
    for booking_id, kind, amount in Movement.objects.filter(voided_at__isnull=True, **filters).values_list(
        "booking_id", "kind", "amount"
    ):
        by_booking.setdefault(booking_id, {})[kind] = amount
    return by_booking


def _debt_rows(bookings, amounts):
    """(booking, amount) for each booking with an open debt, in the order of the bookings."""
    return [(booking, debt) for booking in bookings if (debt := _debt(amounts[booking.pk])) > 0]


def _refund_rows(bookings, amounts):
    """(booking, amount) for each booking with cash to give back, in the order of the bookings."""
    return [(booking, refund) for booking in bookings if (refund := _refund(booking, amounts[booking.pk]))]


def _member_bookings(amounts):
    return Booking.objects.filter(pk__in=amounts).select_related("court").order_by("start")


def _all_bookings(amounts):
    """Bookings of every member, by surname and name, then by date."""
    return (
        Booking.objects.filter(pk__in=amounts)
        .select_related("member", "court")
        .order_by("member__last_name", "member__first_name", "member_id", "start")
    )


def open_debts(member):
    """(booking, amount) for each booking of the member with an open debt, oldest first (RF-46)."""
    amounts = _amounts_by_booking(member=member)
    return _debt_rows(_member_bookings(amounts), amounts)


def member_debt(member):
    """Total debt of the member (RF-26)."""
    return sum((amount for _, amount in open_debts(member)), ZERO)


def refunds_due(member):
    """(booking, amount) for each booking of the member with cash to give back (RF-48)."""
    amounts = _amounts_by_booking(member=member)
    return _refund_rows(_member_bookings(amounts), amounts)


def all_open_debts():
    """Open debts of every member, blocked or deactivated too (RF-26, RF-40)."""
    charged = Movement.objects.filter(kind=Movement.Kind.CHARGE, voided_at__isnull=True).values("booking_id")
    amounts = _amounts_by_booking(booking_id__in=charged)
    return _debt_rows(_all_bookings(amounts), amounts)


def all_refunds_due():
    """Refunds to give back to every member (RF-48)."""
    amounts = _amounts_by_booking(booking__status__in=Booking.CANCELLED_STATUSES)
    return _refund_rows(_all_bookings(amounts), amounts)


# Cash that changes hands at the bar; charges are not cash (RF-56).
CASH_KINDS = [Movement.Kind.PAYMENT, Movement.Kind.SETTLEMENT, Movement.Kind.REFUND]


@dataclass(frozen=True)
class DailyTakings:
    rows: list
    payments: Decimal
    settlements: Decimal
    refunds: Decimal

    @property
    def total(self):
        """Cash total of the day: payments + settlements - refunds (RF-56)."""
        return self.payments + self.settlements - self.refunds


def _start_of_day(day):
    return timezone.make_aware(datetime.datetime.combine(day, datetime.time.min), timezone.get_default_timezone())


def daily_takings(day):
    """Valid cash movements recorded on one Italian date, with their totals (RF-56, RNF-03)."""
    rows = list(
        Movement.objects.filter(
            kind__in=CASH_KINDS,
            voided_at__isnull=True,
            created_at__gte=_start_of_day(day),
            created_at__lt=_start_of_day(day + datetime.timedelta(days=1)),
        )
        .select_related("member", "booking__court")
        .order_by("created_at", "pk")
    )
    sums = {kind: sum((movement.amount for movement in rows if movement.kind == kind), ZERO) for kind in CASH_KINDS}
    return DailyTakings(
        rows=rows,
        payments=sums[Movement.Kind.PAYMENT],
        settlements=sums[Movement.Kind.SETTLEMENT],
        refunds=sums[Movement.Kind.REFUND],
    )


def notify_if_debt_opened(booking):
    """Tell the member when an amount of this booking goes to debt (RF-26)."""
    debt = booking_debt(booking)
    if debt > 0:
        notify(booking.member_id, Notification.Kind.DEBT_OPENED, amount=debt, **booking_params(booking))


def _lock(actor, booking):
    """Only the admin handles money. Lock order user -> booking (RNF-04)."""
    if not actor.is_admin:
        raise PermissionDenied
    User.objects.select_for_update().get(pk=booking.member_id)
    return Booking.objects.select_for_update(of=("self",)).select_related("court").get(pk=booking.pk)


@transaction.atomic
def register_settlement(actor, booking):
    """The member pays the whole debt of one booking in cash (RF-54); its strike is removed (RF-39)."""
    booking = _lock(actor, booking)
    debt = booking_debt(booking)
    if debt <= 0:
        raise DomainError("no_debt_to_settle")
    before = booking_money_snapshot(booking)
    Movement.objects.create(
        member_id=booking.member_id, booking=booking, kind=Movement.Kind.SETTLEMENT, amount=debt, created_by=actor
    )
    # The account stays blocked until the admin unblocks it (RF-39, RF-29).
    strike = withdraw_active_strike(booking, Strike.RemovalCause.SETTLEMENT)
    log_action(actor, "settlement_registered", booking, before=before, after=booking_money_snapshot(booking))
    if strike is not None:
        notify(
            booking.member_id,
            Notification.Kind.STRIKE_REMOVED,
            still_blocked=booking.member.is_blocked,
            **booking_params(booking),
        )
    return booking


@transaction.atomic
def register_refund(actor, booking):
    """The admin gives the cash back for a paid booking cancelled without a charge (RF-48)."""
    booking = _lock(actor, booking)
    amount = refund_amount(booking)
    if amount is None:
        raise DomainError("no_refund_due")
    before = booking_money_snapshot(booking)
    Movement.objects.create(
        member_id=booking.member_id, booking=booking, kind=Movement.Kind.REFUND, amount=amount, created_by=actor
    )
    log_action(actor, "refund_registered", booking, before=before, after=booking_money_snapshot(booking))
    return booking
