import datetime
from urllib.parse import urlencode

from django.test import TestCase
from django.urls import reverse

from accounts.tests.helpers import make_admin, make_member
from bookings.models import Booking, Movement, Strike
from bookings.services.cancellation import cancel_booking
from bookings.services.outcomes import set_outcome
from bookings.services.payments import booking_debt
from bookings.tests.helpers import court, insert_booking, rome
from common.clock import fixed_now
from courts.models import CourtBlock

NOW = rome(2026, 10, 20, 10, 0)
DAY = datetime.date(2026, 10, 21)


def calendar_url(day=None):
    """The general calendar, with every court: the admin's only."""
    url = reverse("calendar")
    return f"{url}?date={day.isoformat()}" if day else url


def sport_url(sport, day=None):
    """The calendar of one sport, where members (and the admin) book."""
    url = reverse("sport_calendar", args=[sport])
    return f"{url}?date={day.isoformat()}" if day else url


def book_url(court_code, day, time):
    query = urlencode({"court": court_code, "date": day.isoformat(), "time": time})
    return f"{reverse('book')}?{query}"


def escaped(url):
    return url.replace("&", "&amp;")


class PageTestCase(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.mario = make_member(card_code="MARIO", must_change_password=False)
        self.lucia = make_member(
            card_code="LUCIA", first_name="Lucia", last_name="Bianchi", must_change_password=False
        )

    def get(self, url, user, **headers):
        self.client.force_login(user)
        with fixed_now(NOW):
            return self.client.get(url, headers=headers)

    def post(self, url, user, data=None):
        self.client.force_login(user)
        with fixed_now(NOW):
            return self.client.post(url, data or {})


class HomeTests(PageTestCase):
    def test_home_has_one_button_per_sport(self):
        # The start page: four big buttons, each opening the calendar of its sport.
        for user in (self.mario, self.admin):
            with self.subTest(user=user.card_code):
                response = self.get(reverse("home"), user)
                self.assertEqual(response.status_code, 200)
                for sport in ("football", "tennis", "basketball", "bocce"):
                    self.assertContains(response, f'href="{sport_url(sport)}"', count=1)
                self.assertContains(response, "2 campi")

    def test_home_general_calendar_button_only_for_admin(self):
        self.assertContains(self.get(reverse("home"), self.admin), f'href="{reverse("calendar")}"')
        member_home = self.get(reverse("home"), self.mario)
        self.assertNotContains(member_home, f'href="{reverse("calendar")}"')
        self.assertNotContains(member_home, "Tutti i campi")

    def test_layout_home_keeps_the_date(self):
        # U10: /?date=... keeps that day in the links to the calendars.
        response = self.get(reverse("home") + "?date=2026-10-21", self.mario)
        self.assertContains(response, f'href="{sport_url("tennis", DAY)}"')
        self.assertNotContains(self.get(reverse("home") + "?date=nonsense", self.mario), "?date=")

    def test_calendar_requires_login(self):
        response = self.client.get(reverse("calendar"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('calendar')}")
        response = self.client.get(sport_url("tennis"))
        self.assertRedirects(response, f"{reverse('login')}?next={sport_url('tennis')}")


class GeneralCalendarAccessTests(PageTestCase):
    """The calendar of every court is the admin's: members are refused by the server, not only
    spared the button, whatever address or request they use."""

    def test_member_cannot_open_general_calendar(self):
        for url in (calendar_url(), calendar_url(DAY), reverse("calendar") + "?date=not-a-date"):
            with self.subTest(url=url):
                self.assertEqual(self.get(url, self.mario).status_code, 403)

    def test_member_cannot_load_general_grid_with_htmx(self):
        response = self.get(calendar_url(DAY), self.mario, HX_Request="true")
        self.assertEqual(response.status_code, 403)
        self.assertNotContains(response, 'id="calendar"', status_code=403)

    def test_member_sees_no_link_to_general_calendar(self):
        for url in (reverse("home"), sport_url("tennis", DAY), reverse("my_bookings")):
            with self.subTest(url=url):
                # The general address itself, with or without a day (the sport calendars start the same way).
                html = self.get(url, self.mario).content.decode()
                self.assertNotIn(f'href="{reverse("calendar")}"', html)
                self.assertNotIn(f'href="{reverse("calendar")}?', html)

    def test_admin_opens_general_calendar_with_every_court(self):
        response = self.get(calendar_url(DAY), self.admin)
        self.assertEqual(response.status_code, 200)
        for code in ("football", "tennis_1", "tennis_2", "basketball", "bocce"):
            self.assertContains(response, f'class="court-sign court-{code}"')

    def test_sport_calendar_shows_only_its_courts(self):
        tennis = self.get(sport_url("tennis", DAY), self.mario)
        self.assertContains(tennis, 'class="court-sign court-tennis_1"')
        self.assertContains(tennis, 'class="court-sign court-tennis_2"')
        for code in ("football", "basketball", "bocce"):
            self.assertNotContains(tennis, f'class="court-sign court-{code}"')
        football = self.get(sport_url("football", DAY), self.mario)
        self.assertContains(football, 'class="court-sign court-', count=1)

    def test_unknown_sport_is_not_found(self):
        self.assertEqual(self.get(sport_url("golf"), self.mario).status_code, 404)

    def test_admin_also_has_sport_calendars(self):
        booking = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(sport_url("tennis", DAY), self.admin)
        self.assertContains(response, f'href="{detail_url(booking)}"')


class CalendarTests(PageTestCase):
    def test_rf11_member_calendar_has_no_names(self):
        insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(sport_url("tennis", DAY), self.mario)
        self.assertContains(
            response,
            '<td class="cell-booked" rowspan="4"><span class="cell-label">Occupato</span>'
            ' <span class="cell-time">18:00–19:00</span></td>',
            html=True,
        )
        self.assertNotContains(response, "Bianchi")
        self.assertNotContains(response, "LUCIA")

    def test_rf11_member_sees_own_booking(self):
        insert_booking(self.mario, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(sport_url("tennis", DAY), self.mario)
        self.assertContains(
            response,
            '<td class="cell-booked cell-own" rowspan="4"><span class="cell-label">La tua prenotazione</span>'
            ' <span class="cell-time">18:00–19:00</span></td>',
            html=True,
        )

    def test_rf02_admin_calendar_shows_names_and_status(self):
        booking = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(calendar_url(DAY), self.admin)
        self.assertContains(
            response,
            f'<td class="cell-booked" rowspan="4"><a class="cell-label" href="{detail_url(booking)}">Bianchi Lucia</a>'
            ' <span class="cell-status">Prenotata</span> <span class="cell-time">18:00–19:00</span></td>',
            html=True,
        )

    def test_rf11_booking_is_one_block_with_its_times(self):
        # F12: a 90-minute booking is one cell six rows high, with its times.
        insert_booking(self.lucia, "football", rome(2026, 10, 21, 10, 0))
        response = self.get(sport_url("football", DAY), self.mario)
        self.assertContains(response, 'class="cell-booked"', count=1)
        self.assertContains(
            response,
            '<td class="cell-booked" rowspan="6"><span class="cell-label">Occupato</span>'
            ' <span class="cell-time">10:00–11:30</span></td>',
            html=True,
        )

    def test_rf11_cancelled_booking_shows_free(self):
        insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0), status=Booking.Status.CANCELLED)
        response = self.get(sport_url("tennis", DAY), self.mario)
        self.assertNotContains(response, 'class="cell-booked')
        self.assertContains(response, escaped(book_url("tennis_1", DAY, "18:00")))

    def test_rf11_bookable_links_only_where_a_slot_fits(self):
        insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(sport_url("tennis", DAY), self.mario)
        football = self.get(sport_url("football", DAY), self.mario)
        # Free and long enough.
        self.assertContains(response, escaped(book_url("tennis_2", DAY, "18:00")))
        self.assertContains(football, escaped(book_url("football", DAY, "21:30")))
        self.assertContains(response, escaped(book_url("tennis_1", DAY, "17:00")))
        # Occupied, or the slot would cross a booking or 23:00 (RF-04, RF-07).
        self.assertNotContains(response, escaped(book_url("tennis_1", DAY, "18:00")))
        self.assertNotContains(response, escaped(book_url("tennis_1", DAY, "17:15")))
        self.assertNotContains(football, escaped(book_url("football", DAY, "21:45")))
        self.assertNotContains(response, escaped(book_url("tennis_2", DAY, "22:15")))

    def test_rf04_cells_where_no_slot_can_start_are_marked(self):
        # F9: free cells where no slot fits are "Non prenotabile", one block per stretch.
        insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(sport_url("tennis", DAY), self.mario)
        football = self.get(sport_url("football", DAY), self.mario)
        # Football after 21:30 (five rows), the two tennis courts after 22:00 (three rows each),
        # and tennis 1 between 17:15 and 18:00, before the booking (three rows).
        cell = '<td class="cell-unavailable" rowspan="{}"><span class="cell-label">Non prenotabile</span></td>'
        self.assertContains(football, cell.format(5), count=1, html=True)
        self.assertContains(football, 'class="cell-unavailable"', count=1)
        self.assertContains(response, cell.format(3), count=3, html=True)
        self.assertContains(response, 'class="cell-unavailable"', count=3)

    def test_rf04_court_headers_show_duration_and_price(self):
        # F5: the sign of each court says how long a slot lasts and what it costs.
        for code, sport, name, terms in (
            ("football", "football", "Calcio", "1 h 30 · € 60,00"),
            ("tennis_1", "tennis", "Tennis 1", "1 h · € 18,00"),
            ("tennis_2", "tennis", "Tennis 2", "1 h · € 18,00"),
            ("basketball", "basketball", "Pallacanestro", "1 h · € 25,00"),
            ("bocce", "bocce", "Bocce", "1 h · € 10,00"),
        ):
            with self.subTest(court=code):
                response = self.get(sport_url(sport, DAY), self.mario)
                self.assertContains(
                    response,
                    f'<th scope="col" class="court-sign court-{code}"><span class="court-name">{name}</span>'
                    f' <span class="court-terms">{terms}</span></th>',
                    html=True,
                )

    def test_rf08_no_links_in_the_past(self):
        response = self.get(sport_url("tennis", NOW.date()), self.mario)
        self.assertNotContains(response, escaped(book_url("tennis_1", NOW.date(), "09:00")))
        self.assertNotContains(response, escaped(book_url("tennis_1", NOW.date(), "10:00")))
        self.assertContains(response, escaped(book_url("tennis_1", NOW.date(), "10:15")))

    def test_rf11_past_hours_of_today_in_one_row(self):
        # F1: at 10:00 the member sees the finished quarters, 08:00 to 10:00, as one line
        # (across both tennis courts).
        response = self.get(sport_url("tennis", NOW.date()), self.mario)
        self.assertContains(
            response,
            '<tr class="calendar-folded"><th scope="row" class="calendar-time">08:00</th>'
            '<td class="cell-past" colspan="2">08:00–10:00 · ore passate</td></tr>',
            html=True,
        )
        for time in ("08:15", "09:45"):
            with self.subTest(time=time):
                self.assertNotContains(response, f'<th scope="row" class="calendar-time">{time}</th>', html=True)
        # Final review D5: the quarter under way is not folded; its cells are "Passato" (it cannot be booked).
        self.assertContains(response, '<th scope="row" class="calendar-time">10:00</th>', html=True)
        self.assertContains(response, '<td class="cell-past"><span class="cell-label">Passato</span></td>', count=2, html=True)
        self.assertContains(response, '<th scope="row" class="calendar-time">10:15</th>', html=True)
        # Other days are shown whole.
        self.assertNotContains(self.get(sport_url("tennis", DAY), self.mario), "calendar-folded")

    def test_rf11_booking_ending_in_this_quarter_stays_visible(self):
        # Final review D5: at 10:05 a booking until 10:15 is still under way, also for its owner.
        insert_booking(self.mario, "tennis_1", rome(2026, 10, 20, 9, 15))
        self.client.force_login(self.mario)
        with fixed_now(rome(2026, 10, 20, 10, 5)):
            response = self.client.get(sport_url("tennis", NOW.date()))
        self.assertContains(
            response,
            '<td class="cell-booked cell-own"><span class="cell-label">La tua prenotazione</span>'
            ' <span class="cell-time">09:15–10:15</span></td>',
            html=True,
        )
        self.assertContains(response, '<td class="cell-past" colspan="2">08:00–10:00 · ore passate</td>', html=True)

    def test_rf11_booking_under_way_shows_after_the_folded_row(self):
        insert_booking(self.lucia, "tennis_1", rome(2026, 10, 20, 9, 30))
        response = self.get(sport_url("tennis", NOW.date()), self.mario)
        # From the 10:00 row, the quarter under way (final review D5): two rows.
        self.assertContains(
            response,
            '<td class="cell-booked" rowspan="2"><span class="cell-label">Occupato</span>'
            ' <span class="cell-time">09:30–10:30</span></td>',
            html=True,
        )

    def test_rf02_admin_sees_whole_day_with_past_hours(self):
        # The admin opens finished bookings from the calendar: nothing is folded.
        booking = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 20, 8, 0))
        response = self.get(calendar_url(NOW.date()), self.admin)
        self.assertNotContains(response, "calendar-folded")
        self.assertContains(response, '<th scope="row" class="calendar-time">08:00</th>', html=True)
        self.assertContains(response, f'href="{detail_url(booking)}"')
        # Past stretches are one block per court: 08:00–10:00 is nine rows, 09:00–10:00 under tennis 1.
        past = '<td class="cell-past" rowspan="{}"><span class="cell-label">Passato</span></td>'
        self.assertContains(response, past.format(9), count=4, html=True)
        self.assertContains(response, past.format(5), count=1, html=True)

    def test_rf14_calendar_shows_blocked(self):
        CourtBlock.objects.create(court=court("bocce"), start=rome(2026, 10, 21, 8, 0), end=rome(2026, 10, 21, 12, 0))
        response = self.get(sport_url("bocce", DAY), self.mario)
        self.assertContains(response, 'class="cell-blocked"', count=1)
        self.assertContains(
            response,
            '<td class="cell-blocked" rowspan="16"><span class="cell-label">Bloccato</span>'
            ' <span class="cell-time">08:00–12:00</span></td>',
            html=True,
        )
        self.assertNotContains(response, escaped(book_url("bocce", DAY, "11:30")))
        self.assertContains(response, escaped(book_url("bocce", DAY, "12:00")))

    def test_rf11_book_links_name_court_and_times(self):
        # F6: a screen reader hears which court and which hours each "Prenota" books.
        response = self.get(sport_url("football", DAY), self.mario)
        self.assertContains(
            response,
            f'<a href="{escaped(book_url("football", DAY, "10:00"))}">'
            'Prenota<span class="visually-hidden"> Calcio 10:00–11:30</span></a>',
            html=True,
        )
        self.assertContains(
            self.get(sport_url("bocce", DAY), self.mario),
            f'<a href="{escaped(book_url("bocce", DAY, "22:00"))}">'
            'Prenota<span class="visually-hidden"> Bocce 22:00–23:00</span></a>',
            html=True,
        )

    def test_rf11_table_has_caption_and_header_scopes(self):
        response = self.get(sport_url("tennis", DAY), self.mario)
        self.assertContains(
            response, '<caption class="visually-hidden">Campi e orari di mercoledì 21/10/2026</caption>', html=True
        )
        self.assertContains(response, '<th scope="col" class="calendar-corner">Ora</th>', html=True)
        self.assertContains(response, '<th scope="row" class="calendar-time">10:00</th>', html=True)

    def test_rf11_whole_hours_marked(self):
        # F40: 08:00 to 22:00 are 15 whole hours, each with a stronger line.
        response = self.get(sport_url("tennis", DAY), self.mario)
        self.assertContains(response, '<tr class="calendar-hour">', count=15)

    def test_rf11_htmx_request_returns_grid_only(self):
        response = self.get(sport_url("tennis", DAY), self.mario, HX_Request="true")
        self.assertContains(response, 'id="calendar"')
        self.assertNotContains(response, "<html")
        full = self.get(sport_url("tennis", DAY), self.mario)
        self.assertContains(full, "<html")
        self.assertContains(full, "htmx.min.js")
        self.assertContains(full, "js/calendar.js")

    def test_rf11_tab_title_names_the_day(self):
        # U3: the title follows the day, also after a change made with HTMX; it names the sport.
        title = "Mercoledì 21/10/2026 · Tennis · Palle Girate"
        full = self.get(sport_url("tennis", DAY), self.mario)
        self.assertContains(full, f"<title>{title}</title>")
        partial = self.get(sport_url("tennis", DAY), self.mario, HX_Request="true")
        self.assertContains(partial, f'<div id="calendar" data-title="{title}">')
        # The admin's grid of every court keeps the name "Calendario".
        general = "Mercoledì 21/10/2026 · Calendario · Palle Girate"
        self.assertContains(self.get(calendar_url(DAY), self.admin), f"<title>{general}</title>")

    def test_rf11_day_form_changes_day_only_on_submit(self):
        # F2: typing in the date field no longer reloads the calendar.
        response = self.get(sport_url("tennis", DAY), self.mario)
        self.assertNotContains(response, "hx-trigger")
        self.assertContains(response, f'hx-get="{sport_url("tennis")}"')

    def test_rf08_date_field_limited_to_window(self):
        # F3: the member's date field stops at today and at the last bookable day; the admin's does not.
        response = self.get(sport_url("tennis", DAY), self.mario)
        self.assertContains(
            response,
            '<input type="date" id="calendar-date" name="date" value="2026-10-21" min="2026-10-20" max="2026-11-03">',
            html=True,
        )
        response = self.get(calendar_url(DAY), self.admin)
        self.assertContains(response, '<input type="date" id="calendar-date" name="date" value="2026-10-21">', html=True)

    def test_rf08_member_calendar_limited_to_window(self):
        too_far = self.get(sport_url("tennis", datetime.date(2026, 11, 5)), self.mario)
        self.assertEqual(too_far.context["day"], datetime.date(2026, 11, 3))
        past = self.get(sport_url("tennis", datetime.date(2026, 10, 1)), self.mario)
        self.assertEqual(past.context["day"], datetime.date(2026, 10, 20))

    def test_rf08_corrected_date_is_announced(self):
        # F3: when the asked day cannot be shown, a notice says which day is shown and why.
        too_far = self.get(sport_url("tennis", datetime.date(2026, 11, 5)), self.mario)
        self.assertContains(
            too_far,
            '<p class="notice" role="status">Si può prenotare fino a martedì 03/11/2026: ti mostro quel giorno.</p>',
            html=True,
        )
        # Final review D11: with the notice, no line "Prenotabile fino a" saying the same.
        self.assertNotContains(too_far, 'class="calendar-window"')
        self.assertContains(self.get(sport_url("tennis", DAY), self.mario), 'class="calendar-window"')
        past = self.get(sport_url("tennis", datetime.date(2026, 10, 1)), self.mario)
        self.assertContains(
            past, '<p class="notice" role="status">Il giorno scelto è già passato: ti mostro oggi.</p>', html=True
        )
        for url, user in (
            (sport_url("tennis", DAY), self.mario),
            (sport_url("tennis") + "?date=not-a-date", self.mario),
            (calendar_url(datetime.date(2026, 12, 1)), self.admin),
        ):
            with self.subTest(url=url, user=user.card_code):
                self.assertNotContains(self.get(url, user), 'class="notice"')

    def test_rf08_day_links_keep_their_place(self):
        # F13: on the first and last day the links stay, disabled; F14: "Oggi" leads back to today.
        # Final review D6: screen readers read them as disabled links (role="link").
        today = self.get(sport_url("tennis", NOW.date()), self.mario)
        self.assertContains(today, '<span class="day-link" role="link" aria-disabled="true">Giorno prima</span>', html=True)
        self.assertContains(today, '<span class="day-link" role="link" aria-disabled="true">Oggi</span>', html=True)
        self.assertContains(today, f'href="{sport_url("tennis", DAY)}"')
        last = self.get(sport_url("tennis", datetime.date(2026, 11, 3)), self.mario)
        self.assertContains(last, '<span class="day-link" role="link" aria-disabled="true">Giorno dopo</span>', html=True)
        self.assertContains(last, f'href="{sport_url("tennis", datetime.date(2026, 11, 2))}"')
        self.assertContains(last, f'href="{sport_url("tennis", NOW.date())}"')
        self.assertNotContains(self.get(sport_url("tennis", DAY), self.mario), 'aria-disabled="true"')

    def test_rf08_heading_says_today_tomorrow_and_last_day(self):
        # F14, F38: "oggi" and "domani" next to the date; the member sees until when one can book.
        today = self.get(sport_url("tennis", NOW.date()), self.mario)
        self.assertContains(
            today, '<h1 id="calendar-day" tabindex="-1">Martedì 20/10/2026 <span class="day-when">oggi</span></h1>', html=True
        )
        self.assertContains(today, "Prenotabile fino a martedì 03/11/2026")
        tomorrow = self.get(sport_url("tennis", DAY), self.mario)
        self.assertContains(
            tomorrow,
            '<h1 id="calendar-day" tabindex="-1">Mercoledì 21/10/2026 <span class="day-when">domani</span></h1>',
            html=True,
        )
        later = self.get(sport_url("tennis", datetime.date(2026, 10, 23)), self.mario)
        self.assertContains(later, '<h1 id="calendar-day" tabindex="-1">Venerdì 23/10/2026</h1>', html=True)
        self.assertNotContains(self.get(calendar_url(DAY), self.admin), "Prenotabile fino a")

    def test_admin_calendar_any_day(self):
        for day in (datetime.date(2026, 10, 1), datetime.date(2026, 12, 1)):
            with self.subTest(day=day):
                self.assertEqual(self.get(calendar_url(day), self.admin).context["day"], day)

    def test_rf11_admin_calendar_first_and_last_date_fall_back_to_today(self):
        """Without a day before or after them, these dates are treated as invalid, not as a server error."""
        for query in ("?date=0001-01-01", "?date=9999-12-31"):
            with self.subTest(query=query):
                response = self.get(reverse("calendar") + query, self.admin)
                self.assertEqual(response.context["day"], datetime.date(2026, 10, 20))
        # The days next to them still work.
        for day in (datetime.date(1, 1, 2), datetime.date(9999, 12, 30)):
            with self.subTest(day=day):
                self.assertEqual(self.get(calendar_url(day), self.admin).context["day"], day)

    def test_rf11_member_calendar_legend(self):
        response = self.get(sport_url("tennis", DAY), self.mario)
        self.assertContains(response, 'class="calendar-legend"')
        # Final review D5: "Passato" is back, for the cells of the quarter under way.
        for label in ("Libero", "Occupato", "La tua prenotazione", "Bloccato", "Non prenotabile", "Passato"):
            with self.subTest(label=label):
                self.assertContains(response, f"</span>{label}</li>")

    def test_rf11_admin_calendar_legend_without_own_bookings(self):
        response = self.get(calendar_url(DAY), self.admin)
        self.assertContains(response, 'class="calendar-legend"')
        for label in ("Libero", "Occupato", "Bloccato", "Non prenotabile", "Passato"):
            with self.subTest(label=label):
                self.assertContains(response, f"</span>{label}</li>")
        self.assertNotContains(response, "La tua prenotazione")

    def test_rf11_legend_swatches_are_cells(self):
        # F8: each sample is drawn with the same class as the cells it explains.
        response = self.get(sport_url("tennis", DAY), self.mario)
        for state in ("free", "booked", "booked cell-own", "blocked", "unavailable"):
            with self.subTest(state=state):
                self.assertContains(response, f'<span class="legend-swatch cell-{state}"></span>')

    def test_rnf02_calendar_in_english(self):
        self.mario.language = "en"
        self.mario.save()
        response = self.get(sport_url("football", DAY), self.mario)
        for label in ("Free", "Taken", "Your booking", "Blocked", "Not bookable"):
            with self.subTest(label=label):
                self.assertContains(response, f"</span>{label}</li>")
        self.assertContains(response, "<title>Wednesday 21/10/2026 · Football · Palle Girate</title>")
        self.assertContains(
            response, '<h1 id="calendar-day" tabindex="-1">Wednesday 21/10/2026 <span class="day-when">tomorrow</span></h1>', html=True
        )
        self.assertContains(response, "Bookable until Tuesday 03/11/2026")
        self.assertContains(response, '<span class="court-terms">1 h 30 · € 60.00</span>', html=True)
        self.assertContains(response, '<span class="visually-hidden"> Football 10:00–11:30</span>', html=True)
        self.assertContains(response, '<caption class="visually-hidden">Courts and times of Wednesday 21/10/2026</caption>', html=True)
        for text in ("Previous day", "Today", "Next day", "Go to day"):
            with self.subTest(text=text):
                self.assertContains(response, text)
        today = self.get(sport_url("football", NOW.date()), self.mario)
        self.assertContains(today, '<td class="cell-past" colspan="1">08:00–10:00 · past hours</td>', html=True)
        self.assertContains(today, '<span class="day-when">today</span>')
        too_far = self.get(sport_url("football", datetime.date(2026, 11, 5)), self.mario)
        self.assertContains(too_far, "You can book until Tuesday 03/11/2026: showing that day.")
        past = self.get(sport_url("football", datetime.date(2026, 10, 1)), self.mario)
        self.assertContains(past, "The chosen day has already passed: showing today.")

    def test_rf11_legend_also_in_htmx_grid(self):
        response = self.get(sport_url("tennis", DAY), self.mario, HX_Request="true")
        self.assertContains(response, 'class="calendar-legend"')

    def test_calendar_defaults_to_today(self):
        for query in ("", "?date=not-a-date"):
            with self.subTest(query=query):
                response = self.get(sport_url("tennis") + query, self.mario)
                self.assertEqual(response.context["day"], datetime.date(2026, 10, 20))


