import datetime
from contextlib import contextmanager
from decimal import Decimal

from django.core.exceptions import PermissionDenied
from django.test import TestCase

from accounts.tests.helpers import make_admin, make_member
from audit.models import ActionLog
from bookings.models import Booking, Movement, Strike
from bookings.services.booking import create_booking
from bookings.services.cancellation import cancel_booking
from bookings.services.outcomes import set_outcome
from bookings.services.payments import booking_debt, refund_amount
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

    def cancel(self, actor, booking, reason="", now=NOW, **choices):
        with fixed_now(now):
            return cancel_booking(actor, booking, reason=reason, **choices)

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


class LateCancellationChoicesTests(CancellationTestCase):
    """Charge and strike chosen by the admin in the last 2 hours (RF-17)."""

    def late(self, booking, **choices):
        self.cancel(self.admin, booking, now=START, **choices)
        booking.refresh_from_db()
        return booking

    def test_rf17_admin_charge_and_strike_choices(self):
        cases = [
            (False, False, None, False),
            (True, False, Decimal("18.00"), False),
            (False, True, None, True),
            (True, True, Decimal("18.00"), True),
        ]
        for charge, strike, debt, has_strike in cases:
            with self.subTest(charge=charge, strike=strike):
                booking = self.late(insert_booking(self.mario, "tennis_1", START), charge=charge, strike=strike)
                self.assertEqual(booking.status, Booking.Status.ADMIN_CANCELLED)
                self.assertEqual(booking_debt(booking), debt or Decimal("0"))
                self.assertEqual(
                    Strike.objects.filter(booking=booking, kind=Strike.Kind.LATE_CANCELLATION).exists(), has_strike
                )
                Strike.objects.filter(booking=booking).update(
                    removed_at=NOW, removal_cause=Strike.RemovalCause.MANUAL
                )

    def test_rf17_offered_strike_only(self):
        booking = insert_booking(self.mario, "tennis_1", START, status=Booking.Status.OFFERED)
        with self.assertRaises(ValueError):
            self.late(booking, charge=True)
        booking = self.late(booking, strike=True)
        self.assertFalse(Movement.objects.exists())
        self.assertTrue(Strike.objects.filter(booking=booking).exists())

    def test_rf17_paid_with_charge_no_debt_no_refund(self):
        booking = self.paid()
        booking = self.late(booking, charge=True)
        self.assertEqual(booking_debt(booking), Decimal("0"))
        self.assertIsNone(refund_amount(booking))

    def test_rf48_paid_without_charge_refund_due(self):
        booking = self.late(self.paid())
        self.assertEqual(refund_amount(booking), booking.price)

    def test_rf17_choices_refused_outside_last_two_hours(self):
        booking = insert_booking(self.mario, "tennis_1", START)
        for choice in ("charge", "strike"):
            with self.subTest(choice=choice):
                with self.assertRaises(ValueError):
                    self.cancel(self.admin, booking, **{choice: True})
                with self.assertRaises((ValueError, PermissionDenied)):
                    self.cancel(self.mario, booking, **{choice: True})
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.BOOKED)

    def test_rf28_late_cancellation_strike_can_block(self):
        earlier = insert_booking(self.mario, "tennis_1", rome(2026, 10, 19, 18, 0))
        with fixed_now(NOW):
            set_outcome(self.admin, earlier, Booking.Status.NO_SHOW)
        future = insert_booking(self.mario, "tennis_1", rome(2026, 10, 25, 18, 0))
        self.late(insert_booking(self.mario, "tennis_2", START), strike=True)
        self.mario.refresh_from_db()
        future.refresh_from_db()
        self.assertTrue(self.mario.is_blocked)
        self.assertEqual(future.status, Booking.Status.SYSTEM_CANCELLED)

    def test_rnf07_late_cancellation_logs_charge_and_strike(self):
        booking = self.late(insert_booking(self.mario, "tennis_1", START), charge=True, strike=True)
        log = ActionLog.objects.get(action="booking_cancelled", object_id=booking.pk)
        self.assertEqual([m["kind"] for m in log.after["movements"]], ["charge"])
        self.assertEqual([s["kind"] for s in log.after["strikes"]], ["late_cancellation"])

    def paid(self):
        booking = insert_booking(self.mario, "tennis_1", START)
        with fixed_now(NOW):
            set_outcome(self.admin, booking, Booking.Status.PAID)
        return booking
