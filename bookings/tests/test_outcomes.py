import datetime
from contextlib import contextmanager
from decimal import Decimal

from django.core.exceptions import PermissionDenied
from django.test import TestCase

from accounts.tests.helpers import make_admin, make_member
from audit.models import ActionLog
from bookings.models import Booking, Movement, Strike
from bookings.services.outcomes import allowed_corrections, correct_outcome, set_outcome
from bookings.services.payments import booking_debt, register_settlement
from bookings.services.sanctions import active_strikes, remove_strike, unblock_member
from bookings.tests.helpers import insert_booking, rome
from common.clock import fixed_now
from common.errors import DomainError

NOW = rome(2026, 10, 20, 10, 0)
# Started at 9:00, ended at 10:00: an outcome is due.
PAST = rome(2026, 10, 20, 9, 0)
FUTURE = rome(2026, 10, 25, 18, 0)
S = Booking.Status


class OutcomeTestCase(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.mario = make_member(card_code="MARIO")

    def set(self, booking, status, now=NOW):
        with fixed_now(now):
            return set_outcome(self.admin, booking, status)

    def correct(self, booking, status, now=NOW):
        with fixed_now(now):
            return correct_outcome(self.admin, booking, status)

    @contextmanager
    def assert_refused(self, code):
        with self.assertRaises(DomainError) as caught:
            yield
        self.assertEqual(caught.exception.code, code)

    def valid(self, booking, kind):
        return Movement.objects.filter(booking=booking, kind=kind, voided_at__isnull=True)


class SetOutcomeTests(OutcomeTestCase):
    def test_rf22_paid_records_payment(self):
        booking = insert_booking(self.mario, "tennis_1", FUTURE)
        self.set(booking, S.PAID)
        booking.refresh_from_db()
        self.assertEqual((booking.status, booking.outcome_by, booking.outcome_at), (S.PAID, self.admin, NOW))
        payment = self.valid(booking, Movement.Kind.PAYMENT).get()
        self.assertEqual((payment.amount, payment.member, payment.created_by), (booking.price, self.mario, self.admin))
        self.assertFalse(Strike.objects.exists())

    def test_rf23_offered_no_movement(self):
        booking = insert_booking(self.mario, "tennis_1", FUTURE)
        self.set(booking, S.OFFERED)
        booking.refresh_from_db()
        self.assertEqual(booking.status, S.OFFERED)
        self.assertFalse(Movement.objects.exists())

    def test_rf49_no_show_and_unpaid_only_after_start(self):
        booking = insert_booking(self.mario, "tennis_1", FUTURE)
        for status in (S.NO_SHOW, S.UNPAID):
            with self.subTest(status=status), self.assert_refused("outcome_too_early"):
                self.set(booking, status, now=FUTURE - datetime.timedelta(seconds=1))
        self.set(booking, S.NO_SHOW, now=FUTURE)
        booking.refresh_from_db()
        self.assertEqual(booking.status, S.NO_SHOW)

    def test_rf24_rf25_charge_and_strike(self):
        for day, status, kind in ((18, S.NO_SHOW, Strike.Kind.NO_SHOW), (19, S.UNPAID, Strike.Kind.UNPAID)):
            with self.subTest(status=status):
                booking = insert_booking(self.mario, "football", rome(2026, 10, day, 18, 0))
                self.set(booking, status)
                self.assertEqual(self.valid(booking, Movement.Kind.CHARGE).get().amount, Decimal("60.00"))
                strike = Strike.objects.get(booking=booking)
                self.assertEqual((strike.member, strike.kind, strike.created_at), (self.mario, kind, NOW))

    def test_rf05_charge_uses_saved_price(self):
        booking = insert_booking(self.mario, "tennis_1", PAST, price=Decimal("15.00"))
        self.set(booking, S.NO_SHOW)
        self.assertEqual(booking_debt(booking), Decimal("15.00"))

    def test_rf21_outcome_only_from_booked(self):
        for status in (S.PAID, S.CANCELLED, S.ADMIN_CANCELLED, S.SYSTEM_CANCELLED, S.NO_SHOW):
            booking = insert_booking(self.mario, "tennis_1", PAST, status=status)
            with self.subTest(status=status), self.assert_refused("invalid_transition"):
                self.set(booking, S.OFFERED)
            booking.delete()

    def test_rf01_only_admin_sets_outcomes(self):
        booking = insert_booking(self.mario, "tennis_1", PAST)
        with fixed_now(NOW), self.assertRaises(PermissionDenied):
            set_outcome(self.mario, booking, S.PAID)
        with fixed_now(NOW), self.assertRaises(ValueError):
            set_outcome(self.admin, booking, S.CANCELLED)

    def test_rf51_paid_or_offered_stays_after_start(self):
        for status in (S.PAID, S.OFFERED):
            booking = insert_booking(self.mario, "tennis_1", PAST)
            self.set(booking, status, now=PAST - datetime.timedelta(hours=1))
            with self.subTest(status=status), self.assert_refused("invalid_transition"):
                self.set(booking, S.NO_SHOW)
            booking.refresh_from_db()
            self.assertEqual(booking.status, status)
            self.assertFalse(Strike.objects.exists())
            Movement.objects.all().delete()
            booking.delete()


class CorrectionTests(OutcomeTestCase):
    def test_rf50_correction_updates_debt_and_strike(self):
        booking = insert_booking(self.mario, "tennis_1", PAST)
        self.set(booking, S.NO_SHOW)
        later = NOW + datetime.timedelta(hours=1)
        self.correct(booking, S.PAID, now=later)
        booking.refresh_from_db()
        self.assertEqual((booking.status, booking.outcome_at), (S.PAID, later))
        charge = Movement.objects.get(kind=Movement.Kind.CHARGE)
        self.assertEqual(charge.voided_at, later)
        self.assertEqual(self.valid(booking, Movement.Kind.PAYMENT).count(), 1)
        strike = Strike.objects.get()
        self.assertEqual(strike.removal_cause, Strike.RemovalCause.CORRECTION)
        self.assertEqual(booking_debt(booking), Decimal("0"))

        self.correct(booking, S.UNPAID, now=later)
        self.assertFalse(self.valid(booking, Movement.Kind.PAYMENT).exists())
        self.assertEqual(self.valid(booking, Movement.Kind.CHARGE).count(), 1)
        self.assertEqual(active_strikes(self.mario).get().kind, Strike.Kind.UNPAID)

        self.correct(booking, S.OFFERED, now=later)
        self.assertFalse(Movement.objects.filter(voided_at__isnull=True).exists())
        self.assertFalse(active_strikes(self.mario).exists())

    def test_rf50_correction_between_no_show_and_unpaid_keeps_charge(self):
        booking = insert_booking(self.mario, "tennis_1", PAST)
        self.set(booking, S.NO_SHOW)
        charge = self.valid(booking, Movement.Kind.CHARGE).get()
        self.correct(booking, S.UNPAID)
        self.assertEqual(self.valid(booking, Movement.Kind.CHARGE).get(), charge)
        self.assertEqual(active_strikes(self.mario).get().kind, Strike.Kind.UNPAID)
        # A strike removed by the admin does not come back with a correction.
        with fixed_now(NOW):
            remove_strike(self.admin, active_strikes(self.mario).get())
        self.correct(booking, S.NO_SHOW)
        self.assertFalse(active_strikes(self.mario).exists())
        self.assertEqual(self.valid(booking, Movement.Kind.CHARGE).get(), charge)

    def test_rf50_correction_can_cause_second_strike(self):
        first = insert_booking(self.mario, "tennis_1", PAST)
        second = insert_booking(self.mario, "tennis_1", rome(2026, 10, 19, 18, 0))
        self.set(first, S.NO_SHOW)
        self.set(second, S.PAID)
        self.correct(second, S.UNPAID)
        self.mario.refresh_from_db()
        self.assertTrue(self.mario.is_blocked)

    def test_rf50_correction_does_not_unblock(self):
        first = insert_booking(self.mario, "tennis_1", PAST)
        second = insert_booking(self.mario, "tennis_1", rome(2026, 10, 19, 18, 0))
        self.set(first, S.NO_SHOW)
        self.set(second, S.NO_SHOW)
        self.correct(second, S.PAID)
        self.mario.refresh_from_db()
        self.assertTrue(self.mario.is_blocked)
        self.assertEqual(active_strikes(self.mario).count(), 1)

    def test_rf50_correction_after_settlement(self):
        # Decision of 2026-12-09 (choice 1A): after a settlement only between no-show and unpaid.
        booking = insert_booking(self.mario, "tennis_1", PAST)
        self.set(booking, S.NO_SHOW)
        with fixed_now(NOW):
            register_settlement(self.admin, booking)
        for status in (S.PAID, S.OFFERED):
            with self.subTest(status=status), self.assert_refused("outcome_settled"):
                self.correct(booking, status)
        self.correct(booking, S.UNPAID)
        booking.refresh_from_db()
        self.assertEqual(booking.status, S.UNPAID)
        self.assertEqual(booking_debt(booking), Decimal("0"))
        self.assertFalse(active_strikes(self.mario).exists())
        self.assertEqual(allowed_corrections(booking), [S.NO_SHOW])

    def test_rf50_correction_refusals(self):
        future = insert_booking(self.mario, "tennis_1", FUTURE)
        self.set(future, S.PAID)
        with self.assert_refused("invalid_transition"):
            self.correct(future, S.PAID)
        with self.assert_refused("outcome_too_early"):
            self.correct(future, S.NO_SHOW)
        with fixed_now(NOW), self.assertRaises(ValueError):
            correct_outcome(self.admin, future, S.BOOKED)
        booked = insert_booking(self.mario, "tennis_1", PAST)
        with self.assert_refused("invalid_transition"):
            self.correct(booked, S.PAID)
        future.refresh_from_db()
        with fixed_now(NOW):
            self.assertEqual(allowed_corrections(future), [S.OFFERED])

    def test_rf50_correction_after_unblock_does_not_restore_strike(self):
        first = insert_booking(self.mario, "tennis_1", PAST)
        second = insert_booking(self.mario, "tennis_1", rome(2026, 10, 19, 18, 0))
        self.set(first, S.NO_SHOW)
        self.set(second, S.NO_SHOW)
        with fixed_now(NOW):
            unblock_member(self.admin, self.mario)
        self.correct(second, S.UNPAID)
        self.assertFalse(active_strikes(self.mario).exists())


class OutcomeLogTests(OutcomeTestCase):
    def test_rnf07_outcomes_logged(self):
        booking = insert_booking(self.mario, "tennis_1", PAST)
        self.set(booking, S.NO_SHOW)
        self.correct(booking, S.PAID)
        logs = list(ActionLog.objects.filter(object_id=booking.pk).order_by("pk"))
        self.assertEqual([log.action for log in logs], ["booking_outcome_set", "booking_outcome_corrected"])
        first, second = logs
        self.assertEqual((first.before["status"], first.after["status"]), ("booked", "no_show"))
        self.assertEqual(first.after["outcome_at"], "2026-10-20T10:00:00+02:00")
        self.assertEqual([m["kind"] for m in first.after["movements"]], ["charge"])
        self.assertEqual([s["kind"] for s in first.after["strikes"]], ["no_show"])
        self.assertEqual(second.after["movements"][0]["voided_at"], "2026-10-20T10:00:00+02:00")
        self.assertEqual(second.after["strikes"][0]["removal_cause"], "correction")