class ConfirmationTests(PageTestCase):
    def test_rf42_confirmation_shows_summary(self):
        response = self.get(book_url("tennis_1", DAY, "18:00"), self.mario)
        for text in ("Tennis 1", "21/10/2026", "18:00", "19:00", "18,00", "Conferma"):
            self.assertContains(response, text)
        self.assertFalse(Booking.objects.exists())

    def test_rf42_member_confirms_booking(self):
        response = self.post(book_url("tennis_1", DAY, "18:00"), self.mario)
        self.assertRedirects(response, reverse("my_bookings"), fetch_redirect_response=False)
        booking = Booking.objects.get()
        self.assertEqual((booking.member, booking.court.code), (self.mario, "tennis_1"))
        self.assertEqual(booking.start, rome(2026, 10, 21, 18, 0))

    def test_rf43_error_message_shown_it_and_en(self):
        for day in (22, 23, 24):
            insert_booking(self.mario, "bocce", rome(2026, 10, day, 18, 0))
        response = self.post(book_url("tennis_1", DAY, "18:00"), self.mario)
        self.assertContains(response, "Hai già 3 prenotazioni attive: è il massimo consentito.")
        self.mario.language = "en"
        self.mario.save()
        response = self.post(book_url("tennis_1", DAY, "18:00"), self.mario)
        self.assertContains(response, "You already have 3 active bookings: that is the maximum allowed.")
        self.assertEqual(Booking.objects.filter(court__code="tennis_1").count(), 0)

    def test_rf43_slot_taken_message(self):
        insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.post(book_url("tennis_1", DAY, "18:30"), self.mario)
        self.assertContains(response, "Il campo è già occupato in questo orario.")

    def test_invalid_slot_parameters_give_404(self):
        for url in (
            book_url("tennis_9", DAY, "18:00"),
            book_url("tennis_1", DAY, "25:00"),
            f"{reverse('book')}?court=tennis_1",
        ):
            with self.subTest(url=url):
                self.assertEqual(self.get(url, self.mario).status_code, 404)

    def test_admin_books_for_member_offered(self):
        response = self.post(
            book_url("tennis_1", DAY, "18:00"), self.admin, {"member": self.lucia.pk, "offered": "on"}
        )
        self.assertRedirects(response, calendar_url(DAY), fetch_redirect_response=False)
        booking = Booking.objects.get()
        self.assertEqual((booking.member, booking.created_by), (self.lucia, self.admin))
        self.assertEqual(booking.status, Booking.Status.OFFERED)

    def test_rf40_admin_member_list_only_active_members(self):
        self.lucia.is_active = False
        self.lucia.save()
        response = self.get(book_url("tennis_1", DAY, "18:00"), self.admin)
        self.assertContains(response, "Rossi Mario (MARIO)")
        self.assertNotContains(response, "LUCIA")
        response = self.post(book_url("tennis_1", DAY, "18:00"), self.admin, {"member": self.lucia.pk})
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Booking.objects.exists())


