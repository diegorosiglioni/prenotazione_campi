from django.core.exceptions import PermissionDenied
from django.test import TestCase

from accounts.tests.helpers import make_admin, make_member
from audit.models import ActionLog
from bookings.models import Booking, Strike, SystemReason
from bookings.services.booking import create_booking
from bookings.services.outcomes import set_outcome
from bookings.services.payments import member_debt, refund_amount
from bookings.services.sanctions import active_strikes, remove_strike, unblock_member
from bookings.tests.helpers import court, insert_booking, rome
from common.clock import fixed_now

NOW = rome(2026, 10, 20, 10, 0)


class SanctionsTestCase(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.mario = make_member(card_code="MARIO")

    def past(self, day, court_code="tennis_1"):
        return insert_booking(self.mario, court_code, rome(2026, 10, day, 18, 0))

    def no_show(self, booking):
        with fixed_now(NOW):
            return set_outcome(self.admin, booking, Booking.Status.NO_SHOW)

    def reload(self, *objects):
        for item in objects:
            item.refresh_from_db()


class SecondStrikeTests(SanctionsTestCase):
    def test_rf27_first_strike_does_not_block(self):
        self.no_show(self.past(18))
        self.mario.refresh_from_db()
        self.assertEqual(active_strikes(self.mario).count(), 1)
        self.assertFalse(self.mario.is_blocked)
        with fixed_now(NOW):
            create_booking(self.mario, self.mario, court("bocce"), rome(2026, 10, 25, 18, 0))

    def test_rf28_second_strike_blocks_and_cancels_future_bookings(self):
        first, second = self.past(18), self.past(19)
        in_progress = insert_booking(self.mario, "bocce", rome(2026, 10, 20, 9, 30))
        future = insert_booking(self.mario, "tennis_1", rome(2026, 10, 25, 18, 0))
        paid_future = insert_booking(self.mario, "tennis_1", rome(2026, 10, 26, 18, 0))
        with fixed_now(NOW):
            set_outcome(self.admin, paid_future, Booking.Status.PAID)
        self.no_show(first)
        self.mario.refresh_from_db()
        self.assertFalse(self.mario.is_blocked)

        self.no_show(second)
        self.reload(self.mario, in_progress, future, paid_future)
        self.assertTrue(self.mario.is_blocked)
        for booking in (future, paid_future):
            self.assertEqual(booking.status, Booking.Status.SYSTEM_CANCELLED)
            self.assertEqual(booking.system_reason, SystemReason.ACCOUNT_BLOCKED)
        self.assertEqual(in_progress.status, Booking.Status.BOOKED)
        # The paid booking cancelled by the system must be refunded (RF-48).
        self.assertEqual(refund_amount(paid_future), paid_future.price)
        self.assertEqual(ActionLog.objects.filter(action="user_blocked").count(), 1)
        with fixed_now(NOW), self.assertRaisesMessage(Exception, "account_blocked"):
            create_booking(self.mario, self.mario, court("bocce"), rome(2026, 10, 27, 18, 0))

    def test_rf28_strike_on_blocked_account_only_recorded(self):
        for day in (17, 18, 19):
            self.no_show(self.past(day))
        self.mario.refresh_from_db()
        self.assertTrue(self.mario.is_blocked)
        self.assertEqual(active_strikes(self.mario).count(), 3)
        self.assertEqual(ActionLog.objects.filter(action="user_blocked").count(), 1)


class RemovalAndUnblockTests(SanctionsTestCase):
    def test_rf52_manual_strike_removal_does_not_unblock(self):
        self.no_show(self.past(18))
        self.no_show(self.past(19))
        strike = active_strikes(self.mario).first()
        with fixed_now(NOW):
            remove_strike(self.admin, strike)
            remove_strike(self.admin, strike)  # already removed: nothing happens
        self.reload(self.mario, strike)
        self.assertEqual((strike.removed_at, strike.removal_cause), (NOW, Strike.RemovalCause.MANUAL))
        self.assertTrue(self.mario.is_blocked)
        self.assertEqual(ActionLog.objects.filter(action="strike_removed").count(), 1)

    def test_rf29_unblock_clears_strikes_keeps_debt(self):
        first, second = self.past(18), self.past(19)
        future = insert_booking(self.mario, "tennis_1", rome(2026, 10, 25, 18, 0))
        self.no_show(first)
        self.no_show(second)
        with fixed_now(NOW):
            unblock_member(self.admin, self.mario)
            unblock_member(self.admin, self.mario)  # not blocked any more: nothing happens
        self.reload(self.mario, future)
        self.assertFalse(self.mario.is_blocked)
        self.assertFalse(active_strikes(self.mario).exists())
        self.assertEqual(
            set(Strike.objects.values_list("removal_cause", flat=True)), {Strike.RemovalCause.UNBLOCK}
        )
        self.assertEqual(member_debt(self.mario), first.price + second.price)
        # Cancelled bookings do not come back (RF-29).
        self.assertEqual(future.status, Booking.Status.SYSTEM_CANCELLED)
        self.assertEqual(ActionLog.objects.filter(action="user_unblocked").count(), 1)
        with fixed_now(NOW):
            create_booking(self.mario, self.mario, court("bocce"), rome(2026, 10, 27, 18, 0))

    def test_rf01_only_admin_removes_strikes_and_unblocks(self):
        self.no_show(self.past(18))
        strike = active_strikes(self.mario).get()
        with fixed_now(NOW):
            with self.assertRaises(PermissionDenied):
                remove_strike(self.mario, strike)
            with self.assertRaises(PermissionDenied):
                unblock_member(self.mario, self.mario)
        strike.refresh_from_db()
        self.assertTrue(strike.is_active)
