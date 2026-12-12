"""Data retention and anonymization (RNF-06, piano 9)."""

import datetime
import io
from decimal import Decimal

from django.contrib.sessions.backends.db import SessionStore
from django.contrib.sessions.models import Session
from django.conf import settings
from django.core.management import call_command
from django.test import SimpleTestCase, TestCase
from django.urls import reverse

from accounts.models import LoginAttempt, User
from accounts.privacy import months_before, purge_old_data
from accounts.tests.helpers import make_admin, make_member
from audit.models import ActionLog
from bookings.models import Booking, Movement, Strike
from bookings.tests.helpers import insert_booking, rome
from common.clock import fixed_now
from notifications.models import Notification

NOW = rome(2026, 12, 12, 10, 0)
# The 24-month limit is 2024-12-12 10:00. A football slot lasts 90 minutes, a tennis slot 60.
OLD_START = rome(2024, 12, 12, 8, 0)  # football, ends 09:30: before the limit
RECENT_START = rome(2024, 12, 12, 9, 30)  # tennis, ends 10:30: after the limit


def purge():
    with fixed_now(NOW):
        return purge_old_data()


class MonthsBeforeTests(TestCase):
    def test_rnf06_months_before_keeps_day_and_time(self):
        self.assertEqual(months_before(NOW, 24), rome(2024, 12, 12, 10, 0))
        self.assertEqual(months_before(datetime.date(2026, 3, 15), 12), datetime.date(2025, 3, 15))

    def test_rnf06_months_before_clamps_to_month_end(self):
        self.assertEqual(months_before(datetime.date(2026, 3, 31), 1), datetime.date(2026, 2, 28))
        self.assertEqual(months_before(datetime.date(2028, 2, 29), 24), datetime.date(2026, 2, 28))


