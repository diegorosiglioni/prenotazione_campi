"""Page layout shared by every page: the top bar (piano 8, scelta 4).

No requirement covers the menu itself; these tests guard the choice of the plan.
"""

from django.test import TestCase
from django.urls import reverse

from accounts.tests.helpers import make_admin, make_member


def current_links(response):
    """The menu links marked as the current page."""
    html = response.content.decode()
    return html.count('aria-current="page"')


class TopBarTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.member = make_member(card_code="MARIO", must_change_password=False)

    def get(self, name, user, *args):
        self.client.force_login(user)
        return self.client.get(reverse(name, args=args))

    def test_layout_member_menu_marks_current_page(self):
        for name in ("calendar", "my_bookings", "notifications", "account", "password_change"):
            with self.subTest(page=name):
                response = self.get(name, self.member)
                self.assertContains(response, f'href="{reverse(name)}" aria-current="page"')
                self.assertEqual(current_links(response), 1)

    def test_layout_admin_menu_marks_current_page(self):
        for name in ("calendar", "staff_to_close", "staff_money", "staff_takings", "staff_users", "staff_courts"):
            with self.subTest(page=name):
                response = self.get(name, self.admin)
                self.assertContains(response, f'href="{reverse(name)}" aria-current="page"')
                self.assertEqual(current_links(response), 1)

    def test_layout_admin_user_pages_mark_users(self):
        for response in (
            self.get("staff_user_create", self.admin),
            self.get("staff_user_detail", self.admin, self.member.pk),
        ):
            self.assertContains(response, f'href="{reverse("staff_users")}" aria-current="page"')
            self.assertEqual(current_links(response), 1)

    def test_layout_menu_split_in_two_groups(self):
        response = self.get("calendar", self.member)
        self.assertContains(response, 'class="nav-group nav-main"')
        self.assertContains(response, 'class="nav-group nav-account"')

    def test_layout_login_page_has_no_menu(self):
        response = self.client.get(reverse("login"))
        self.assertNotContains(response, "nav-group")
        self.assertNotContains(response, 'aria-current="page"')
