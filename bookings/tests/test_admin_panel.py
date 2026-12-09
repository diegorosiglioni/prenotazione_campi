"""Services of the admin panel: bookings to close, debts and refunds of all members, daily takings."""

from django.test import TestCase

from accounts.tests.helpers import make_admin, make_member
from bookings.models import Booking
from bookings.services.outcomes import bookings_to_close, to_close_count
from bookings.tests.helpers import insert_booking, rome
from common.clock import fixed_now

NOW = rome(2026, 10, 20, 10, 0)
S = Booking.Status


class AdminPanelTestCase(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.mario = make_member(card_code="MARIO", last_name="Rossi")
        self.lucia = make_member(card_code="LUCIA", first_name="Lucia", last_name="Bianchi")


class ToCloseTests(AdminPanelTestCase):
    """Funzioni admin, punto 4: ended bookings that still have no outcome."""

    def test_admin4_to_close_lists_ended_booked_bookings(self):
        older = insert_booking(self.mario, "tennis_1", rome(2026, 10, 18, 18, 0))
        # Tennis lasts 60 minutes: this one ends exactly now, so it has ended (end excluded).
        ended_now = insert_booking(self.lucia, "tennis_2", rome(2026, 10, 20, 9, 0))
        insert_booking(self.mario, "football", rome(2026, 10, 20, 9, 0))  # in progress until 10:30
        insert_booking(self.lucia, "bocce", rome(2026, 10, 21, 18, 0))  # future
        insert_booking(self.mario, "bocce", rome(2026, 10, 19, 18, 0), status=S.PAID)
        insert_booking(self.lucia, "basketball", rome(2026, 10, 19, 18, 0), status=S.NO_SHOW)
        insert_booking(self.mario, "tennis_1", rome(2026, 10, 19, 9, 0), status=S.CANCELLED)
        with fixed_now(NOW):
            self.assertEqual(list(bookings_to_close()), [older, ended_now])

    def test_admin4_to_close_count(self):
        with fixed_now(NOW):
            self.assertEqual(to_close_count(), 0)
        insert_booking(self.mario, "tennis_1", rome(2026, 10, 18, 18, 0))
        insert_booking(self.lucia, "tennis_2", rome(2026, 10, 19, 18, 0))
        insert_booking(self.lucia, "bocce", rome(2026, 10, 21, 18, 0))
        with fixed_now(NOW):
            self.assertEqual(to_close_count(), 2)

