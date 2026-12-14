"""How long personal data are kept, and the job that removes what is older (RNF-06).

The periods live here only: the purge and the privacy notice both read them.
"""

import calendar
import datetime
from dataclasses import dataclass

from django.contrib.sessions.models import Session
from django.db import transaction
from django.db.models import Exists, OuterRef
from django.utils import timezone

from accounts.models import LoginAttempt, User
from audit.models import ActionLog
from bookings.models import Booking, Movement, Strike
from bookings.services.payments import booking_debt, member_debt, refund_amount, refunds_due
from common.clock import now
from notifications.models import Notification

# Date of the current text of the privacy notice: update it when the notice changes.
PRIVACY_NOTICE_DATE = datetime.date(2026, 12, 12)

LOGIN_ATTEMPT_HOURS = 24
NOTIFICATION_MONTHS = 12
HISTORY_MONTHS = 24  # bookings with their payments and strikes, and the admin action log
CARD_EXPIRED_MONTHS = 24  # then the member's account is anonymized


def months_before(value, months):
    """The same day and time `months` earlier; the day is clamped to the end of a shorter month."""
    total = value.year * 12 + value.month - 1 - months
    year, month = divmod(total, 12)
    month += 1
    day = min(value.day, calendar.monthrange(year, month)[1])
    return value.replace(year=year, month=month, day=day)


@dataclass
class PurgeResult:
    login_attempts: int = 0
    sessions: int = 0
    notifications: int = 0
    bookings: int = 0
    action_logs: int = 0
    anonymized_members: int = 0


def _active_strike(outer):
    return Exists(Strike.objects.filter(**{outer: OuterRef("pk")}, removed_at__isnull=True))


def _purge_bookings(cutoff):
    """Bookings ended before the cutoff, with their movements and strikes, unless something is
    still open on them: a debt (RF-26), an active strike (RF-27) or a refund to give back (RF-48)."""
    old = Booking.objects.filter(end__lt=cutoff).exclude(_active_strike("booking")).select_for_update()
    ids = [b.pk for b in old if booking_debt(b) == 0 and refund_amount(b) is None]
    Movement.objects.filter(booking_id__in=ids).delete()
    Strike.objects.filter(booking_id__in=ids).delete()
    return Booking.objects.filter(pk__in=ids).delete()[0]


def _anonymize_members(instant):
    """Members whose card expired long ago and with nothing open: the row stays (RF-40),
    the data that identify the person go."""
    cutoff = months_before(timezone.localdate(instant), CARD_EXPIRED_MONTHS)
    candidates = (
        User.objects.filter(role=User.Role.MEMBER, anonymized_at__isnull=True, card_expiry__lt=cutoff)
        .exclude(_active_strike("member"))
        .select_for_update()
    )
    count = 0
    for member in candidates:
        if member_debt(member) > 0 or refunds_due(member):
            continue
        member.first_name = member.last_name = member.email = member.phone = ""
        member.card_code = f"ANON{member.pk}"
        member.is_active = False
        member.must_change_password = False
        member.set_unusable_password()
        member.anonymized_at = instant
        member.save()
        count += 1
    return count


def purge_old_data():
    """Remove what is older than its retention period. Safe to run again: it only removes more."""
    instant = now()
    history_cutoff = months_before(instant, HISTORY_MONTHS)
    with transaction.atomic():
        return PurgeResult(
            login_attempts=LoginAttempt.objects.filter(
                created_at__lt=instant - datetime.timedelta(hours=LOGIN_ATTEMPT_HOURS)
            ).delete()[0],
            sessions=Session.objects.filter(expire_date__lt=instant).delete()[0],
            notifications=Notification.objects.filter(
                created_at__lt=months_before(instant, NOTIFICATION_MONTHS)
            ).delete()[0],
            bookings=_purge_bookings(history_cutoff),
            action_logs=ActionLog.objects.filter(created_at__lt=history_cutoff).delete()[0],
            anonymized_members=_anonymize_members(instant),
        )
