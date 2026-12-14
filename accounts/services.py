import datetime

from django.db import transaction

from accounts.models import LoginAttempt, User, normalize_card_code
from common.clock import now

MAX_FAILED_LOGINS = 5
LOGIN_LOCK = datetime.timedelta(minutes=15)


def is_login_locked(card_code):
    """True if the card code had 5 failed logins within 15 minutes, less than 15 minutes ago (RNF-05).

    Attempts made during the lock are not recorded, so the lock ends 15 minutes after the fifth failure.
    """
    recent = list(
        LoginAttempt.objects.filter(card_code=card_code)
        .order_by("-created_at")
        .values_list("created_at", flat=True)[:MAX_FAILED_LOGINS]
    )
    if len(recent) < MAX_FAILED_LOGINS:
        return False
    latest, oldest = recent[0], recent[-1]
    return latest - oldest < LOGIN_LOCK and now() < latest + LOGIN_LOCK


def record_failed_login(card_code):
    LoginAttempt.objects.create(card_code=card_code)


def clear_failed_logins(card_code):
    LoginAttempt.objects.filter(card_code=card_code).delete()


# Admin actions on members: each one runs in a transaction and locks the member's row.

# The language is the member's own choice (RF-55): the admin sets it only at creation.
EDITABLE_FIELDS = ("card_code", "first_name", "last_name", "card_expiry", "email", "phone")


def _lock(member):
    return User.objects.select_for_update().get(pk=member.pk)


@transaction.atomic
def create_member(actor, data, temporary_password):
    return User.objects.create_member(password=temporary_password, **data)


@transaction.atomic
def update_member(actor, member, data):
    member = _lock(member)
    for field in EDITABLE_FIELDS:
        setattr(member, field, data[field])
    member.card_code = normalize_card_code(member.card_code)
    member.save()
    return member


@transaction.atomic
def set_temporary_password(actor, member, password):
    """New temporary password (RF-32, RF-33). Django ends the member's open sessions."""
    member = _lock(member)
    member.set_password(password)
    member.must_change_password = True
    member.save()
    return member

