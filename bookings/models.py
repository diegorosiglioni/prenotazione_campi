from django.conf import settings
from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import DateTimeRangeField, RangeBoundary, RangeOperators
from django.db import models
from django.db.models import F, Func, Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _

from common.clock import now
from courts.models import Court


class TsTzRange(Func):
    """PostgreSQL tstzrange(start, end, '[)'): start included, end excluded."""

    function = "TSTZRANGE"
    output_field = DateTimeRangeField()


class BookingStatus(models.TextChoices):
    """The 8 states of RF-21."""

    BOOKED = "booked", _("Prenotata")
    PAID = "paid", _("Pagata")
    OFFERED = "offered", _("Offerta")
    CANCELLED = "cancelled", _("Cancellata")
    ADMIN_CANCELLED = "admin_cancelled", _("Cancellata dall'admin")
    SYSTEM_CANCELLED = "system_cancelled", _("Annullata dal sistema")
    NO_SHOW = "no_show", _("No-show")
    UNPAID = "unpaid", _("Non pagata")


# States that keep the court and the member busy (RF-07, RF-44).
OCCUPYING_STATUSES = [
    BookingStatus.BOOKED,
    BookingStatus.PAID,
    BookingStatus.OFFERED,
    BookingStatus.NO_SHOW,
    BookingStatus.UNPAID,
]

# States of an active booking, if it has not ended yet (RF-09).
ACTIVE_STATUSES = [BookingStatus.BOOKED, BookingStatus.PAID, BookingStatus.OFFERED]

# Final states of a cancelled booking: they carry the cancellation date (RF-20).
CANCELLED_STATUSES = [
    BookingStatus.CANCELLED,
    BookingStatus.ADMIN_CANCELLED,
    BookingStatus.SYSTEM_CANCELLED,
]

ADMIN_REASON_MAX_LENGTH = 200


class SystemReason(models.TextChoices):
    """Fixed reasons of system cancellations, translated when shown (RF-18)."""

    ACCOUNT_BLOCKED = "account_blocked", _("account bloccato")
    ACCOUNT_DEACTIVATED = "account_deactivated", _("account disattivato")
    COURT_BLOCKED = "court_blocked", _("campo bloccato")


class Booking(models.Model):
    """One slot of one court, held by one member (RF-03, RF-41)."""

    Status = BookingStatus
    OCCUPYING_STATUSES = OCCUPYING_STATUSES
    ACTIVE_STATUSES = ACTIVE_STATUSES
    CANCELLED_STATUSES = CANCELLED_STATUSES

    member = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="bookings")
    court = models.ForeignKey(Court, on_delete=models.PROTECT, related_name="bookings")
    start = models.DateTimeField(_("inizio"))
    end = models.DateTimeField(_("fine"))
    # Copied from the court type at creation: later price changes do not touch it (RF-05).
    price = models.DecimalField(_("prezzo"), max_digits=6, decimal_places=2)
    status = models.CharField(_("stato"), max_length=20, choices=BookingStatus.choices, default=BookingStatus.BOOKED)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    created_at = models.DateTimeField(default=now)
    # Empty cancelled_by with a cancelled_at means a system cancellation (RF-20).
    cancelled_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+", null=True, blank=True
    )
    cancelled_at = models.DateTimeField(null=True, blank=True)
    system_reason = models.CharField(max_length=30, choices=SystemReason.choices, blank=True)
    # Free text of the admin, never translated (RF-18).
    admin_reason = models.CharField(_("motivo"), max_length=ADMIN_REASON_MAX_LENGTH, blank=True)
    # Who set the latest outcome (paid, offered, no-show, unpaid) and when (RF-49, RF-50).
    outcome_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+", null=True, blank=True
    )
    outcome_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["start", "court"]
        constraints = [
            ExclusionConstraint(
                name="booking_no_court_overlap",
                expressions=[
                    (TsTzRange("start", "end", RangeBoundary()), RangeOperators.OVERLAPS),
                    ("court", RangeOperators.EQUAL),
                ],
                condition=Q(status__in=OCCUPYING_STATUSES),
            ),
            ExclusionConstraint(
                name="booking_no_member_overlap",
                expressions=[
                    (TsTzRange("start", "end", RangeBoundary()), RangeOperators.OVERLAPS),
                    ("member", RangeOperators.EQUAL),
                ],
                condition=Q(status__in=OCCUPYING_STATUSES),
            ),
            models.CheckConstraint(condition=Q(end__gt=F("start")), name="booking_end_after_start"),
            models.CheckConstraint(condition=Q(price__gte=0), name="booking_price_not_negative"),
            # The history keeps the date of every cancellation, and only of cancellations (RF-20).
            models.CheckConstraint(
                condition=Q(status__in=CANCELLED_STATUSES, cancelled_at__isnull=False)
                | (~Q(status__in=CANCELLED_STATUSES) & Q(cancelled_at__isnull=True)),
                name="booking_cancelled_at_matches_status",
            ),
            # A fixed reason exactly for system cancellations (RF-18).
            models.CheckConstraint(
                condition=(Q(status=BookingStatus.SYSTEM_CANCELLED) & ~Q(system_reason=""))
                | (~Q(status=BookingStatus.SYSTEM_CANCELLED) & Q(system_reason="")),
                name="booking_system_reason_matches_status",
            ),
            models.CheckConstraint(
                condition=Q(outcome_by__isnull=True, outcome_at__isnull=True)
                | Q(outcome_by__isnull=False, outcome_at__isnull=False),
                name="booking_outcome_by_and_at_together",
            ),
        ]

    def __str__(self):
        return f"{self.court} {timezone.localtime(self.start):%d/%m/%Y %H:%M} ({self.member.card_code})"


