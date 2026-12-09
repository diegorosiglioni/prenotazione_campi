"""Creating and reading internal notifications (RF-38).

Services call notify() inside their own transaction: if the action fails, no notification is left.
"""

import json

from django.core.serializers.json import DjangoJSONEncoder
from django.db import IntegrityError, transaction

from common.clock import now
from notifications.models import Notification

DEDUP_CONSTRAINT = "notification_unique_dedup_key"


def _user_id(user):
    """Accept a user or its primary key, so services can pass booking.member_id."""
    return getattr(user, "pk", user)


def _as_json(params):
    """Dates, instants and amounts as JSON strings, the same before and after a database read."""
    return json.loads(json.dumps(params, cls=DjangoJSONEncoder))


def notify(user, kind, dedup_key=None, **params):
    """Create a notification of `kind` for `user`, with the data its text needs."""
    return Notification.objects.create(
        user_id=_user_id(user), kind=kind, params=_as_json(params), dedup_key=dedup_key
    )


def notify_once(user, kind, dedup_key, **params):
    """Like notify(), but only if the user has no notification with this key yet. Returns it, or None."""
    user_id = _user_id(user)
    if Notification.objects.filter(user_id=user_id, dedup_key=dedup_key).exists():
        return None
    try:
        # A savepoint: a parallel run may have just created the same notification.
        with transaction.atomic():
            return notify(user_id, kind, dedup_key=dedup_key, **params)
    except IntegrityError as error:
        diag = getattr(error.__cause__, "diag", None)
        if getattr(diag, "constraint_name", None) != DEDUP_CONSTRAINT:
            raise
        return None


def booking_params(booking):
    """Court and start of a booking: they never change (RF-45)."""
    return {"court": booking.court.code, "start": booking.start}


def unread_count(user):
    return Notification.objects.filter(user=user, read_at__isnull=True).count()


def mark_read(notification):
    """Mark one notification as read; it stays in the history (RF-38)."""
    Notification.objects.filter(pk=notification.pk, read_at__isnull=True).update(read_at=now())


def mark_all_read(user):
    return Notification.objects.filter(user=user, read_at__isnull=True).update(read_at=now())
