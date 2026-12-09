"""Pages of the admin panel: to close, debts and refunds, daily takings."""

from django.test import TestCase
from django.urls import reverse

from accounts.tests.helpers import make_admin, make_member
from bookings.tests.helpers import insert_booking, rome
from common.clock import fixed_now

NOW = rome(2026, 10, 20, 10, 0)

ADMIN_PAGES = ["staff_to_close"]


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
        self.assertContains(self.get(reverse("notifications"), self.admin), f'<a href="{url}">Da chiudere (0)</a>', html=True)
        insert_booking(self.mario, "tennis_1", rome(2026, 10, 18, 18, 0))
        insert_booking(self.lucia, "tennis_2", rome(2026, 10, 19, 18, 0))
        insert_booking(self.lucia, "bocce", rome(2026, 10, 21, 18, 0))
        self.assertContains(self.get(reverse("notifications"), self.admin), f'<a href="{url}">Da chiudere (2)</a>', html=True)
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
        self.assertContains(response, "To close (1)")

