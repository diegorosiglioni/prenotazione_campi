from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder
from django.db import models
from django.db.models import Q

from common.clock import now


class Notification(models.Model):
    """An internal notice for one user (RF-38). Only kind and data are stored: the text is
    written in the reader's language when the notice is shown (RNF-02)."""

    class Kind(models.TextChoices):
        BOOKING_CREATED = "booking_created"
        BOOKING_CANCELLED = "booking_cancelled"
        BOOKING_SYSTEM_CANCELLED = "booking_system_cancelled"
        FIRST_STRIKE = "first_strike"
        ACCOUNT_BLOCKED = "account_blocked"
        MEMBER_BLOCKED = "member_blocked"
        ACCOUNT_UNBLOCKED = "account_unblocked"
        DEBT_OPENED = "debt_opened"
        STRIKE_REMOVED = "strike_removed"
        CARD_EXPIRING = "card_expiring"
        CARD_EXPIRES_TODAY = "card_expires_today"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="notifications")
    kind = models.CharField(max_length=40, choices=Kind.choices)
    params = models.JSONField(default=dict, encoder=DjangoJSONEncoder)
    created_at = models.DateTimeField(default=now)
    read_at = models.DateTimeField(null=True, blank=True)
    # Set by the daily job, so the same reminder is never created twice (RF-36).
    dedup_key = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        constraints = [
            models.UniqueConstraint(
                fields=["user", "dedup_key"],
                condition=Q(dedup_key__isnull=False),
                name="notification_unique_dedup_key",
            ),
        ]
        indexes = [models.Index(fields=["user", "read_at"])]

    def __str__(self):
        return f"{self.kind} ({self.user_id})"

    @property
    def is_read(self):
        return self.read_at is not None
