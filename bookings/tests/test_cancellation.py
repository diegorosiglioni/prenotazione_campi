import datetime
from contextlib import contextmanager

from django.core.exceptions import PermissionDenied
from django.test import TestCase

from accounts.tests.helpers import make_admin, make_member
from audit.models import ActionLog
from bookings.models import Booking
from bookings.services.booking import create_booking
from bookings.services.cancellation import cancel_booking
from bookings.tests.helpers import court, insert_booking, rome
from common.clock import fixed_now
from common.errors import DomainError

NOW = rome(2026, 10, 20, 10, 0)
# Exactly 2 hours after NOW: the last moment of free cancellation is NOW itself (RF-15).
START = rome(2026, 10, 20, 12, 0)
ONE_SECOND = datetime.timedelta(seconds=1)


class CancellationTestCase(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.mario = make_member(card_code="MARIO")
        self.lucia = make_member(card_code="LUCIA")

    def cancel(self, actor, booking, reason="", now=NOW):
        with fixed_now(now):
            return cancel_booking(actor, booking, reason=reason)

    @contextmanager
    def assert_refused(self, code):
        with self.assertRaises(DomainError) as caught:
            yield
        self.assertEqual(caught.exception.code, code)

    def assert_cancelled(self, booking, status, by, at=NOW, reason=""):
        booking.refresh_from_db()
        self.assertEqual(booking.status, status)
        self.assertEqual(booking.cancelled_by, by)
        self.assertEqual(booking.cancelled_at, at)
        self.assertEqual(booking.admin_reason, reason)
        self.assertEqual(booking.system_reason, "")


class MemberCancellationTests(CancellationTestCase):
    def test_rf15_member_cancels_two_hours_before(self):
        booking = insert_booking(self.mario, "tennis_1", START)
        self.cancel(self.mario, booking)
        self.assert_cancelled(booking, Booking.Status.CANCELLED, self.mario)

    def test_rf15_member_cancels_paid_and_offered(self):
        for status in (Booking.Status.PAID, Booking.Status.OFFERED):
            with self.subTest(status=status):
                booking = insert_booking(self.mario, "tennis_1", rome(2026, 10, 25, 18, 0), status=status)
                self.cancel(self.mario, booking)
                self.assert_cancelled(booking, Booking.Status.CANCELLED, self.mario)

    def test_rf16_member_refused_in_last_two_hours(self):
        booking = insert_booking(self.mario, "tennis_1", START)
        moments = {
            "one second after the limit": NOW + ONE_SECOND,
            "at the start": START,
            "during the slot": START + datetime.timedelta(minutes=30),
            "after the end": START + datetime.timedelta(hours=2),
        }
        for label, moment in moments.items():
            with self.subTest(label), self.assert_refused("too_late_to_cancel"):
                self.cancel(self.mario, booking, now=moment)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.BOOKED)

    def test_rf15_member_cannot_cancel_others_or_with_reason(self):
        booking = insert_booking(self.lucia, "tennis_1", START)
        with self.assertRaises(PermissionDenied):
            self.cancel(self.mario, booking)
        own = insert_booking(self.mario, "tennis_2", START)
        with self.assertRaises(PermissionDenied):
            self.cancel(self.mario, own, reason="Pioggia")
        for item in (booking, own):
            item.refresh_from_db()
            self.assertEqual(item.status, Booking.Status.BOOKED)


class FinalStatesTests(CancellationTestCase):
    def test_rf19_cancelled_states_cannot_be_cancelled(self):
        start = rome(2026, 10, 25, 18, 0)
        final = (
            Booking.Status.CANCELLED,
            Booking.Status.ADMIN_CANCELLED,
            Booking.Status.SYSTEM_CANCELLED,
            Booking.Status.NO_SHOW,
            Booking.Status.UNPAID,
        )
        for status in final:
            booking = insert_booking(self.mario, "tennis_1", start, status=status)
            for actor in (self.mario, self.admin):
                with self.subTest(status=status, actor=actor.card_code), self.assert_refused("invalid_transition"):
                    self.cancel(actor, booking)
            booking.refresh_from_db()
            self.assertEqual(booking.status, status)
            booking.delete()