class MyBookingsTests(PageTestCase):
    def test_rf12_my_bookings_shows_only_own(self):
        insert_booking(self.mario, "tennis_1", rome(2026, 10, 21, 18, 0))
        insert_booking(
            self.mario,
            "bocce",
            rome(2026, 10, 22, 18, 0),
            status=Booking.Status.SYSTEM_CANCELLED,
            system_reason="court_blocked",
        )
        insert_booking(self.mario, "football", rome(2026, 10, 10, 18, 0), status=Booking.Status.NO_SHOW)
        insert_booking(self.lucia, "basketball", rome(2026, 10, 21, 18, 0))
        response = self.get(reverse("my_bookings"), self.mario)
        for text in ("Tennis 1", "Prenotata", "18,00", "Annullata dal sistema", "campo bloccato", "Calcio", "No-show"):
            self.assertContains(response, text)
        self.assertNotContains(response, "Pallacanestro")

    def test_rf31_admin_has_no_bookings_page(self):
        self.assertEqual(self.get(reverse("my_bookings"), self.admin).status_code, 403)

    def test_rf12_status_written_once(self):
        # F23: the status says it once; the line below adds when, and who only if the status does not say it.
        insert_booking(
            self.mario,
            "tennis_1",
            rome(2026, 10, 21, 18, 0),
            status=Booking.Status.CANCELLED,
            cancelled_by=self.mario,
            cancelled_at=rome(2026, 10, 19, 9, 0),
        )
        insert_booking(
            self.mario,
            "tennis_2",
            rome(2026, 10, 22, 18, 0),
            status=Booking.Status.CANCELLED,
            cancelled_by=self.admin,
            cancelled_at=rome(2026, 10, 19, 9, 30),
            admin_reason="Pioggia",
        )
        insert_booking(
            self.mario,
            "basketball",
            rome(2026, 10, 23, 18, 0),
            status=Booking.Status.ADMIN_CANCELLED,
            cancelled_by=self.admin,
            cancelled_at=rome(2026, 10, 20, 9, 15),
            admin_reason="Rete da riparare",
        )
        insert_booking(
            self.mario,
            "bocce",
            rome(2026, 10, 24, 18, 0),
            status=Booking.Status.SYSTEM_CANCELLED,
            cancelled_at=rome(2026, 10, 20, 9, 45),
        )
        response = self.get(reverse("my_bookings"), self.mario)
        for status, detail in (
            ("Cancellata", "19/10/2026 09:00 · da te"),
            ("Cancellata", "19/10/2026 09:30 · dall'admin · «Pioggia»"),
            ("Cancellata dall'admin", "20/10/2026 09:15 · «Rete da riparare»"),
            ("Annullata dal sistema", "20/10/2026 09:45 · campo bloccato"),
        ):
            with self.subTest(status=status, detail=detail):
                self.assertContains(
                    response,
                    f'<td><span class="booking-status">{status}</span> <span class="muted">{detail}</span></td>',
                    html=True,
                )

    def test_rf12_cancelled_price_is_muted(self):
        # F24: a cancelled or system-cancelled booking costs nothing: its price stays, faded.
        # A late cancellation by the admin may carry a charge (RF-17): its price stays normal.
        insert_booking(self.mario, "tennis_1", rome(2026, 10, 21, 18, 0), status=Booking.Status.CANCELLED)
        insert_booking(self.mario, "bocce", rome(2026, 10, 22, 18, 0), status=Booking.Status.SYSTEM_CANCELLED)
        insert_booking(
            self.mario, "basketball", rome(2026, 10, 23, 18, 0), status=Booking.Status.ADMIN_CANCELLED, cancelled_by=self.admin
        )
        insert_booking(self.mario, "tennis_2", rome(2026, 10, 24, 18, 0))
        response = self.get(reverse("my_bookings"), self.mario)
        self.assertContains(response, '<td class="price-void">€ 18,00</td>', count=1, html=True)
        self.assertContains(response, '<td class="price-void">€ 10,00</td>', count=1, html=True)
        self.assertContains(response, "<td>€ 25,00</td>", count=1, html=True)
        self.assertContains(response, "<td>€ 18,00</td>", count=1, html=True)

    def test_rf12_tables_named_by_their_headings(self):
        # Final review D7: screen readers name each table from the heading above it.
        response = self.get(reverse("my_bookings"), self.mario)
        self.assertContains(response, '<h2 id="upcoming-title">Prossime</h2>', html=True)
        self.assertContains(response, '<h2 id="past-title">Passate</h2>', html=True)
        self.assertContains(response, '<table class="booking-table" aria-labelledby="upcoming-title">')
        self.assertContains(response, '<table class="booking-table" aria-labelledby="past-title">')

    def test_rf12_actions_column_has_a_header(self):
        # U8: the column of the buttons has a name for screen readers; both tables share column widths (F26).
        insert_booking(self.mario, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(reverse("my_bookings"), self.mario)
        self.assertContains(response, '<th><span class="visually-hidden">Azioni</span></th>', count=1, html=True)
        self.assertContains(response, '<table class="booking-table" aria-labelledby=', count=2)
        # The admin's list in the member's page has the same header for its "Dettaglio" links.
        # (Since piano 10, passo 5, the strikes table above it has one too: only the list is counted.)
        html = self.get(reverse("staff_user_detail", args=[self.mario.pk]), self.admin).content.decode()
        listing = html[html.index('<table class="booking-table'):]
        listing = listing[: listing.index("</table>")]
        self.assertEqual(listing.count('<th><span class="visually-hidden">Azioni</span></th>'), 1)

    def test_rf15_cancel_link_looks_like_a_button(self):
        # F25: "Cancella" has the look of the button it becomes in the last 2 hours, and says which booking.
        booking = insert_booking(self.mario, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(reverse("my_bookings"), self.mario)
        self.assertContains(
            response,
            f'<a class="btn-secondary" href="{cancel_url(booking)}">'
            'Cancella<span class="visually-hidden"> Tennis 1 21/10/2026 18:00</span></a>',
            html=True,
        )


def cancel_url(booking):
    return reverse("cancel_booking", args=[booking.pk])


def detail_url(booking):
    return reverse("staff_booking_detail", args=[booking.pk])


class MemberCancellationPageTests(PageTestCase):
    def test_rf15_member_cancels_from_my_bookings(self):
        booking = insert_booking(self.mario, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(reverse("my_bookings"), self.mario)
        self.assertContains(response, f'href="{cancel_url(booking)}"')
        response = self.get(cancel_url(booking), self.mario)
        for text in ("Tennis 1", "21/10/2026", "18:00", "19:00", "Conferma cancellazione"):
            self.assertContains(response, text)
        response = self.post(cancel_url(booking), self.mario)
        self.assertRedirects(response, reverse("my_bookings"), fetch_redirect_response=False)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.CANCELLED)
        response = self.get(reverse("my_bookings"), self.mario)
        self.assertContains(response, "Prenotazione cancellata.")
        self.assertNotContains(response, f'href="{cancel_url(booking)}"')

    def test_rf16_cancel_button_disabled_with_explanation(self):
        # 11:30 is less than 2 hours after NOW (10:00).
        booking = insert_booking(self.mario, "tennis_1", rome(2026, 10, 20, 11, 30))
        explanation = "Mancano meno di 2 ore all'inizio: per cancellare contatta l'admin."
        response = self.get(reverse("my_bookings"), self.mario)
        self.assertContains(response, explanation)
        # F25: the same class as the active "Cancella", disabled.
        self.assertContains(
            response,
            f'<button type="button" class="btn-secondary" disabled aria-describedby="cancel-help-{booking.pk}">'
            'Cancella<span class="visually-hidden"> Tennis 1 20/10/2026 11:30</span></button>',
            html=True,
        )
        # Final review D8: the reason is tied to the button for screen readers.
        self.assertContains(response, f'<span class="helptext" id="cancel-help-{booking.pk}">{explanation}</span>', html=True)
        self.assertNotContains(response, f'href="{cancel_url(booking)}"')
        # Opening the address anyway shows the rule and cancels nothing.
        response = self.post(cancel_url(booking), self.mario)
        self.assertContains(response, "non puoi più cancellare dal sito")
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.BOOKED)
        self.mario.language = "en"
        self.mario.save()
        response = self.get(reverse("my_bookings"), self.mario)
        self.assertContains(response, "Less than 2 hours to the start: to cancel, contact the admin.")
        response = self.post(cancel_url(booking), self.mario)
        self.assertContains(response, "you can no longer cancel on the website")

    def test_rf15_member_cannot_open_others_cancel_page(self):
        booking = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        self.assertEqual(self.get(cancel_url(booking), self.mario).status_code, 404)
        self.assertEqual(self.post(cancel_url(booking), self.mario).status_code, 404)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.BOOKED)

    def test_rf20_member_history_shows_author_and_reason(self):
        own = insert_booking(self.mario, "tennis_1", rome(2026, 10, 21, 18, 0), status=Booking.Status.CANCELLED)
        own.cancelled_by = self.mario
        own.save()
        insert_booking(
            self.mario,
            "tennis_2",
            rome(2026, 10, 22, 18, 0),
            status=Booking.Status.ADMIN_CANCELLED,
            cancelled_by=self.admin,
            cancelled_at=rome(2026, 10, 20, 9, 15),
            admin_reason="Rete da riparare",
        )
        insert_booking(self.mario, "bocce", rome(2026, 10, 23, 18, 0), status=Booking.Status.SYSTEM_CANCELLED)
        response = self.get(reverse("my_bookings"), self.mario)
        # The author of an admin or system cancellation is in the status itself (F23).
        for text in ("da te", "Cancellata dall&#x27;admin", "20/10/2026 09:15", "Rete da riparare", "dal sistema", "campo bloccato"):
            self.assertContains(response, text)
        self.mario.language = "en"
        self.mario.save()
        response = self.get(reverse("my_bookings"), self.mario)
        # The admin's reason is never translated; the system reason is (RF-18).
        for text in ("by you", "by the admin", "Rete da riparare", "by the system", "court blocked"):
            self.assertContains(response, text)


