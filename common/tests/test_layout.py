"""Page layout shared by every page: the top bar (piano 8, scelta 4; piano 10, passo 2).

No requirement covers the menu itself; these tests guard the choices of the plans and
name the point of the review (docs/piani/10-aspetto-revisione.md) they check.
"""

import re

from django.templatetags.static import static
from django.test import TestCase
from django.urls import reverse

from accounts.tests.helpers import make_admin, make_member
from bookings.tests.helpers import insert_booking, rome
from common.clock import fixed_now
from notifications.models import Notification
from notifications.services import notify

# The member has no general calendar: the start page (one button per sport) takes its place.
MEMBER_PAGES = ("home", "my_bookings", "notifications", "account", "password_change", "privacy")
ADMIN_PAGES = ("calendar", "staff_to_close", "staff_money", "staff_takings", "staff_users", "staff_courts")


def current_links(response):
    """The menu links marked as the current page."""
    html = response.content.decode()
    return html.count('aria-current="page"')


def header_html(response):
    """Only the top bar of the page."""
    html = response.content.decode()
    return html[html.index("<header") : html.index("</header>")]


def page_title(response):
    return re.search(r"<title>(.*?)</title>", response.content.decode(), re.S).group(1)


class TopBarTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.member = make_member(card_code="MARIO", must_change_password=False)

    def get(self, name, user, *args, query=""):
        self.client.force_login(user)
        return self.client.get(reverse(name, args=args) + query)

    def test_layout_member_menu_marks_current_page(self):
        for name in ("home", "my_bookings", "notifications", "account"):
            with self.subTest(page=name):
                response = self.get(name, self.member)
                self.assertContains(response, f'href="{reverse(name)}" aria-current="page"')
                self.assertEqual(current_links(response), 1)

    def test_layout_admin_menu_marks_current_page(self):
        # "Calendario" leads to the start page; the calendars opened from it keep it marked.
        for name in ADMIN_PAGES:
            with self.subTest(page=name):
                response = self.get(name, self.admin)
                marked = "home" if name == "calendar" else name
                self.assertContains(response, f'href="{reverse(marked)}" aria-current="page"')
                self.assertEqual(current_links(response), 1)

    def test_layout_calendars_mark_the_calendar_tab(self):
        for user, response in (
            (self.member, self.get("sport_calendar", self.member, "tennis")),
            (self.admin, self.get("sport_calendar", self.admin, "bocce")),
            (self.admin, self.get("home", self.admin)),
        ):
            with self.subTest(user=user.card_code):
                self.assertContains(response, f'href="{reverse("home")}" aria-current="page"')
                self.assertEqual(current_links(response), 1)

    def test_layout_admin_user_pages_mark_users(self):
        for response in (
            self.get("staff_user_create", self.admin),
            self.get("staff_user_detail", self.admin, self.member.pk),
        ):
            self.assertContains(response, f'href="{reverse("staff_users")}" aria-current="page"')
            self.assertEqual(current_links(response), 1)

    def test_layout_summary_and_cancellation_mark_their_tab(self):
        # F16: the booking summary belongs to the calendar, the cancellation to "Le mie prenotazioni".
        with fixed_now(rome(2026, 12, 12, 9, 0)):
            booking = insert_booking(self.member, "tennis_1", rome(2026, 12, 20, 10, 0))
            summary = self.get("book", self.member, query="?court=tennis_1&date=2026-12-20&time=11:00")
            cancellation = self.get("cancel_booking", self.member, booking.pk)
        self.assertContains(summary, f'href="{reverse("home")}" aria-current="page"')
        self.assertEqual(current_links(summary), 1)
        self.assertContains(cancellation, f'href="{reverse("my_bookings")}" aria-current="page"')
        self.assertEqual(current_links(cancellation), 1)

    def test_layout_password_change_marks_account(self):
        # F34: "Cambia password" left the bar; its page belongs to "Il mio account".
        response = self.get("password_change", self.member)
        self.assertContains(response, f'href="{reverse("account")}" aria-current="page"')
        self.assertEqual(current_links(response), 1)

    def test_layout_password_change_only_in_account_page(self):
        # F34: reachable from "Il mio account", not from the bar.
        for user in (self.member, self.admin):
            with self.subTest(user=user.card_code):
                self.assertNotIn(reverse("password_change"), header_html(self.get("calendar", user)))
                self.assertContains(self.get("account", user), f'href="{reverse("password_change")}"')

    def test_layout_menu_split_in_two_groups(self):
        response = self.get("home", self.member)
        self.assertContains(response, 'class="nav-group nav-main"')
        self.assertContains(response, 'class="nav-group nav-account"')

    def test_layout_menus_have_a_name(self):
        # U7: a screen reader tells the two menus apart.
        for user in (self.member, self.admin):
            with self.subTest(user=user.card_code):
                response = self.get("home", user)
                self.assertContains(response, '<nav class="nav-group nav-main" aria-label="Pagine">')
                self.assertContains(response, '<nav class="nav-group nav-account" aria-label="Account">')

    def test_layout_site_name_links_to_home(self):
        # F33: the name leads to the start page, with one button per sport.
        logged_in = self.get("my_bookings", self.member)
        self.client.logout()
        for response in (logged_in, self.client.get(reverse("login"))):
            self.assertContains(response, f'<a class="site-name" href="{reverse("home")}">')

    def test_layout_unread_count_in_a_badge(self):
        # F36: the number stands out, and a screen reader hears what it counts.
        notify(self.member, Notification.Kind.MEMBER_BLOCKED, member_id=self.member.pk, name="Mario Rossi", card_code="MARIO")
        notify(self.member, Notification.Kind.MEMBER_BLOCKED, member_id=self.member.pk, name="Mario Rossi", card_code="MARIO")
        response = self.get("account", self.member)
        self.assertContains(
            response,
            '<span class="nav-count">2</span><span class="visually-hidden">non lette</span>',
            html=True,
        )

    def test_layout_login_page_has_no_menu(self):
        response = self.client.get(reverse("login"))
        self.assertNotContains(response, "nav-group")
        self.assertNotContains(response, 'aria-current="page"')