class Strike(models.Model):
    """A sanction on the member's account (RF-24, RF-25, RF-17). Never deleted: marked as removed."""

    class Kind(models.TextChoices):
        NO_SHOW = "no_show", _("no-show")
        UNPAID = "unpaid", _("non pagata")
        LATE_CANCELLATION = "late_cancellation", _("cancellazione nelle ultime 2 ore")

    class RemovalCause(models.TextChoices):
        SETTLEMENT = "settlement", _("saldo del debito")
        MANUAL = "manual", _("rimosso dall'admin")
        CORRECTION = "correction", _("correzione dell'esito")
        UNBLOCK = "unblock", _("sblocco dell'account")

    member = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="strikes")
    booking = models.ForeignKey(Booking, on_delete=models.PROTECT, related_name="strikes")
    kind = models.CharField(_("tipo"), max_length=20, choices=Kind.choices)
    created_at = models.DateTimeField(default=now)
    removed_at = models.DateTimeField(null=True, blank=True)
    removal_cause = models.CharField(max_length=20, choices=RemovalCause.choices, blank=True)

    class Meta:
        ordering = ["created_at", "pk"]
        constraints = [
            # At most one active strike per booking (specifiche-tecniche, section 2).
            models.UniqueConstraint(
                fields=["booking"], condition=Q(removed_at__isnull=True), name="strike_one_active_per_booking"
            ),
            models.CheckConstraint(
                condition=Q(removed_at__isnull=True, removal_cause="")
                | (Q(removed_at__isnull=False) & ~Q(removal_cause="")),
                name="strike_removed_at_matches_cause",
            ),
        ]

    @property
    def is_active(self):
        return self.removed_at is None


class Movement(models.Model):
    """Money tied to a booking: payment, charge, settlement or refund. Never deleted: marked as voided."""

    class Kind(models.TextChoices):
        PAYMENT = "payment", _("pagamento")
        CHARGE = "charge", _("addebito")
        SETTLEMENT = "settlement", _("saldo")
        REFUND = "refund", _("rimborso")

    member = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="movements")
    booking = models.ForeignKey(Booking, on_delete=models.PROTECT, related_name="movements")
    kind = models.CharField(_("tipo"), max_length=20, choices=Kind.choices)
    amount = models.DecimalField(_("importo"), max_digits=6, decimal_places=2)
    created_at = models.DateTimeField(default=now)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    voided_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["created_at", "pk"]
        constraints = [
            models.CheckConstraint(condition=Q(amount__gt=0), name="movement_amount_positive"),
            # No double payments, charges, settlements or refunds (RF-54).
            models.UniqueConstraint(
                fields=["booking", "kind"], condition=Q(voided_at__isnull=True), name="movement_one_valid_per_kind"
            ),
        ]

    @property
    def is_valid(self):
        return self.voided_at is None