class PurgeTestCase(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.mario = make_member(card_code="MARIO", must_change_password=False)

    def movement(self, booking, kind, amount="60.00"):
        return Movement.objects.create(
            member=booking.member, booking=booking, kind=kind, amount=Decimal(amount), created_by=self.admin
        )


class LoginAttemptAndSessionTests(PurgeTestCase):
    def test_rnf06_login_attempts_kept_24_hours(self):
        old = LoginAttempt.objects.create(card_code="MARIO", created_at=NOW - datetime.timedelta(hours=25))
        recent = LoginAttempt.objects.create(card_code="MARIO", created_at=NOW - datetime.timedelta(hours=23))
        self.assertEqual(purge().login_attempts, 1)
        self.assertFalse(LoginAttempt.objects.filter(pk=old.pk).exists())
        self.assertTrue(LoginAttempt.objects.filter(pk=recent.pk).exists())

    def test_rnf06_expired_sessions_removed(self):
        expired, valid = SessionStore(), SessionStore()
        expired.set_expiry(NOW - datetime.timedelta(minutes=1))
        expired.create()
        valid.set_expiry(NOW + datetime.timedelta(minutes=30))
        valid.create()
        # The session store reads the real clock: fix the expiry dates in the database.
        Session.objects.filter(session_key=expired.session_key).update(expire_date=NOW - datetime.timedelta(minutes=1))
        Session.objects.filter(session_key=valid.session_key).update(expire_date=NOW + datetime.timedelta(minutes=30))
        self.assertEqual(purge().sessions, 1)
        self.assertEqual(list(Session.objects.values_list("session_key", flat=True)), [valid.session_key])


class NotificationAndLogTests(PurgeTestCase):
    def test_rnf06_notifications_kept_12_months(self):
        old = Notification.objects.create(user=self.mario, kind="card_expiring", created_at=rome(2025, 12, 11))
        recent = Notification.objects.create(user=self.mario, kind="card_expiring", created_at=rome(2025, 12, 13))
        self.assertEqual(purge().notifications, 1)
        self.assertEqual(list(Notification.objects.values_list("pk", flat=True)), [recent.pk])
        self.assertNotEqual(old.pk, recent.pk)

    def test_rnf06_action_log_kept_24_months(self):
        old = ActionLog.objects.create(
            actor=self.admin, action="user_updated", object_type="accounts.user", object_id=1,
            created_at=rome(2024, 12, 11),
        )
        recent = ActionLog.objects.create(
            actor=self.admin, action="user_updated", object_type="accounts.user", object_id=1,
            created_at=rome(2024, 12, 13),
        )
        self.assertEqual(purge().action_logs, 1)
        self.assertFalse(ActionLog.objects.filter(pk=old.pk).exists())
        self.assertTrue(ActionLog.objects.filter(pk=recent.pk).exists())


class BookingRetentionTests(PurgeTestCase):
    def test_rnf06_bookings_kept_24_months_after_the_slot(self):
        old = insert_booking(self.mario, "football", OLD_START, status=Booking.Status.PAID)
        lucia = make_member(card_code="LUCIA")
        recent = insert_booking(lucia, "tennis_1", RECENT_START, status=Booking.Status.PAID)
        self.assertEqual(purge().bookings, 1)
        self.assertFalse(Booking.objects.filter(pk=old.pk).exists())
        self.assertTrue(Booking.objects.filter(pk=recent.pk).exists())

    def test_rnf06_old_booking_removed_with_its_movements_and_removed_strikes(self):
        booking = insert_booking(self.mario, "football", OLD_START, status=Booking.Status.NO_SHOW)
        self.movement(booking, Movement.Kind.CHARGE)
        self.movement(booking, Movement.Kind.SETTLEMENT)
        Strike.objects.create(
            member=self.mario, booking=booking, kind=Strike.Kind.NO_SHOW,
            removed_at=rome(2024, 12, 20), removal_cause=Strike.RemovalCause.SETTLEMENT,
        )
        self.assertEqual(purge().bookings, 1)
        self.assertFalse(Booking.objects.exists())
        self.assertFalse(Movement.objects.exists())
        self.assertFalse(Strike.objects.exists())

    def test_rf26_old_booking_with_open_debt_kept(self):
        booking = insert_booking(self.mario, "football", OLD_START, status=Booking.Status.UNPAID)
        self.movement(booking, Movement.Kind.CHARGE)
        self.assertEqual(purge().bookings, 0)
        self.assertTrue(Booking.objects.filter(pk=booking.pk).exists())
        self.assertEqual(Movement.objects.count(), 1)

    def test_rf27_old_booking_with_active_strike_kept(self):
        booking = insert_booking(self.mario, "football", OLD_START, status=Booking.Status.CANCELLED)
        Strike.objects.create(member=self.mario, booking=booking, kind=Strike.Kind.LATE_CANCELLATION)
        self.assertEqual(purge().bookings, 0)
        self.assertTrue(Booking.objects.filter(pk=booking.pk).exists())

    def test_rf48_old_booking_with_refund_due_kept(self):
        booking = insert_booking(self.mario, "football", OLD_START, status=Booking.Status.CANCELLED)
        self.movement(booking, Movement.Kind.PAYMENT)
        self.assertEqual(purge().bookings, 0)
        self.assertTrue(Booking.objects.filter(pk=booking.pk).exists())


class AnonymizationTests(PurgeTestCase):
    def expired_member(self, code, expiry):
        return make_member(card_code=code, card_expiry=expiry, email="a@example.com", phone="333")

    def test_rf40_member_anonymized_24_months_after_card_expiry(self):
        old = self.expired_member("OLD", datetime.date(2024, 12, 11))
        recent = self.expired_member("RECENT", datetime.date(2024, 12, 12))
        self.assertEqual(purge().anonymized_members, 1)
        old.refresh_from_db()
        self.assertEqual((old.first_name, old.last_name, old.email, old.phone), ("", "", "", ""))
        self.assertEqual(old.card_code, f"ANON{old.pk}")
        self.assertFalse(old.is_active)
        self.assertFalse(old.has_usable_password())
        self.assertEqual(old.anonymized_at, NOW)
        # The row stays: an account is never deleted (RF-40).
        self.assertTrue(User.objects.filter(pk=old.pk).exists())
        recent.refresh_from_db()
        self.assertEqual((recent.first_name, recent.card_code, recent.anonymized_at), ("Mario", "RECENT", None))

    def test_rf26_member_with_open_debt_not_anonymized(self):
        member = self.expired_member("DEBT", datetime.date(2024, 1, 1))
        booking = insert_booking(member, "football", rome(2023, 12, 1, 18, 0), status=Booking.Status.UNPAID)
        self.movement(booking, Movement.Kind.CHARGE)
        self.assertEqual(purge().anonymized_members, 0)
        member.refresh_from_db()
        self.assertEqual(member.card_code, "DEBT")

    def test_rf27_member_with_active_strike_not_anonymized(self):
        member = self.expired_member("STRIKE", datetime.date(2024, 1, 1))
        booking = insert_booking(member, "football", rome(2023, 12, 1, 18, 0), status=Booking.Status.CANCELLED)
        Strike.objects.create(member=member, booking=booking, kind=Strike.Kind.LATE_CANCELLATION)
        self.assertEqual(purge().anonymized_members, 0)

    def test_rf48_member_with_refund_due_not_anonymized(self):
        member = self.expired_member("REFUND", datetime.date(2024, 1, 1))
        booking = insert_booking(member, "football", rome(2023, 12, 1, 18, 0), status=Booking.Status.CANCELLED)
        self.movement(booking, Movement.Kind.PAYMENT)
        self.assertEqual(purge().anonymized_members, 0)

    def test_rf01_admin_never_anonymized(self):
        purge()
        self.admin.refresh_from_db()
        self.assertEqual((self.admin.card_code, self.admin.anonymized_at), ("ADMIN", None))


class CommandTests(PurgeTestCase):
    def test_rnf06_command_reports_and_can_run_again(self):
        LoginAttempt.objects.create(card_code="MARIO", created_at=NOW - datetime.timedelta(days=2))
        insert_booking(self.mario, "football", OLD_START, status=Booking.Status.PAID)
        self.expired_member = make_member(card_code="OLD", card_expiry=datetime.date(2024, 1, 1))
        out = io.StringIO()
        with fixed_now(NOW):
            call_command("purge_old_data", stdout=out)
        text = out.getvalue()
        self.assertIn("Tentativi di login cancellati: 1", text)
        self.assertIn("Prenotazioni cancellate: 1", text)
        self.assertIn("Tesserati resi anonimi: 1", text)
        second = io.StringIO()
        with fixed_now(NOW):
            call_command("purge_old_data", stdout=second)
        self.assertIn("Tentativi di login cancellati: 0", second.getvalue())
        self.assertIn("Prenotazioni cancellate: 0", second.getvalue())
        self.assertIn("Tesserati resi anonimi: 0", second.getvalue())


class AnonymousAccountPageTests(PurgeTestCase):
    def test_rnf06_admin_sees_anonymous_account(self):
        member = make_member(card_code="OLD", card_expiry=datetime.date(2024, 1, 1))
        purge()
        self.client.force_login(self.admin)
        listing = self.client.get(reverse("staff_users"))
        self.assertContains(listing, "<em>Account anonimo</em>", html=True)
        detail = self.client.get(reverse("staff_user_detail", args=[member.pk]))
        self.assertContains(detail, "<h1>Account anonimo</h1>", html=True)
        self.assertContains(detail, "Dati personali rimossi il 12/12/2026")


class SchedulerTests(SimpleTestCase):
    def test_rnf06_scheduler_runs_the_purge(self):
        script = (settings.BASE_DIR / "docker" / "scheduler.sh").read_text(encoding="utf-8")
        self.assertIn("python manage.py purge_old_data", script)