class AdminCancellationTests(CancellationTestCase):
    def test_rf19_admin_cancels_before_last_two_hours(self):
        booking = insert_booking(self.mario, "tennis_1", START)
        self.cancel(self.admin, booking, reason="Torneo sociale")
        self.assert_cancelled(booking, Booking.Status.CANCELLED, self.admin, reason="Torneo sociale")

    def test_rf17_admin_cancels_in_last_two_hours_and_during_slot(self):
        moments = {
            "one second after the limit": NOW + ONE_SECOND,
            "at the start": START,
            "one second before the end": START + datetime.timedelta(hours=1) - ONE_SECOND,
        }
        for label, moment in moments.items():
            with self.subTest(label):
                booking = insert_booking(self.mario, "tennis_1", START, status=Booking.Status.PAID)
                self.cancel(self.admin, booking, now=moment)
                self.assert_cancelled(booking, Booking.Status.ADMIN_CANCELLED, self.admin, at=moment)
                booking.delete()

    def test_rf17_offered_in_last_two_hours_no_charge(self):
        # Decision of 2026-12-09: nothing to charge; for now no other effect at all.
        booking = insert_booking(self.mario, "tennis_1", START, status=Booking.Status.OFFERED)
        self.cancel(self.admin, booking, now=START)
        self.assert_cancelled(booking, Booking.Status.ADMIN_CANCELLED, self.admin, at=START)

    def test_rf19_admin_refused_after_slot_end(self):
        booking = insert_booking(self.mario, "tennis_1", START)
        with self.assert_refused("invalid_transition"):
            self.cancel(self.admin, booking, now=START + datetime.timedelta(hours=1))
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.BOOKED)

    def test_rf18_admin_reason_optional_and_stored_as_is(self):
        empty = insert_booking(self.mario, "tennis_1", START)
        self.cancel(self.admin, empty)
        self.assert_cancelled(empty, Booking.Status.CANCELLED, self.admin)
        text = insert_booking(self.mario, "tennis_2", START)
        self.cancel(self.admin, text, reason="  Manutenzione rete  ", now=START)
        self.assert_cancelled(text, Booking.Status.ADMIN_CANCELLED, self.admin, at=START, reason="Manutenzione rete")

    def test_rf18_admin_reason_too_long_refused(self):
        booking = insert_booking(self.mario, "tennis_1", START)
        with self.assertRaises(ValueError):
            self.cancel(self.admin, booking, reason="x" * 201)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.BOOKED)


class EffectsTests(CancellationTestCase):
    def test_rf19_slot_bookable_again_after_cancellation(self):
        start = rome(2026, 10, 21, 18, 0)
        booking = insert_booking(self.mario, "tennis_1", start)
        self.cancel(self.mario, booking)
        with fixed_now(NOW):
            again = create_booking(self.lucia, self.lucia, court("tennis_1"), start)
        self.assertEqual(again.status, Booking.Status.BOOKED)

    def test_rf09_cancelled_booking_frees_active_count(self):
        bookings = [insert_booking(self.mario, "tennis_1", rome(2026, 10, 21 + day, 18, 0)) for day in range(3)]
        start = rome(2026, 10, 24, 18, 0)
        with fixed_now(NOW), self.assert_refused("limit_reached"):
            create_booking(self.mario, self.mario, court("basketball"), start)
        self.cancel(self.mario, bookings[0])
        with fixed_now(NOW):
            create_booking(self.mario, self.mario, court("basketball"), start)

    def test_rnf07_admin_cancellation_logged(self):
        booking = insert_booking(self.mario, "tennis_1", START)
        self.cancel(self.admin, booking, reason="Pioggia")
        log = ActionLog.objects.get()
        self.assertEqual((log.actor, log.action, log.object_id), (self.admin, "booking_cancelled", booking.pk))
        self.assertEqual(log.before["status"], "booked")
        self.assertEqual(log.after["status"], "cancelled")
        self.assertEqual(log.after["admin_reason"], "Pioggia")
        # Italian time, also for a booking read back from the database (observation 1 of piece 3).
        self.assertEqual(log.after["start"], "2026-10-20T12:00:00+02:00")
        self.assertEqual(log.after["cancelled_at"], "2026-10-20T10:00:00+02:00")

    def test_rnf07_member_cancellation_not_logged(self):
        booking = insert_booking(self.mario, "tennis_1", START)
        self.cancel(self.mario, booking)
        self.assertFalse(ActionLog.objects.exists())
