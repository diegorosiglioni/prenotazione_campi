"""Card expiry reminders of the daily job (RF-36)."""

import datetime
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.utils import translation

from accounts.tests.helpers import make_admin, make_member
from bookings.tests.helpers import rome
from common.clock import fixed_now
from notifications.models import Notification
from notifications.reminders import send_card_reminders

K = Notification.Kind
NOW = rome(2026, 10, 20, 10, 0)


def day(month, number, year=2026):
    return datetime.date(year, month, number)


def run(at=NOW):
    with fixed_now(at):
        return send_card_reminders()


def kinds(member):
    return list(Notification.objects.filter(user=member).order_by("pk").values_list("kind", flat=True))


class CardReminderTests(TestCase):
    def member(self, code, expiry, **fields):
        return make_member(card_code=code, card_expiry=expiry, **fields)

    def test_rf36_card_expiring_within_ten_days(self):
        eleven = self.member("ELEVEN", day(10, 31))
        ten = self.member("TEN", day(10, 30))
        three = self.member("THREE", day(10, 23))
        self.assertEqual(run(), 2)
        self.assertEqual(kinds(eleven), [])
        for member in (ten, three):
            with self.subTest(member=member.card_code):
                notice = Notification.objects.get(user=member)
                self.assertEqual(notice.kind, K.CARD_EXPIRING)
                self.assertEqual(notice.params, {"expiry": member.card_expiry.isoformat()})
                self.assertEqual(notice.dedup_key, f"card_expiring:{member.card_expiry.isoformat()}")

    def test_rf36_card_expires_today(self):
        today = self.member("TODAY", day(10, 20))
        yesterday = self.member("YESTERDAY", day(10, 19))
        self.assertEqual(run(), 1)
        self.assertEqual(kinds(today), [K.CARD_EXPIRES_TODAY])
        self.assertEqual(Notification.objects.get(user=today).dedup_key, "card_expires_today:2026-10-20")
        # A missed expiry day is not announced afterwards.
        self.assertEqual(kinds(yesterday), [])

    def test_rf36_no_duplicates_on_rerun(self):
        member = self.member("TEN", day(10, 30))
        self.assertEqual(run(), 1)
        self.assertEqual(run(rome(2026, 10, 20, 11, 0)), 0)
        # The next days fall in the same window: still a single reminder.
        self.assertEqual(run(rome(2026, 10, 21, 10, 0)), 0)
        self.assertEqual(kinds(member), [K.CARD_EXPIRING])

    def test_rf36_ten_days_before_then_on_the_day(self):
        member = self.member("TEN", day(10, 30))
        run()
        run(rome(2026, 10, 30, 8, 0))
        self.assertEqual(kinds(member), [K.CARD_EXPIRING, K.CARD_EXPIRES_TODAY])

    def test_rf36_renewal_restarts_reminders(self):
        member = self.member("RENEW", day(10, 25))
        run()
        member.card_expiry = day(10, 25, 2027)
        member.save()
        self.assertEqual(run(rome(2026, 10, 21, 10, 0)), 0)
        self.assertEqual(run(rome(2027, 10, 20, 10, 0)), 1)
        self.assertEqual(kinds(member), [K.CARD_EXPIRING, K.CARD_EXPIRING])

    def test_rf36_only_active_members(self):
        make_admin()
        inactive = self.member("OFF", day(10, 25), is_active=False)
        blocked = self.member("BLOCKED", day(10, 25), is_blocked=True)
        self.assertEqual(run(), 1)
        self.assertEqual(kinds(inactive), [])
        self.assertEqual(kinds(blocked), [K.CARD_EXPIRING])

    def test_rnf03_reminders_use_italian_date(self):
        member = self.member("MIDNIGHT", day(10, 20))
        # 22:30 UTC of 19/10 is already 00:30 of 20/10 in Italy (summer time).
        run(datetime.datetime(2026, 10, 19, 22, 30, tzinfo=datetime.UTC))
        self.assertEqual(kinds(member), [K.CARD_EXPIRES_TODAY])

    def test_rf36_command_reports_count(self):
        self.member("TEN", day(10, 30))
        self.member("TODAY", day(10, 20))
        out = StringIO()
        with fixed_now(NOW), translation.override("it"):
            call_command("send_card_reminders", stdout=out)
        self.assertIn("Promemoria della tessera creati: 2", out.getvalue())