class AdminBookingDetailTests(PageTestCase):
    def test_rf19_admin_cancels_from_detail_page(self):
        booking = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(detail_url(booking), self.admin)
        for text in ("Bianchi Lucia", "Tennis 1", "21/10/2026", "18:00", "Prenotata", "Cancella prenotazione"):
            self.assertContains(response, text)
        response = self.post(detail_url(booking), self.admin, {"action": "cancel", "reason": "Torneo sociale"})
        self.assertRedirects(response, detail_url(booking), fetch_redirect_response=False)
        booking.refresh_from_db()
        self.assertEqual((booking.status, booking.admin_reason), (Booking.Status.CANCELLED, "Torneo sociale"))
        response = self.get(detail_url(booking), self.admin)
        for text in ("Prenotazione cancellata.", "Cancellata", "Torneo sociale", "20/10/2026 10:00"):
            self.assertContains(response, text)
        self.assertNotContains(response, "Cancella prenotazione")

    def test_rf17_detail_page_announces_admin_cancelled(self):
        booking = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 20, 11, 0))
        response = self.get(detail_url(booking), self.admin)
        self.assertContains(response, "Cancellata dall&#x27;admin")
        self.post(detail_url(booking), self.admin, {"action": "cancel"})
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.ADMIN_CANCELLED)

    def test_rf18_reason_longer_than_200_refused(self):
        booking = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.post(detail_url(booking), self.admin, {"action": "cancel", "reason": "x" * 201})
        self.assertEqual(response.status_code, 200)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.BOOKED)

    def test_rf19_detail_page_without_form_when_not_cancellable(self):
        ended = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 20, 8, 0))
        no_show = insert_booking(self.lucia, "tennis_2", rome(2026, 10, 19, 18, 0), status=Booking.Status.NO_SHOW)
        for booking in (ended, no_show):
            with self.subTest(status=booking.status):
                response = self.get(detail_url(booking), self.admin)
                self.assertNotContains(response, "Cancella prenotazione")
        response = self.post(detail_url(ended), self.admin, {"action": "cancel"})
        self.assertContains(response, "Questa operazione non è possibile nello stato attuale della prenotazione.")

    def test_rf01_member_gets_403_on_booking_detail(self):
        booking = insert_booking(self.mario, "tennis_1", rome(2026, 10, 21, 18, 0))
        self.assertEqual(self.get(detail_url(booking), self.mario).status_code, 403)
        self.assertEqual(self.post(detail_url(booking), self.mario).status_code, 403)

    def test_rf02_admin_calendar_links_to_detail(self):
        booking = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(calendar_url(DAY), self.admin)
        self.assertContains(response, f'href="{detail_url(booking)}"')
        response = self.get(sport_url("tennis", DAY), self.mario)
        self.assertNotContains(response, detail_url(booking))


