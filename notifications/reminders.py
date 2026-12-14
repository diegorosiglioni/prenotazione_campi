"""Card expiry reminders, created by the daily job (RF-36).

The job runs every hour. A reminder is sent at the first run that finds it due, so a missed run
is caught up; dedup_key makes sure each reminder is created only once per expiry date.
"""

import datetime

from django.db import transaction

from accounts.models import User
from bookings.services.booking import today
from notifications.models import Notification
from notifications.services import notify_once

REMINDER_DAYS = 10


@transaction.atomic
def send_card_reminders():
    """Create the due reminders and return how many were created.

    - "card expiring": from 10 days to 1 day before the expiry;
    - "card expires today": on the expiry day, never later.
    Only active members; the date is the Italian one (RNF-03).
    """
    current = today()
    members = User.objects.filter(
        role=User.Role.MEMBER,
        is_active=True,
        card_expiry__gte=current,
        card_expiry__lte=current + datetime.timedelta(days=REMINDER_DAYS),
    ).order_by("pk")
    created = 0
    for member in members:
        expiry = member.card_expiry
        kind = Notification.Kind.CARD_EXPIRES_TODAY if expiry == current else Notification.Kind.CARD_EXPIRING
        dedup_key = f"{kind}:{expiry.isoformat()}"
        if notify_once(member, kind, dedup_key, expiry=expiry) is not None:
            created += 1
    return created
