"""Notifications created by the existing services (requisiti, "Notifiche interne")."""

import datetime

from django.db import transaction
from django.test import TestCase
from django.utils import translation

from accounts.services import deactivate_member
from accounts.tests.helpers import make_admin, make_member
from bookings.models import Booking, SystemReason
from bookings.services.booking import create_booking
from bookings.services.cancellation import cancel_booking
from bookings.services.outcomes import correct_outcome, set_outcome
from bookings.services.payments import register_settlement
from bookings.services.sanctions import active_strikes, remove_strike, unblock_member
from bookings.tests.helpers import court, insert_booking, rome
from common.clock import fixed_now
from courts.services import block_court
from notifications.models import Notification
from notifications.texts import render

K = Notification.Kind
S = Booking.Status
NOW = rome(2026, 10, 20, 10, 0)


def notices(user, kind=None):
    queryset = Notification.objects.filter(user=user).order_by("pk")
    if kind is not None:
        queryset = queryset.filter(kind=kind)
    return list(queryset)


def start_of(notification):
    return datetime.datetime.fromisoformat(notification.params["start"])


class EventTestCase(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.mario = make_member(card_code="MARIO")
        self.lucia = make_member(card_code="LUCIA", first_name="Lucia", last_name="Bianchi")

    def past(self, member, day, court_code="tennis_1"):
        """A booking that started on `day` of October, so no-show and unpaid are allowed (RF-49)."""
        return insert_booking(member, court_code, rome(2026, 10, day, 18, 0))

    def outcome(self, booking, status):
        with fixed_now(NOW):
            return set_outcome(self.admin, booking, status)

    def correct(self, booking, status):
        with fixed_now(NOW):
            return correct_outcome(self.admin, booking, status)


class BookingEventTests(EventTestCase):
    def test_admin_booking_notifies_member(self):
        start = rome(2026, 10, 22, 18, 0)
        with fixed_now(NOW):
            booking = create_booking(self.admin, self.mario, court("tennis_1"), start)
            offered = create_booking(self.admin, self.mario, court("bocce"), rome(2026, 10, 23, 18, 0), offered=True)
        created = notices(self.mario, K.BOOKING_CREATED)
        self.assertEqual(len(created), 2)
        self.assertEqual(created[0].params["court"], "tennis_1")
        self.assertEqual(start_of(created[0]), booking.start)
        self.assertFalse(created[0].params["offered"])
        self.assertTrue(created[1].params["offered"])
        self.assertEqual(start_of(created[1]), offered.start)
        self.assertEqual(notices(self.admin), [])

    def test_member_own_booking_no_notification(self):
        with fixed_now(NOW):
            create_booking(self.mario, self.mario, court("tennis_1"), rome(2026, 10, 22, 18, 0))
        self.assertEqual(notices(self.mario), [])

    def test_rf19_admin_cancellation_notifies_member(self):
        early = insert_booking(self.mario, "tennis_1", rome(2026, 10, 22, 18, 0))
        late = insert_booking(self.mario, "tennis_2", rome(2026, 10, 20, 11, 0))
        with fixed_now(NOW):
            cancel_booking(self.admin, early, reason="Pioggia")
            cancel_booking(self.admin, late)
        cancelled = notices(self.mario, K.BOOKING_CANCELLED)
        self.assertEqual(len(cancelled), 2)
        self.assertEqual(cancelled[0].params["reason"], "Pioggia")
        self.assertEqual(start_of(cancelled[0]), early.start)
        self.assertEqual(cancelled[1].params["reason"], "")
        self.assertEqual(cancelled[1].params["court"], "tennis_2")

    def test_rf15_member_cancellation_no_notification(self):
        booking = insert_booking(self.mario, "tennis_1", rome(2026, 10, 22, 18, 0))
        with fixed_now(NOW):
            cancel_booking(self.mario, booking)
        self.assertEqual(notices(self.mario), [])

    def test_rf14_court_block_notifies_each_member(self):
        paolo = make_member(card_code="PAOLO")
        in_progress = insert_booking(paolo, "tennis_1", rome(2026, 10, 20, 9, 30))
        insert_booking(self.mario, "tennis_1", rome(2026, 10, 22, 18, 0))
        insert_booking(self.lucia, "tennis_1", rome(2026, 10, 22, 19, 0))
        insert_booking(self.lucia, "tennis_2", rome(2026, 10, 22, 19, 0) + datetime.timedelta(hours=2))
        with fixed_now(NOW):
            block_court(self.admin, court("tennis_1"), rome(2026, 10, 20, 10, 15), rome(2026, 10, 22, 23, 0))
        for member in (self.mario, self.lucia):
            with self.subTest(member=member.card_code):
                cancelled = notices(member, K.BOOKING_SYSTEM_CANCELLED)
                self.assertEqual(len(cancelled), 1)
                self.assertEqual(cancelled[0].params["reason"], SystemReason.COURT_BLOCKED)
                self.assertEqual(cancelled[0].params["court"], "tennis_1")
        # A booking already in progress is not touched, so nothing to tell (RF-14).
        in_progress.refresh_from_db()
        self.assertEqual(in_progress.status, S.BOOKED)
        self.assertEqual(notices(paolo), [])

    def test_rf40_deactivation_notifies_cancelled_bookings(self):
        booking = insert_booking(self.mario, "bocce", rome(2026, 10, 22, 18, 0))
        with fixed_now(NOW):
            deactivate_member(self.admin, self.mario)
        cancelled = notices(self.mario, K.BOOKING_SYSTEM_CANCELLED)
        self.assertEqual(len(cancelled), 1)
        self.assertEqual(cancelled[0].params["reason"], SystemReason.ACCOUNT_DEACTIVATED)
        self.assertEqual(start_of(cancelled[0]), booking.start)

    def test_notifications_belong_to_the_action_transaction(self):
        with self.assertRaises(RuntimeError), transaction.atomic():
            with fixed_now(NOW):
                create_booking(self.admin, self.mario, court("tennis_1"), rome(2026, 10, 22, 18, 0))
            raise RuntimeError("the action fails after the booking")
        self.assertEqual(notices(self.mario), [])


class StrikeEventTests(EventTestCase):
    def test_rf27_first_strike_warning(self):
        first = self.past(self.mario, 18)
        self.outcome(first, S.NO_SHOW)
        warnings = notices(self.mario, K.FIRST_STRIKE)
        self.assertEqual(len(warnings), 1)
        self.assertEqual(warnings[0].params["strike_kind"], "no_show")
        self.assertEqual(start_of(warnings[0]), first.start)

        # The second strike blocks the account: no "first strike" warning.
        self.outcome(self.past(self.mario, 19), S.UNPAID)
        self.assertEqual(len(notices(self.mario, K.FIRST_STRIKE)), 1)

    def test_rf27_no_warning_on_blocked_account(self):
        self.outcome(self.past(self.mario, 17), S.NO_SHOW)
        self.outcome(self.past(self.mario, 18), S.NO_SHOW)
        for strike in active_strikes(self.mario):
            with fixed_now(NOW):
                remove_strike(self.admin, strike)
        # One active strike again, but the account is still blocked (RF-29).
        self.outcome(self.past(self.mario, 19), S.NO_SHOW)
        self.assertEqual(len(notices(self.mario, K.FIRST_STRIKE)), 1)

    def test_rf27_first_strike_again_after_unblock(self):
        self.outcome(self.past(self.mario, 17), S.NO_SHOW)
        self.outcome(self.past(self.mario, 18), S.NO_SHOW)
        with fixed_now(NOW):
            unblock_member(self.admin, self.mario)
        self.outcome(self.past(self.mario, 19), S.NO_SHOW)
        self.assertEqual(len(notices(self.mario, K.FIRST_STRIKE)), 2)

    def test_rf27_late_cancellation_strike_warns(self):
        booking = insert_booking(self.mario, "tennis_1", rome(2026, 10, 20, 11, 0))
        with fixed_now(NOW):
            cancel_booking(self.admin, booking, strike=True)
        warnings = notices(self.mario, K.FIRST_STRIKE)
        self.assertEqual(len(warnings), 1)
        self.assertEqual(warnings[0].params["strike_kind"], "late_cancellation")

    def test_rf27_correction_between_no_show_and_unpaid_no_new_warning(self):
        booking = self.past(self.mario, 18)
        self.outcome(booking, S.NO_SHOW)
        self.correct(booking, S.UNPAID)
        self.assertEqual(len(notices(self.mario, K.FIRST_STRIKE)), 1)
        self.assertEqual(len(notices(self.mario, K.DEBT_OPENED)), 1)

    def test_rf27_correction_from_paid_warns(self):
        booking = self.past(self.mario, 18)
        self.outcome(booking, S.PAID)
        self.correct(booking, S.NO_SHOW)
        self.assertEqual(len(notices(self.mario, K.FIRST_STRIKE)), 1)

    def test_rf28_block_notifies_member_and_admin(self):
        future = insert_booking(self.mario, "bocce", rome(2026, 10, 22, 18, 0))
        self.outcome(self.past(self.mario, 17), S.NO_SHOW)
        self.assertEqual(notices(self.mario, K.ACCOUNT_BLOCKED), [])
        self.outcome(self.past(self.mario, 18), S.NO_SHOW)

        blocked = notices(self.mario, K.ACCOUNT_BLOCKED)
        self.assertEqual(len(blocked), 1)
        # Nothing is cancelled by the block, and the notice does not say so (REQ-PEN-04).
        self.assertEqual(notices(self.mario, K.BOOKING_SYSTEM_CANCELLED), [])
        future.refresh_from_db()
        self.assertEqual(future.status, S.BOOKED)
        with translation.override("it"):
            self.assertNotIn("annullat", render(blocked[0]))
        with translation.override("en"):
            self.assertNotIn("cancel", render(blocked[0]).lower())
        to_admin = notices(self.admin, K.MEMBER_BLOCKED)
        self.assertEqual(len(to_admin), 1)
        self.assertEqual(
            to_admin[0].params, {"member_id": self.mario.pk, "name": "Mario Rossi", "card_code": "MARIO"}
        )

        # A strike on an account already blocked: no new block notice (RF-28).
        self.outcome(self.past(self.mario, 19), S.NO_SHOW)
        self.assertEqual(len(notices(self.mario, K.ACCOUNT_BLOCKED)), 1)
        self.assertEqual(len(notices(self.admin, K.MEMBER_BLOCKED)), 1)

    def test_rf29_unblock_notifies_member(self):
        self.outcome(self.past(self.mario, 17), S.NO_SHOW)
        self.outcome(self.past(self.mario, 18), S.NO_SHOW)
        with fixed_now(NOW):
            unblock_member(self.admin, self.mario)
            unblock_member(self.admin, self.mario)
            unblock_member(self.admin, self.lucia)
        self.assertEqual(len(notices(self.mario, K.ACCOUNT_UNBLOCKED)), 1)
        self.assertEqual(notices(self.lucia), [])


class MoneyEventTests(EventTestCase):
    def test_rf26_debt_opened_on_no_show_and_unpaid(self):
        no_show = self.past(self.mario, 18)
        unpaid = self.past(self.lucia, 18, "bocce")
        self.outcome(no_show, S.NO_SHOW)
        self.outcome(unpaid, S.UNPAID)
        for member, booking in ((self.mario, no_show), (self.lucia, unpaid)):
            with self.subTest(member=member.card_code):
                debts = notices(member, K.DEBT_OPENED)
                self.assertEqual(len(debts), 1)
                self.assertEqual(debts[0].params["amount"], str(booking.price))
                self.assertEqual(debts[0].params["court"], booking.court.code)

    def test_rf23_paid_and_offered_no_debt(self):
        self.outcome(self.past(self.mario, 18), S.PAID)
        self.outcome(self.past(self.mario, 19), S.OFFERED)
        self.assertEqual(notices(self.mario), [])

    def test_rf50_debt_opened_on_correction_from_paid(self):
        booking = self.past(self.mario, 18)
        self.outcome(booking, S.PAID)
        self.correct(booking, S.UNPAID)
        self.assertEqual(len(notices(self.mario, K.DEBT_OPENED)), 1)

    def test_rf50_no_debt_notice_on_correction_to_paid(self):
        booking = self.past(self.mario, 18)
        self.outcome(booking, S.NO_SHOW)
        self.correct(booking, S.PAID)
        self.assertEqual(len(notices(self.mario, K.DEBT_OPENED)), 1)

    def test_rf17_debt_opened_on_late_cancellation_with_charge(self):
        booked = insert_booking(self.mario, "tennis_1", rome(2026, 10, 20, 11, 0))
        paid = insert_booking(self.lucia, "tennis_2", rome(2026, 10, 20, 11, 0))
        self.outcome(paid, S.PAID)
        with fixed_now(NOW):
            cancel_booking(self.admin, booked, charge=True)
            cancel_booking(self.admin, paid, charge=True)
        debts = notices(self.mario, K.DEBT_OPENED)
        self.assertEqual(len(debts), 1)
        self.assertEqual(debts[0].params["amount"], str(booked.price))
        # The payment covers the charge: no debt, no notice (RF-17).
        self.assertEqual(notices(self.lucia, K.DEBT_OPENED), [])

    def test_rf39_strike_removed_after_settlement(self):
        booking = self.past(self.mario, 18)
        self.outcome(booking, S.NO_SHOW)
        with fixed_now(NOW):
            register_settlement(self.admin, booking)
        removed = notices(self.mario, K.STRIKE_REMOVED)
        self.assertEqual(len(removed), 1)
        self.assertFalse(removed[0].params["still_blocked"])
        self.assertEqual(start_of(removed[0]), booking.start)

    def test_rf39_strike_removed_on_blocked_account(self):
        first = self.past(self.mario, 17)
        self.outcome(first, S.NO_SHOW)
        self.outcome(self.past(self.mario, 18), S.NO_SHOW)
        with fixed_now(NOW):
            register_settlement(self.admin, first)
        self.assertTrue(notices(self.mario, K.STRIKE_REMOVED)[0].params["still_blocked"])

    def test_rf39_no_notice_when_strike_already_removed(self):
        booking = self.past(self.mario, 18)
        self.outcome(booking, S.NO_SHOW)
        with fixed_now(NOW):
            remove_strike(self.admin, active_strikes(self.mario).get())
            register_settlement(self.admin, booking)
        self.assertEqual(notices(self.mario, K.STRIKE_REMOVED), [])
