from django.test import TestCase
from django.urls import reverse

from accounts.tests.helpers import make_admin, make_member
from bookings.models import Booking
from bookings.services.outcomes import set_outcome
from bookings.tests.helpers import insert_booking, rome
from common.clock import fixed_now

NOW = rome(2026, 10, 20, 10, 0)


class MemberAreaTests(TestCase):
    """The member's own area: debt with detail, active strikes, card expiry (RF-46)."""

    def setUp(self):
        self.admin = make_admin()
        self.member = make_member(card_code="ABC1", must_change_password=False)
        self.client.force_login(self.member)

    def no_show(self, court_code, day):
        booking = insert_booking(self.member, court_code, rome(2026, 10, day, 18, 0))
        with fixed_now(NOW):
            set_outcome(self.admin, booking, Booking.Status.NO_SHOW)

    def test_rf46_member_area_without_debt(self):
        response = self.client.get(reverse("account"))
        for text in ("Scadenza tessera", "31/12/2027", "Nessun debito aperto.", "Strike attivi: 0"):
            self.assertContains(response, text)
        self.assertNotContains(response, "Account bloccato")

    def test_rf46_member_area_shows_debt_and_strikes(self):
        self.no_show("tennis_1", 18)
        response = self.client.get(reverse("account"))
        for text in ("Debito aperto", "€ 18,00", "Tennis 1", "18/10/2026", "Strike attivi: 1"):
            self.assertContains(response, text)
        self.assertNotContains(response, "Account bloccato")

    def test_rf28_member_area_shows_block(self):
        self.no_show("tennis_1", 18)
        self.no_show("football", 19)
        response = self.client.get(reverse("account"))
        for text in ("€ 78,00", "Strike attivi: 2", "Account bloccato: puoi accedere ma non prenotare."):
            self.assertContains(response, text)
        # Read the member again: the copy in memory does not know about the block.
        self.member.refresh_from_db()
        self.member.language = "en"
        self.member.save()
        response = self.client.get(reverse("account"))
        for text in ("Open debt", "Active strikes: 2", "Account blocked: you can log in but not book."):
            self.assertContains(response, text)
