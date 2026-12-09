from contextlib import contextmanager
from decimal import Decimal

from django.core.exceptions import PermissionDenied
from django.test import TestCase

from accounts.tests.helpers import make_admin, make_member
from audit.models import ActionLog
from bookings.models import Booking, Movement, Strike, SystemReason
from bookings.services.booking import cancel_by_system
from bookings.services.cancellation import cancel_booking
from bookings.services.outcomes import correct_outcome, set_outcome
from bookings.services.payments import (
    booking_debt,
    member_debt,
    open_debts,
    refund_amount,
    refunds_due,
    register_refund,
    register_settlement,
)
from bookings.tests.helpers import insert_booking, rome
from common.clock import fixed_now
from common.errors import DomainError

NOW = rome(2026, 10, 20, 10, 0)
FUTURE = rome(2026, 10, 25, 18, 0)


class PaymentsTestCase(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.mario = make_member(card_code="MARIO")

    def past(self, day, court_code="tennis_1"):
        return insert_booking(self.mario, court_code, rome(2026, 10, day, 18, 0))

    def outcome(self, booking, status):
        with fixed_now(NOW):
            return set_outcome(self.admin, booking, status)

    @contextmanager
    def assert_refused(self, code):
        with self.assertRaises(DomainError) as caught:
            yield
        self.assertEqual(caught.exception.code, code)


class DebtTests(PaymentsTestCase):
    def test_rf26_debt_is_charges_minus_payments_and_settlements(self):
        tennis, football, paid = self.past(17), self.past(18, "football"), self.past(19)
        self.outcome(tennis, Booking.Status.NO_SHOW)
        self.outcome(football, Booking.Status.UNPAID)
        self.outcome(paid, Booking.Status.PAID)
        self.assertEqual(booking_debt(tennis), Decimal("18.00"))
        self.assertEqual(booking_debt(football), Decimal("60.00"))
        self.assertEqual(booking_debt(paid), Decimal("0"))
        self.assertEqual(member_debt(self.mario), Decimal("78.00"))
        self.assertEqual([(b.pk, amount) for b, amount in open_debts(self.mario)],
                         [(tennis.pk, Decimal("18.00")), (football.pk, Decimal("60.00"))])
        # A voided charge no longer counts (RF-50).
        with fixed_now(NOW):
            correct_outcome(self.admin, tennis, Booking.Status.PAID)
        self.assertEqual(member_debt(self.mario), Decimal("60.00"))


class SettlementTests(PaymentsTestCase):
    def test_rf54_settlement_whole_amount_removes_strike(self):
        first, second = self.past(18), self.past(19)
        self.outcome(first, Booking.Status.NO_SHOW)
        self.outcome(second, Booking.Status.UNPAID)
        with fixed_now(NOW):
            register_settlement(self.admin, first)
        settlement = Movement.objects.get(kind=Movement.Kind.SETTLEMENT)
        self.assertEqual((settlement.booking, settlement.amount), (first, first.price))
        self.assertEqual(booking_debt(first), Decimal("0"))
        strike = Strike.objects.get(booking=first)
        self.assertEqual((strike.removed_at, strike.removal_cause), (NOW, Strike.RemovalCause.SETTLEMENT))
        self.assertTrue(Strike.objects.get(booking=second).is_active)
        # The settlement does not unblock the account (RF-39).
        self.mario.refresh_from_db()
        self.assertTrue(self.mario.is_blocked)
        log = ActionLog.objects.get(action="settlement_registered")
        self.assertEqual(log.object_id, first.pk)

    def test_rf54_settlement_refused_without_debt(self):
        paid, no_show = self.past(18), self.past(19)
        self.outcome(paid, Booking.Status.PAID)
        self.outcome(no_show, Booking.Status.NO_SHOW)
        with fixed_now(NOW):
            with self.assert_refused("no_debt_to_settle"):
                register_settlement(self.admin, paid)
            register_settlement(self.admin, no_show)
            with self.assert_refused("no_debt_to_settle"):
                register_settlement(self.admin, no_show)
        self.assertEqual(Movement.objects.filter(kind=Movement.Kind.SETTLEMENT).count(), 1)

    def test_rf01_only_admin_registers_money(self):
        booking = self.past(18)
        self.outcome(booking, Booking.Status.NO_SHOW)
        with fixed_now(NOW):
            with self.assertRaises(PermissionDenied):
                register_settlement(self.mario, booking)
            with self.assertRaises(PermissionDenied):
                register_refund(self.mario, booking)


class RefundTests(PaymentsTestCase):
    def paid_future(self, start=FUTURE, court_code="tennis_1"):
        booking = insert_booking(self.mario, court_code, start)
        self.outcome(booking, Booking.Status.PAID)
        return booking

    def test_rf48_refund_due_after_every_cancellation_without_charge(self):
        by_member = self.paid_future()
        by_admin = self.paid_future(rome(2026, 10, 26, 18, 0))
        by_system = self.paid_future(rome(2026, 10, 27, 18, 0))
        with fixed_now(NOW):
            cancel_booking(self.mario, by_member)
            cancel_booking(self.admin, by_admin)
            cancel_by_system(Booking.objects.filter(pk=by_system.pk), SystemReason.COURT_BLOCKED)
        for booking in (by_member, by_admin, by_system):
            booking.refresh_from_db()
            self.assertEqual(refund_amount(booking), booking.price)
        self.assertEqual([b.pk for b, _ in refunds_due(self.mario)], [by_member.pk, by_admin.pk, by_system.pk])

    def test_rf48_no_refund_without_payment_or_while_active(self):
        booked = insert_booking(self.mario, "tennis_1", FUTURE)
        paid = self.paid_future(rome(2026, 10, 26, 18, 0))
        with fixed_now(NOW):
            cancel_booking(self.mario, booked)
        booked.refresh_from_db()
        paid.refresh_from_db()
        self.assertIsNone(refund_amount(booked))
        self.assertIsNone(refund_amount(paid))

    def test_rf48_refund_registered_once(self):
        booking = self.paid_future()
        with fixed_now(NOW):
            with self.assert_refused("no_refund_due"):
                register_refund(self.admin, booking)
            cancel_booking(self.mario, booking)
            register_refund(self.admin, booking)
            with self.assert_refused("no_refund_due"):
                register_refund(self.admin, booking)
        refund = Movement.objects.get(kind=Movement.Kind.REFUND)
        self.assertEqual((refund.amount, refund.created_by), (booking.price, self.admin))
        self.assertIsNone(refund_amount(booking))
        self.assertTrue(ActionLog.objects.filter(action="refund_registered", object_id=booking.pk).exists())
