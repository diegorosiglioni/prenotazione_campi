import datetime
from decimal import Decimal

from django.test import TestCase
from django.utils import translation

from accounts.tests.helpers import make_member
from bookings.tests.helpers import rome
from notifications.models import Notification
from notifications.services import notify
from notifications.texts import render

# 16:00 UTC: in Italian time it is 18:00 (summer time, RNF-03).
START = datetime.datetime(2026, 10, 20, 16, 0, tzinfo=datetime.UTC)


def in_language(language, notification):
    with translation.override(language):
        return render(notification)


class TextTests(TestCase):
    def setUp(self):
        self.mario = make_member(card_code="MARIO")

    def test_rnf02_text_in_reader_language(self):
        notification = notify(self.mario, Notification.Kind.DEBT_OPENED, court="tennis_1", start=START, amount=Decimal("18.00"))
        # Read back from the database: only kind and data are stored, never the text.
        notification.refresh_from_db()
        self.assertEqual(
            in_language("it", notification),
            "Hai un debito di € 18,00 per Tennis 1 del 20/10/2026 alle 18:00. Si salda in contanti in sede.",
        )
        self.assertEqual(
            in_language("en", notification),
            "You owe € 18.00 for Tennis 1 on 20/10/2026 at 18:00. Pay it in cash at the club.",
        )

    def test_rf18_admin_reason_not_translated_system_reason_translated(self):
        by_admin = notify(
            self.mario, Notification.Kind.BOOKING_CANCELLED, court="football", start=START, reason="Pioggia"
        )
        self.assertIn("Motivo: Pioggia", in_language("it", by_admin))
        self.assertIn("Reason: Pioggia", in_language("en", by_admin))

        by_system = notify(
            self.mario, Notification.Kind.BOOKING_SYSTEM_CANCELLED, court="football", start=START, reason="court_blocked"
        )
        self.assertIn("campo bloccato", in_language("it", by_system))
        self.assertIn("court blocked", in_language("en", by_system))

    def test_rf18_admin_cancellation_without_reason(self):
        notification = notify(self.mario, Notification.Kind.BOOKING_CANCELLED, court="football", start=START, reason="")
        self.assertEqual(
            in_language("it", notification),
            "L'admin ha cancellato la tua prenotazione di Calcio del 20/10/2026 alle 18:00.",
        )

    def test_rnf03_times_in_italian_time_across_dst(self):
        # 28/03/2027 is the last Sunday of March: from 3:00 it is summer time.
        start = rome(2027, 3, 28, 8, 0)
        notification = notify(self.mario, Notification.Kind.BOOKING_CREATED, court="bocce", start=start, offered=False)
        notification.refresh_from_db()
        self.assertIn("28/03/2027 alle 08:00", in_language("it", notification))

    def test_every_kind_has_a_text(self):
        params = {
            "court": "tennis_2",
            "start": START,
            "offered": True,
            "reason": "account_blocked",
            "strike_kind": "no_show",
            "member_id": self.mario.pk,
            "name": "Mario Rossi",
            "card_code": "MARIO",
            "amount": Decimal("20.00"),
            "still_blocked": True,
            "expiry": datetime.date(2026, 11, 30),
        }
        for kind in Notification.Kind:
            with self.subTest(kind=kind):
                notification = notify(self.mario, kind, **params)
                notification.refresh_from_db()
                for language in ("it", "en"):
                    text = in_language(language, notification)
                    self.assertTrue(text)
                    self.assertNotIn("%(", text)

    def test_rnf02_unknown_kind_shows_generic_text(self):
        notification = Notification.objects.create(user=self.mario, kind="from_a_future_version", params={})
        self.assertEqual(in_language("it", notification), "Notifica non disponibile.")