class CommonPartsTests(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.member = make_member(card_code="MARIO", must_change_password=False)

    def pages(self):
        """Every kind of page: logged out, member, admin."""
        yield "login", self.client.get(reverse("login"))
        self.client.force_login(self.member)
        for name in MEMBER_PAGES:
            yield name, self.client.get(reverse(name))
        self.client.force_login(self.admin)
        for name in ADMIN_PAGES + ("staff_user_create",):
            yield name, self.client.get(reverse(name))
        yield "staff_user_detail", self.client.get(reverse("staff_user_detail", args=[self.member.pk]))
        yield "404", self.client.get("/pagina-che-non-esiste/")

    def test_layout_skip_link_on_every_page(self):
        # U4: the first link jumps over the bar to the content.
        for name, response in self.pages():
            with self.subTest(page=name):
                html = response.content.decode()
                self.assertIn('<main id="contenuto">', html)
                first_link = re.search(r"<a [^>]*>.*?</a>", html, re.S).group(0)
                self.assertEqual(first_link, '<a class="skip-link" href="#contenuto">Vai al contenuto</a>')

    def test_layout_tab_title_names_page_and_site(self):
        # U5: "Pagina · Palle Girate" on every page.
        for name, response in self.pages():
            with self.subTest(page=name):
                title = page_title(response)
                self.assertTrue(title.endswith(" · Palle Girate"), title)
                self.assertFalse(title.startswith(" "), title)

    def test_layout_logo_and_tab_icon_on_every_page(self):
        # Name and logo of the club (decisioni.md, 2026-12-14). The logo is decoration:
        # empty alt, the name next to it is read instead.
        logo = f'<img class="site-logo" src="{static("img/logo.png")}" alt="" width="52" height="52">'
        icon = f'<link rel="icon" type="image/png" href="{static("img/favicon.png")}">'
        for name, response in self.pages():
            with self.subTest(page=name):
                html = response.content.decode()
                self.assertIn(f"{logo}Palle Girate</a>", html)
                self.assertIn(icon, html)

    def test_layout_login_page_shows_large_logo(self):
        response = self.client.get(reverse("login"))
        self.assertContains(response, f'<img class="login-logo" src="{static("img/logo.png")}" alt=""', count=1)

    def test_layout_tab_title_examples(self):
        self.assertEqual(page_title(self.client.get(reverse("login"))), "Accedi · Palle Girate")
        self.client.force_login(self.member)
        # The calendar puts the day first (U3), then the sport.
        tennis = reverse("sport_calendar", args=["tennis"])
        self.assertRegex(page_title(self.client.get(tennis)), r"^\w+ \d\d/\d\d/\d{4} · Tennis · Palle Girate$")
        self.assertEqual(page_title(self.client.get(reverse("account"))), "Il mio account · Palle Girate")

    def test_rnf02_common_parts_in_english(self):
        self.member.language = "en"
        self.member.save()
        notify(self.member, Notification.Kind.MEMBER_BLOCKED, member_id=self.member.pk, name="Mario Rossi", card_code="MARIO")
        self.client.force_login(self.member)
        response = self.client.get(reverse("sport_calendar", args=["football"]))
        self.assertContains(response, '<a class="skip-link" href="#contenuto">Skip to content</a>')
        self.assertRegex(page_title(response), r"^\w+ \d\d/\d\d/\d{4} · Football · Palle Girate$")
        self.assertContains(response, 'aria-label="Pages"')
        self.assertContains(response, 'aria-label="Account"')
        self.assertContains(response, '<span class="visually-hidden">unread</span>')


class OtherPagesTests(TestCase):
    """Piano 10, passo 5: the other pages speak the calendar's language (court signs and colours)."""

    NOW = rome(2026, 12, 12, 9, 0)

    def setUp(self):
        self.admin = make_admin()
        self.member = make_member(card_code="MARIO", must_change_password=False)
        self.booking = insert_booking(self.member, "tennis_1", rome(2026, 12, 20, 10, 0))
        # Finished and without an outcome: it is in the admin's "Da chiudere".
        self.finished = insert_booking(self.member, "football", rome(2026, 12, 10, 18, 0))

    def get(self, user, name, *args, query=""):
        self.client.force_login(user)
        with fixed_now(self.NOW):
            return self.client.get(reverse(name, args=args) + query)

    def test_layout_booking_pages_carry_the_court_sign(self):
        # The summary, the cancellation and the admin's detail open with the court's sign, as in the calendar.
        sign = '<p class="ticket-sign court-tennis_1" aria-hidden="true"><span class="court-name">Tennis 1</span></p>'
        pages = {
            "summary": self.get(self.member, "book", query="?court=tennis_1&date=2026-12-20&time=11:00"),
            "cancellation": self.get(self.member, "cancel_booking", self.booking.pk),
            "detail": self.get(self.admin, "staff_booking_detail", self.booking.pk),
        }
        for name, response in pages.items():
            with self.subTest(page=name):
                self.assertContains(response, sign, count=1, html=True)

    def test_layout_court_row_hidden_under_the_sign(self):
        # Final review D14: the sign already shows the court; its row stays for screen readers only
        # (the sign is hidden from them).
        row = '<dt class="visually-hidden">Campo</dt><dd class="visually-hidden">Tennis 1</dd>'
        for name, response in (
            ("summary", self.get(self.member, "book", query="?court=tennis_1&date=2026-12-20&time=11:00")),
            ("cancellation", self.get(self.member, "cancel_booking", self.booking.pk)),
        ):
            with self.subTest(page=name):
                self.assertContains(response, row, count=1, html=True)

    def test_layout_htmx_only_on_the_calendar(self):
        # Final review D16: HTMX serves only the calendar; the cells' SemiBold is loaded in advance.
        calendar = self.get(self.member, "sport_calendar", "tennis")
        self.assertContains(calendar, "htmx.min.js", count=1)
        self.assertContains(calendar, "fonts/Barlow-SemiBold.woff2", count=1)
        for name in ("my_bookings", "account", "privacy"):
            with self.subTest(page=name):
                self.assertNotContains(self.get(self.member, name), "htmx.min.js")

    def test_layout_summary_button_without_empty_box(self):
        # Finish review (passo 6): a lone "Conferma" sits under the ticket, not in an empty box;
        # the admin's summary has fields (member, offered) and keeps its box.
        query = "?court=tennis_1&date=2026-12-20&time=11:00"
        member_page = self.get(self.member, "book", query=query).content.decode()
        self.assertRegex(member_page, r'<form method="post">\s*<input type="hidden" name="csrfmiddlewaretoken"')
        self.assertNotIn('<form method="post" class="card">', member_page)
        self.assertContains(self.get(self.admin, "book", query=query), '<form method="post" class="card">')

    def test_layout_court_mark_beside_court_names(self):
        # A small square in the court's colour beside its name, in the lists.
        mark = '<span class="court-mark court-football"></span>'
        for name, response in (
            ("my_bookings", self.get(self.member, "my_bookings")),
            ("staff_to_close", self.get(self.admin, "staff_to_close")),
            ("staff_courts", self.get(self.admin, "staff_courts")),
            ("staff_user_detail", self.get(self.admin, "staff_user_detail", self.member.pk)),
        ):
            with self.subTest(page=name):
                self.assertContains(response, mark)

    def test_layout_amounts_aligned_right(self):
        response = self.get(self.admin, "staff_to_close")
        self.assertContains(response, '<td class="num">€ 60,00</td>', html=True)

    def test_layout_takings_day_links_like_calendar(self):
        url = reverse("staff_takings")
        response = self.get(self.admin, "staff_takings", query="?date=2026-12-10")
        self.assertContains(response, f'<a class="day-link" href="{url}?date=2026-12-09">Giorno prima</a>', html=True)
        self.assertContains(response, f'<a class="day-link" href="{url}?date=2026-12-11">Giorno dopo</a>', html=True)
        # No characters standing in for icons.
        self.assertNotContains(response, "←")
        self.assertNotContains(response, "→")

    def test_layout_actions_beside_the_data(self):
        # Detail pages in two columns: the data on the left, the forms on the right.
        for name, response, form in (
            ("staff_booking_detail", self.get(self.admin, "staff_booking_detail", self.finished.pk), 'value="outcome"'),
            ("staff_user_detail", self.get(self.admin, "staff_user_detail", self.member.pk), 'value="update"'),
            ("account", self.get(self.member, "account"), 'name="language"'),
        ):
            with self.subTest(page=name):
                html = response.content.decode()
                self.assertRegex(html, r'<div class="page-split( page-split-wide)?">')
                self.assertLess(html.index('<div class="page-main">'), html.index('<div class="page-side">'))
                self.assertLess(html.index('<div class="page-side">'), html.index(form))
