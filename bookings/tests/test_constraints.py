"""Rules enforced by the database itself, with direct inserts and no services."""

import datetime
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.test import TestCase

from accounts.tests.helpers import make_member
from bookings.models import Booking, Movement, Strike
from bookings.tests.helpers import court, insert_booking, rome

START = rome(2026, 11, 5, 18, 0)


class BookingConstraintTests(TestCase):
    def setUp(self):
        self.mario = make_member(card_code="MARIO")
        self.lucia = make_member(card_code="LUCIA")

    def assert_rejected(self, member, court_code, start, **fields):
        with self.assertRaises(IntegrityError), transaction.atomic():
            insert_booking(member, court_code, start, **fields)

    def test_rf07_same_court_overlap_rejected_in_db(self):
        insert_booking(self.mario, "tennis_1", START)
        self.assert_rejected(self.lucia, "tennis_1", START + datetime.timedelta(minutes=30))

    def test_rf07_adjacent_slots_allowed_in_db(self):
        insert_booking(self.mario, "tennis_1", START)
        insert_booking(self.lucia, "tennis_1", START + datetime.timedelta(hours=1))
        insert_booking(self.lucia, "tennis_1", START - datetime.timedelta(hours=1))
        self.assertEqual(Booking.objects.count(), 3)

    def test_rf07_cancelled_booking_frees_slot_in_db(self):
        for status in (Booking.Status.CANCELLED, Booking.Status.ADMIN_CANCELLED, Booking.Status.SYSTEM_CANCELLED):
            insert_booking(self.mario, "tennis_1", START, status=status)
        insert_booking(self.lucia, "tennis_1", START)
        self.assertEqual(Booking.objects.count(), 4)

    def test_rf07_every_occupying_status_blocks_the_court_in_db(self):
        for status in Booking.OCCUPYING_STATUSES:
            with self.subTest(status=status):
                booking = insert_booking(self.mario, "tennis_1", START, status=status)
                self.assert_rejected(self.lucia, "tennis_1", START)
                booking.delete()

    def test_rf07_other_court_same_time_allowed_in_db(self):
        insert_booking(self.mario, "tennis_1", START)
        insert_booking(self.lucia, "tennis_2", START)
        self.assertEqual(Booking.objects.count(), 2)

    def test_req_book_06_same_member_both_tennis_courts_in_db(self):
        insert_booking(self.mario, "tennis_1", START)
        insert_booking(self.mario, "tennis_2", START)
        self.assertEqual(Booking.objects.filter(member=self.mario).count(), 2)

    def test_end_after_start_in_db(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            Booking.objects.create(
                member=self.mario,
                court=court("bocce"),
                start=START,
                end=START,
                price=Decimal("10.00"),
                created_by=self.mario,
            )

    def test_price_not_negative_in_db(self):
        self.assert_rejected(self.mario, "bocce", START, price=Decimal("-1.00"))

    def test_rf20_cancelled_status_requires_cancelled_at_in_db(self):
        for status in Booking.CANCELLED_STATUSES:
            with self.subTest(status=status):
                fields = {"system_reason": "court_blocked"} if status == Booking.Status.SYSTEM_CANCELLED else {}
                self.assert_rejected(self.mario, "tennis_1", START, status=status, cancelled_at=None, **fields)
        for status in Booking.OCCUPYING_STATUSES:
            with self.subTest(status=status):
                self.assert_rejected(self.mario, "tennis_1", START, status=status, cancelled_at=START)

    def test_rf49_outcome_by_and_outcome_at_together_in_db(self):
        self.assert_rejected(self.mario, "tennis_1", START, status=Booking.Status.PAID, outcome_by=self.mario)
        self.assert_rejected(self.mario, "tennis_1", START, status=Booking.Status.PAID, outcome_at=START)

    def test_rf18_system_reason_only_for_system_cancelled_in_db(self):
        self.assert_rejected(
            self.mario, "tennis_1", START, status=Booking.Status.SYSTEM_CANCELLED, cancelled_at=START, system_reason=""
        )
        for status in (Booking.Status.BOOKED, Booking.Status.CANCELLED, Booking.Status.ADMIN_CANCELLED):
            with self.subTest(status=status):
                self.assert_rejected(self.mario, "tennis_1", START, status=status, system_reason="court_blocked")


class StrikeAndMovementConstraintTests(TestCase):
    def setUp(self):
        self.mario = make_member(card_code="MARIO")
        self.booking = insert_booking(self.mario, "tennis_1", START, status=Booking.Status.NO_SHOW)

    def strike(self, **fields):
        fields.setdefault("kind", Strike.Kind.NO_SHOW)
        return Strike.objects.create(member=self.mario, booking=self.booking, **fields)

    def movement(self, kind, **fields):
        fields.setdefault("amount", Decimal("18.00"))
        return Movement.objects.create(
            member=self.mario, booking=self.booking, kind=kind, created_by=self.mario, **fields
        )

    def assert_rejected(self, create, *args, **fields):
        with self.assertRaises(IntegrityError), transaction.atomic():
            create(*args, **fields)

    def test_rf39_one_active_strike_per_booking_in_db(self):
        self.strike()
        self.assert_rejected(self.strike, kind=Strike.Kind.UNPAID)
        Strike.objects.update(removed_at=START, removal_cause=Strike.RemovalCause.CORRECTION)
        self.strike(kind=Strike.Kind.UNPAID)
        self.assertEqual(Strike.objects.count(), 2)

    def test_rf39_removed_at_and_cause_together_in_db(self):
        self.assert_rejected(self.strike, removed_at=START)
        self.assert_rejected(self.strike, removal_cause=Strike.RemovalCause.MANUAL)

    def test_rf54_one_valid_movement_per_kind_in_db(self):
        self.movement(Movement.Kind.CHARGE)
        self.movement(Movement.Kind.SETTLEMENT)
        self.assert_rejected(self.movement, Movement.Kind.SETTLEMENT)
        Movement.objects.filter(kind=Movement.Kind.SETTLEMENT).update(voided_at=START)
        self.movement(Movement.Kind.SETTLEMENT)
        self.assertEqual(Movement.objects.count(), 3)

    def test_rf26_movement_amount_positive_in_db(self):
        for amount in (Decimal("0.00"), Decimal("-5.00")):
            with self.subTest(amount=amount):
                self.assert_rejected(self.movement, Movement.Kind.PAYMENT, amount=amount)