class OutcomePageTests(PageTestCase):
    """Outcomes, money and strikes on the admin's booking page (piece 5)."""

    def past(self, member=None, day=19):
        return insert_booking(member or self.lucia, "tennis_1", rome(2026, 10, day, 18, 0))

    def outcome(self, booking, status):
        with fixed_now(NOW):
            set_outcome(self.admin, booking, status)
        booking.refresh_from_db()
        return booking

    def test_rf53_detail_shows_member_debt(self):
        self.outcome(self.past(), Booking.Status.NO_SHOW)
        upcoming = insert_booking(self.lucia, "tennis_2", rome(2026, 10, 21, 18, 0))
        response = self.get(detail_url(upcoming), self.admin)
        self.assertContains(response, "Debito aperto del tesserato")
        self.assertContains(response, "€ 18,00")
        other = insert_booking(self.mario, "tennis_1", rome(2026, 10, 21, 18, 0))
        self.assertNotContains(self.get(detail_url(other), self.admin), "Debito aperto del tesserato")

    def test_rf49_outcome_buttons_on_detail(self):
        booking = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(detail_url(booking), self.admin)
        self.assertContains(response, 'name="status" value="paid"')
        self.assertContains(response, 'name="status" value="no_show" disabled')
        self.assertContains(response, "No-show e Non pagata si possono segnare dopo l'inizio dello slot.")
        self.admin.language = "en"
        self.admin.save()
        response = self.get(detail_url(booking), self.admin)
        self.assertContains(response, "No-show and Unpaid can be set after the slot has started.")
        response = self.post(detail_url(booking), self.admin, {"action": "outcome", "status": "paid"})
        self.assertRedirects(response, detail_url(booking), fetch_redirect_response=False)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.PAID)

    def test_rf49_outcome_too_early_message(self):
        booking = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.post(detail_url(booking), self.admin, {"action": "outcome", "status": "no_show"})
        self.assertContains(response, "solo dopo l&#x27;inizio dello slot")
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.BOOKED)

    def test_rf50_correct_outcome_from_detail(self):
        booking = self.outcome(self.past(), Booking.Status.NO_SHOW)
        response = self.get(detail_url(booking), self.admin)
        self.assertContains(response, "Correggi esito")
        self.assertContains(response, "Strike")
        response = self.post(detail_url(booking), self.admin, {"action": "correct", "status": "paid"})
        self.assertRedirects(response, detail_url(booking), fetch_redirect_response=False)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.PAID)
        response = self.get(detail_url(booking), self.admin)
        for text in ("Esito corretto.", "annullato", "correzione dell&#x27;esito"):
            self.assertContains(response, text)

    def test_rf54_settlement_from_detail(self):
        booking = self.outcome(self.past(), Booking.Status.NO_SHOW)
        self.assertContains(self.get(detail_url(booking), self.admin), "Registra saldo")
        response = self.post(detail_url(booking), self.admin, {"action": "settle"})
        self.assertRedirects(response, detail_url(booking), fetch_redirect_response=False)
        response = self.get(detail_url(booking), self.admin)
        self.assertContains(response, "Saldo registrato.")
        self.assertNotContains(response, "Registra saldo")
        # A second submission, from an old page, shows the rule and records nothing.
        response = self.post(detail_url(booking), self.admin, {"action": "settle"})
        self.assertContains(response, "Questa prenotazione non ha un debito da saldare.")
        self.assertEqual(Movement.objects.filter(kind=Movement.Kind.SETTLEMENT).count(), 1)

    def test_rf48_refund_from_detail(self):
        booking = self.outcome(insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0)), Booking.Status.PAID)
        with fixed_now(NOW):
            cancel_booking(self.lucia, booking)
        response = self.get(detail_url(booking), self.admin)
        self.assertContains(response, "Rimborso da restituire")
        self.assertContains(response, "Registra rimborso")
        self.post(detail_url(booking), self.admin, {"action": "refund"})
        response = self.get(detail_url(booking), self.admin)
        self.assertContains(response, "Rimborso registrato.")
        self.assertNotContains(response, "Registra rimborso")

    def test_rf17_cancel_with_choices_from_detail(self):
        late = insert_booking(self.lucia, "tennis_1", rome(2026, 10, 20, 11, 0))
        response = self.get(detail_url(late), self.admin)
        self.assertContains(response, "Addebita l&#x27;importo")
        self.assertContains(response, "Assegna uno strike")
        self.post(detail_url(late), self.admin, {"action": "cancel", "charge": "on", "strike": "on"})
        late.refresh_from_db()
        self.assertEqual(late.status, Booking.Status.ADMIN_CANCELLED)
        self.assertEqual(booking_debt(late), late.price)
        self.assertTrue(Strike.objects.filter(booking=late, kind=Strike.Kind.LATE_CANCELLATION).exists())

        offered = insert_booking(self.lucia, "tennis_2", rome(2026, 10, 20, 11, 0), status=Booking.Status.OFFERED)
        response = self.get(detail_url(offered), self.admin)
        self.assertNotContains(response, "Addebita l&#x27;importo")
        self.assertContains(response, "Assegna uno strike")
        # Choices sent anyway where they do not apply are ignored.
        self.post(detail_url(offered), self.admin, {"action": "cancel", "charge": "on"})
        self.assertFalse(Movement.objects.filter(booking=offered).exists())

        early = insert_booking(self.lucia, "bocce", rome(2026, 10, 21, 18, 0))
        response = self.get(detail_url(early), self.admin)
        self.assertNotContains(response, "Assegna uno strike")
        self.post(detail_url(early), self.admin, {"action": "cancel", "charge": "on", "strike": "on"})
        early.refresh_from_db()
        self.assertEqual(early.status, Booking.Status.CANCELLED)
        self.assertFalse(Strike.objects.filter(booking=early).exists())

    def test_rf01_member_cannot_post_outcomes(self):
        booking = self.past(self.mario)
        response = self.post(detail_url(booking), self.mario, {"action": "outcome", "status": "paid"})
        self.assertEqual(response.status_code, 403)
        booking.refresh_from_db()
        self.assertEqual(booking.status, Booking.Status.BOOKED)

    def test_unknown_action_or_status_is_a_bad_request(self):
        booking = self.past()
        for data in ({"action": "nothing"}, {}, {"action": "outcome", "status": "cancelled"}):
            with self.subTest(data=data):
                self.assertEqual(self.post(detail_url(booking), self.admin, data).status_code, 400)
