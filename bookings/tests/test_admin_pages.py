"""Pages of the admin panel: to close, debts and refunds, daily takings."""

import datetime

from django.test import TestCase
from django.urls import reverse

from accounts.tests.helpers import make_admin, make_member
from audit.models import ActionLog
from bookings.models import Booking, Movement
from bookings.services.cancellation import cancel_booking
from bookings.services.outcomes import set_outcome
from bookings.tests.helpers import insert_booking, rome
from common.clock import fixed_now

NOW = rome(2026, 10, 20, 10, 0)

ADMIN_PAGES = ["staff_to_close", "staff_money", "staff_takings"]


class AdminPageTestCase(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.mario = make_member(card_code="MARIO", must_change_password=False)
        self.lucia = make_member(
            card_code="LUCIA", first_name="Lucia", last_name="Bianchi", must_change_password=False
        )

    def get(self, url, user):
        self.client.force_login(user)
        with fixed_now(NOW):
            return self.client.get(url)

    def post(self, url, user, data=None):
        self.client.force_login(user)
        with fixed_now(NOW):
            return self.client.post(url, data or {})

    def outcome(self, booking, status):
        with fixed_now(NOW):
            set_outcome(self.admin, booking, status)

    def use_english(self, user):
        user.language = "en"
        user.save()


class PermissionTests(AdminPageTestCase):
    def test_admin_panel_pages_admin_only(self):
        for name in ADMIN_PAGES:
            with self.subTest(page=name):
                url = reverse(name)
                self.client.logout()
                response = self.client.get(url)
                self.assertRedirects(response, f"{reverse('login')}?next={url}", fetch_redirect_response=False)
                self.assertEqual(self.get(url, self.mario).status_code, 403)
                self.assertEqual(self.get(url, self.admin).status_code, 200)


class ToCloseTests(AdminPageTestCase):
    """Funzioni admin, punto 4."""

    def test_admin4_counter_in_admin_menu(self):
        url = reverse("staff_to_close")
        # Always visible, also when everything is closed.
        self.assertContains(self.get(reverse("notifications"), self.admin), f'<a href="{url}">Da chiudere<span class="nav-count">0</span></a>', html=True)
        insert_booking(self.mario, "tennis_1", rome(2026, 10, 18, 18, 0))
        insert_booking(self.lucia, "tennis_2", rome(2026, 10, 19, 18, 0))
        insert_booking(self.lucia, "bocce", rome(2026, 10, 21, 18, 0))
        self.assertContains(self.get(reverse("notifications"), self.admin), f'<a href="{url}">Da chiudere<span class="nav-count">2</span></a>', html=True)
        self.assertNotContains(self.get(reverse("notifications"), self.mario), "Da chiudere")

    def test_admin4_to_close_page(self):
        ended = insert_booking(self.lucia, "tennis_2", rome(2026, 10, 19, 18, 0))
        future = insert_booking(self.mario, "bocce", rome(2026, 10, 21, 18, 0))
        response = self.get(reverse("staff_to_close"), self.admin)
        self.assertContains(response, "<h1>Da chiudere</h1>", html=True)
        self.assertContains(response, "Lucia Bianchi")
        self.assertContains(response, "19/10/2026")
        self.assertContains(response, "18:00–19:00")
        self.assertContains(response, reverse("staff_booking_detail", args=[ended.pk]))
        self.assertNotContains(response, reverse("staff_booking_detail", args=[future.pk]))

    def test_admin4_to_close_page_empty(self):
        self.assertContains(self.get(reverse("staff_to_close"), self.admin), "Nessuna prenotazione da chiudere.")

    def test_rnf02_to_close_page_in_english(self):
        self.use_english(self.admin)
        insert_booking(self.lucia, "tennis_2", rome(2026, 10, 19, 18, 0))
        response = self.get(reverse("staff_to_close"), self.admin)
        self.assertContains(response, "<h1>To close</h1>", html=True)
        self.assertContains(response, 'To close<span class="nav-count">1</span>', html=True)


class MoneyPageTests(AdminPageTestCase):
    """Funzioni admin, punto 8: debts and refunds of all members (RF-26, RF-48, RF-54)."""

    def setUp(self):
        super().setUp()
        self.debt = insert_booking(self.mario, "tennis_1", rome(2026, 10, 18, 18, 0))
        self.outcome(self.debt, Booking.Status.NO_SHOW)
        self.refund = insert_booking(self.lucia, "bocce", rome(2026, 10, 25, 18, 0))
        self.outcome(self.refund, Booking.Status.PAID)
        with fixed_now(NOW):
            cancel_booking(self.admin, self.refund)

    def test_admin8_money_page_lists_debts_and_refunds(self):
        response = self.get(reverse("staff_money"), self.admin)
        self.assertContains(response, "<h1>Debiti e rimborsi</h1>", html=True)
        self.assertContains(response, "Mario Rossi")
        self.assertContains(response, reverse("staff_user_detail", args=[self.mario.pk]))
        self.assertContains(response, "18/10/2026 18:00")
        self.assertContains(response, "Lucia Bianchi")
        self.assertContains(response, "Totale debiti: € 18,00")
        self.assertContains(response, "Totale rimborsi: € 10,00")
        self.assertContains(response, reverse("staff_booking_detail", args=[self.debt.pk]))

    def test_admin8_settle_from_money_page(self):
        url = reverse("staff_money")
        response = self.post(url, self.admin, {"action": "settle", "booking": self.debt.pk})
        self.assertRedirects(response, url, fetch_redirect_response=False)
        self.assertTrue(self.debt.movements.filter(kind=Movement.Kind.SETTLEMENT).exists())
        self.assertTrue(ActionLog.objects.filter(action="settlement_registered", object_id=self.debt.pk).exists())
        # A second click (an old page) shows the broken rule.
        self.client.force_login(self.admin)
        with fixed_now(NOW):
            response = self.client.post(url, {"action": "settle", "booking": self.debt.pk}, follow=True)
        self.assertContains(response, "Questa prenotazione non ha un debito da saldare.")
        self.assertEqual(self.debt.movements.filter(kind=Movement.Kind.SETTLEMENT).count(), 1)

    def test_admin8_refund_from_money_page(self):
        url = reverse("staff_money")
        response = self.post(url, self.admin, {"action": "refund", "booking": self.refund.pk})
        self.assertRedirects(response, url, fetch_redirect_response=False)
        self.assertTrue(self.refund.movements.filter(kind=Movement.Kind.REFUND).exists())
        self.client.force_login(self.admin)
        with fixed_now(NOW):
            response = self.client.post(url, {"action": "refund", "booking": self.refund.pk}, follow=True)
        self.assertContains(response, "Questa prenotazione non ha un rimborso da restituire.")

    def test_admin8_money_page_bad_requests(self):
        url = reverse("staff_money")
        self.assertEqual(self.post(url, self.admin, {"action": "other", "booking": self.debt.pk}).status_code, 400)
        self.assertEqual(self.post(url, self.admin, {"action": "settle", "booking": "x"}).status_code, 400)
        self.assertEqual(self.post(url, self.admin, {"action": "settle", "booking": 999999}).status_code, 404)
        self.assertEqual(self.post(url, self.mario, {"action": "settle", "booking": self.debt.pk}).status_code, 403)

    def test_admin8_money_page_empty(self):
        self.post(reverse("staff_money"), self.admin, {"action": "settle", "booking": self.debt.pk})
        self.post(reverse("staff_money"), self.admin, {"action": "refund", "booking": self.refund.pk})
        response = self.get(reverse("staff_money"), self.admin)
        self.assertContains(response, "Nessun debito aperto.")
        self.assertContains(response, "Nessun rimborso da restituire.")

    def test_rnf02_money_page_in_english(self):
        self.use_english(self.admin)
        response = self.get(reverse("staff_money"), self.admin)
        self.assertContains(response, "<h1>Debts and refunds</h1>", html=True)
        self.assertContains(response, "Record settlement")
        self.assertContains(response, "Record refund")
        self.assertContains(response, "Total debts: € 18.00")


class TakingsPageTests(AdminPageTestCase):
    """Funzioni admin, punto 11: daily takings (RF-56)."""

    def setUp(self):
        super().setUp()
        paid = insert_booking(self.mario, "football", rome(2026, 10, 21, 18, 0))
        self.outcome(paid, Booking.Status.PAID)
        refunded = insert_booking(self.lucia, "bocce", rome(2026, 10, 25, 18, 0))
        self.outcome(refunded, Booking.Status.PAID)
        with fixed_now(NOW):
            cancel_booking(self.admin, refunded)
        self.post(reverse("staff_money"), self.admin, {"action": "refund", "booking": refunded.pk})

    def test_admin11_takings_page_today(self):
        url = reverse("staff_takings")
        response = self.get(url, self.admin)
        self.assertContains(response, "<h1>Incassi del 20/10/2026</h1>", html=True)
        self.assertContains(response, "Mario Rossi")
        self.assertContains(response, "Pagamenti: € 70,00")
        self.assertContains(response, "Saldi: € 0,00")
        self.assertContains(response, "Rimborsi: € 10,00")
        self.assertContains(response, "Totale in contanti: € 60,00")
        self.assertContains(response, "− € 10,00")
        self.assertContains(response, f'href="{url}?date=2026-10-19"')
        self.assertContains(response, f'href="{url}?date=2026-10-21"')

    def test_rf56_takings_day_navigation_in_one_row(self):
        """Observation of plan 7, section 11: day links and date field in one row, as in the calendar."""
        url = reverse("staff_takings")
        response = self.get(url, self.admin)
        html = response.content.decode()
        # Piano 10, passo 5: the same head as the calendar (links in a named nav, the date field beside it).
        head = html[html.index('<div class="day-head">'):html.index("</form>", html.index('<div class="day-head">'))]
        nav = head[head.index('<nav class="day-links" aria-label="Giorni">'):head.index("</nav>")]
        self.assertIn(f'href="{url}?date=2026-10-19"', nav)
        self.assertIn(f'href="{url}?date=2026-10-21"', nav)
        self.assertIn('<input type="date" id="takings-date" name="date" value="2026-10-20">', head)

    def test_admin11_takings_page_other_day_and_bad_date(self):
        url = reverse("staff_takings")
        response = self.get(f"{url}?date=2026-10-19", self.admin)
        self.assertContains(response, "<h1>Incassi del 19/10/2026</h1>", html=True)
        self.assertContains(response, "Nessun movimento in questo giorno.")
        self.assertContains(response, "Totale in contanti: € 0,00")
        response = self.get(f"{url}?date=not-a-date", self.admin)
        self.assertContains(response, "<h1>Incassi del 20/10/2026</h1>", html=True)

    def test_admin11_takings_page_first_and_last_date_fall_back_to_today(self):
        """Without a day before or after them, these dates are treated as invalid, not as a server error."""
        url = reverse("staff_takings")
        for date in ("0001-01-01", "9999-12-31"):
            with self.subTest(date=date):
                response = self.get(f"{url}?date={date}", self.admin)
                self.assertContains(response, "<h1>Incassi del 20/10/2026</h1>", html=True)
        # The days next to them still work.
        for date in ("0001-01-02", "9999-12-30"):
            with self.subTest(date=date):
                response = self.get(f"{url}?date={date}", self.admin)
                self.assertEqual(response.context["day"], datetime.date.fromisoformat(date))

    def test_admin_panel_menu_links(self):
        response = self.get(reverse("notifications"), self.admin)
        self.assertContains(response, f'<a href="{reverse("staff_money")}">Debiti e rimborsi</a>', html=True)
        self.assertContains(response, f'<a href="{reverse("staff_takings")}">Incassi</a>', html=True)
        response = self.get(reverse("notifications"), self.mario)
        self.assertNotContains(response, reverse("staff_money"))
        self.assertNotContains(response, reverse("staff_takings"))

    def test_rnf02_takings_page_in_english(self):
        self.use_english(self.admin)
        response = self.get(reverse("staff_takings"), self.admin)
        self.assertContains(response, "<h1>Takings of 20/10/2026</h1>", html=True)
        self.assertContains(response, "Cash total: € 60.00")
