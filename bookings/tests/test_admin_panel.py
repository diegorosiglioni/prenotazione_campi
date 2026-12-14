"""Services of the admin panel: bookings to close, debts and refunds of all members, daily takings."""

import datetime
from decimal import Decimal

from django.test import TestCase

from accounts.tests.helpers import make_admin, make_member
from bookings.models import Booking, Movement
from bookings.services.cancellation import cancel_booking
from bookings.services.outcomes import bookings_to_close, correct_outcome, set_outcome, to_close_count
from bookings.services.payments import (
    all_open_debts,
    all_refunds_due,
    daily_takings,
    register_refund,
    register_settlement,
)
from bookings.tests.helpers import insert_booking, rome
from common.clock import fixed_now

NOW = rome(2026, 10, 20, 10, 0)
S = Booking.Status


class AdminPanelTestCase(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.mario = make_member(card_code="MARIO", last_name="Rossi")
        self.lucia = make_member(card_code="LUCIA", first_name="Lucia", last_name="Bianchi")
        self.anna = make_member(card_code="ANNA", first_name="Anna", last_name="Neri")

    def outcome(self, booking, status, correct=False):
        with fixed_now(NOW):
            return (correct_outcome if correct else set_outcome)(self.admin, booking, status)

    def as_rows(self, rows):
        return [(booking.pk, amount) for booking, amount in rows]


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


class AllDebtsTests(AdminPanelTestCase):
    """Funzioni admin, punto 8: open debts of every member (RF-26)."""

    def test_rf26_all_open_debts_across_members(self):
        mario_old = insert_booking(self.mario, "tennis_1", rome(2026, 10, 15, 18, 0))
        mario_new = insert_booking(self.mario, "football", rome(2026, 10, 18, 18, 0))
        lucia_unpaid = insert_booking(self.lucia, "bocce", rome(2026, 10, 17, 18, 0))
        self.outcome(mario_new, Booking.Status.NO_SHOW)
        self.outcome(lucia_unpaid, Booking.Status.UNPAID)
        # Settled debt: gone.
        mario_settled = insert_booking(self.mario, "basketball", rome(2026, 10, 19, 18, 0))
        self.outcome(mario_settled, Booking.Status.NO_SHOW)
        with fixed_now(NOW):
            register_settlement(self.admin, mario_settled)
        # Mario's second strike blocked the account; debts stay. A later outcome still counts.
        self.outcome(mario_old, Booking.Status.UNPAID)
        # Corrected to paid: the charge is voided.
        anna_corrected = insert_booking(self.anna, "basketball", rome(2026, 10, 16, 18, 0))
        self.outcome(anna_corrected, Booking.Status.NO_SHOW)
        self.outcome(anna_corrected, Booking.Status.PAID, correct=True)
        # Paid and cancelled by the admin with a charge: the payment covers it (RF-17).
        lucia_charged = insert_booking(self.lucia, "tennis_2", NOW + datetime.timedelta(hours=1))
        self.outcome(lucia_charged, Booking.Status.PAID)
        with fixed_now(NOW):
            cancel_booking(self.admin, lucia_charged, charge=True)
        # A deactivated member keeps the debt (RF-40).
        verdi = make_member(card_code="VERDI", first_name="Carlo", last_name="Verdi", is_active=False)
        verdi_debt = insert_booking(verdi, "football", rome(2026, 10, 16, 18, 0))
        self.outcome(verdi_debt, Booking.Status.NO_SHOW)

        # By surname (Bianchi, Rossi, Verdi), then by date.
        self.assertEqual(
            self.as_rows(all_open_debts()),
            [
                (lucia_unpaid.pk, Decimal("10.00")),
                (mario_old.pk, Decimal("18.00")),
                (mario_new.pk, Decimal("60.00")),
                (verdi_debt.pk, Decimal("60.00")),
            ],
        )

    def test_rf48_all_refunds_due_across_members(self):
        future = rome(2026, 10, 25, 18, 0)
        mario_own = insert_booking(self.mario, "tennis_1", future)
        lucia_admin = insert_booking(self.lucia, "bocce", future)
        anna_refunded = insert_booking(self.anna, "basketball", future)
        anna_still_paid = insert_booking(self.anna, "football", rome(2026, 10, 26, 18, 0))
        for booking in (mario_own, lucia_admin, anna_refunded, anna_still_paid):
            self.outcome(booking, Booking.Status.PAID)
        with fixed_now(NOW):
            cancel_booking(self.mario, mario_own)
            cancel_booking(self.admin, lucia_admin)
            cancel_booking(self.admin, anna_refunded)
            register_refund(self.admin, anna_refunded)
        self.assertEqual(
            self.as_rows(all_refunds_due()),
            [(lucia_admin.pk, Decimal("10.00")), (mario_own.pk, Decimal("18.00"))],
        )


class DailyTakingsTests(AdminPanelTestCase):
    """Funzioni admin, punto 11: cash of one day = payments + settlements - refunds (RF-56)."""

    def test_rf56_daily_takings_totals(self):
        paid = insert_booking(self.mario, "tennis_1", rome(2026, 10, 19, 18, 0))
        self.outcome(paid, Booking.Status.PAID)
        settled = insert_booking(self.lucia, "basketball", rome(2026, 10, 18, 18, 0))
        self.outcome(settled, Booking.Status.NO_SHOW)  # the charge is not cash
        refunded = insert_booking(self.anna, "bocce", rome(2026, 10, 25, 18, 0))
        self.outcome(refunded, Booking.Status.PAID)
        # A payment voided by a correction does not count (choice 6 of piano 7).
        corrected = insert_booking(self.mario, "football", rome(2026, 10, 18, 18, 0))
        self.outcome(corrected, Booking.Status.PAID)
        self.outcome(corrected, Booking.Status.UNPAID, correct=True)
        with fixed_now(NOW):
            register_settlement(self.admin, settled)
            cancel_booking(self.admin, refunded)
            register_refund(self.admin, refunded)
        # Another day.
        other_day = insert_booking(self.lucia, "tennis_2", rome(2026, 10, 19, 18, 0))
        with fixed_now(rome(2026, 10, 19, 20, 0)):
            set_outcome(self.admin, other_day, Booking.Status.PAID)

        takings = daily_takings(datetime.date(2026, 10, 20))
        self.assertEqual(
            [(movement.booking_id, movement.kind) for movement in takings.rows],
            [
                (paid.pk, Movement.Kind.PAYMENT),
                (refunded.pk, Movement.Kind.PAYMENT),
                (settled.pk, Movement.Kind.SETTLEMENT),
                (refunded.pk, Movement.Kind.REFUND),
            ],
        )
        self.assertEqual(takings.payments, Decimal("28.00"))
        self.assertEqual(takings.settlements, Decimal("25.00"))
        self.assertEqual(takings.refunds, Decimal("10.00"))
        self.assertEqual(takings.total, Decimal("43.00"))

        empty = daily_takings(datetime.date(2026, 10, 21))
        self.assertEqual((empty.rows, empty.total), ([], Decimal("0")))

    def payment_at(self, booking, instant):
        return Movement.objects.create(
            member=booking.member, booking=booking, kind=Movement.Kind.PAYMENT, amount=booking.price,
            created_by=self.admin, created_at=instant,
        )

    def test_rnf03_daily_takings_use_italian_date(self):
        utc = datetime.timezone.utc
        first = insert_booking(self.mario, "tennis_1", rome(2026, 10, 18, 18, 0))
        second = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 19, 18, 0))
        third = insert_booking(self.anna, "tennis_1", rome(2026, 10, 20, 18, 0))
        fourth = insert_booking(self.mario, "bocce", rome(2026, 10, 21, 18, 0))
        # 25/10/2026: summer time ends in Italy (02:00 UTC+2 -> UTC+1).
        self.payment_at(first, datetime.datetime(2026, 10, 24, 21, 30, tzinfo=utc))  # 24/10 23:30 in Italy
        self.payment_at(second, datetime.datetime(2026, 10, 24, 22, 30, tzinfo=utc))  # 25/10 00:30 in Italy
        self.payment_at(third, datetime.datetime(2026, 10, 25, 22, 30, tzinfo=utc))  # 25/10 23:30 in Italy
        self.payment_at(fourth, datetime.datetime(2026, 10, 25, 23, 30, tzinfo=utc))  # 26/10 00:30 in Italy
        takings = daily_takings(datetime.date(2026, 10, 25))
        self.assertEqual([movement.booking_id for movement in takings.rows], [second.pk, third.pk])
        self.assertEqual(takings.total, Decimal("36.00"))
