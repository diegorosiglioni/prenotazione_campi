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
    url = reverse("calendar")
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
    def test_home_redirects_to_calendar(self):
        for user in (self.mario, self.admin):
            with self.subTest(user=user.card_code):
                response = self.get(reverse("home"), user)
                self.assertRedirects(response, reverse("calendar"), fetch_redirect_response=False)

    def test_calendar_requires_login(self):
        response = self.client.get(reverse("calendar"))
        self.assertRedirects(response, f"{reverse('login')}?next={reverse('calendar')}")


class CalendarTests(PageTestCase):
    def test_rf11_member_calendar_has_no_names(self):
        insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(calendar_url(DAY), self.mario)
        self.assertContains(response, '<td class="cell-booked">\n          \n            Occupato')
        self.assertNotContains(response, "Bianchi")
        self.assertNotContains(response, "LUCIA")

    def test_rf11_member_sees_own_booking(self):
        insert_booking(self.mario, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(calendar_url(DAY), self.mario)
        self.assertContains(response, '<td class="cell-booked cell-own">\n          \n            La tua prenotazione')

    def test_rf02_admin_calendar_shows_names_and_status(self):
        insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(calendar_url(DAY), self.admin)
        self.assertContains(response, "Bianchi Lucia")
        self.assertContains(response, "Prenotata")

    def test_rf11_cancelled_booking_shows_free(self):
        insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0), status=Booking.Status.CANCELLED)
        response = self.get(calendar_url(DAY), self.mario)
        self.assertNotContains(response, 'class="cell-booked')
        self.assertContains(response, escaped(book_url("tennis_1", DAY, "18:00")))

    def test_rf11_bookable_links_only_where_a_slot_fits(self):
        insert_booking(self.lucia, "tennis_1", rome(2026, 10, 21, 18, 0))
        response = self.get(calendar_url(DAY), self.mario)
        # Free and long enough.
        self.assertContains(response, escaped(book_url("tennis_2", DAY, "18:00")))
        self.assertContains(response, escaped(book_url("football", DAY, "21:30")))
        self.assertContains(response, escaped(book_url("tennis_1", DAY, "17:00")))
        # Occupied, or the slot would cross a booking or 23:00 (RF-04, RF-07).
        self.assertNotContains(response, escaped(book_url("tennis_1", DAY, "18:00")))
        self.assertNotContains(response, escaped(book_url("tennis_1", DAY, "17:15")))
        self.assertNotContains(response, escaped(book_url("football", DAY, "21:45")))
        self.assertNotContains(response, escaped(book_url("tennis_2", DAY, "22:15")))

    def test_rf08_no_links_in_the_past(self):
        response = self.get(calendar_url(NOW.date()), self.mario)
        self.assertNotContains(response, escaped(book_url("tennis_1", NOW.date(), "09:00")))
        self.assertNotContains(response, escaped(book_url("tennis_1", NOW.date(), "10:00")))
        self.assertContains(response, escaped(book_url("tennis_1", NOW.date(), "10:15")))

    def test_rf14_calendar_shows_blocked(self):
        CourtBlock.objects.create(court=court("bocce"), start=rome(2026, 10, 21, 8, 0), end=rome(2026, 10, 21, 12, 0))
        response = self.get(calendar_url(DAY), self.mario)
        self.assertContains(response, '<td class="cell-blocked">Bloccato</td>', count=16)
        self.assertNotContains(response, escaped(book_url("bocce", DAY, "11:30")))
        self.assertContains(response, escaped(book_url("bocce", DAY, "12:00")))

    def test_rf11_htmx_request_returns_grid_only(self):
        response = self.get(calendar_url(DAY), self.mario, HX_Request="true")
        self.assertContains(response, 'id="calendar"')
        self.assertNotContains(response, "<html")
        full = self.get(calendar_url(DAY), self.mario)
        self.assertContains(full, "<html")
        self.assertContains(full, "htmx.min.js")

    def test_rf08_member_calendar_limited_to_window(self):
        too_far = self.get(calendar_url(datetime.date(2026, 11, 5)), self.mario)
        self.assertEqual(too_far.context["day"], datetime.date(2026, 11, 3))
        past = self.get(calendar_url(datetime.date(2026, 10, 1)), self.mario)
        self.assertEqual(past.context["day"], datetime.date(2026, 10, 20))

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
        response = self.get(calendar_url(DAY), self.mario)
        self.assertContains(response, 'class="calendar-legend"')
        for label in ("Libero", "Occupato", "La tua prenotazione", "Bloccato", "Passato"):
            with self.subTest(label=label):
                self.assertContains(response, f"</span>{label}</li>")

    def test_rf11_admin_calendar_legend_without_own_bookings(self):
        response = self.get(calendar_url(DAY), self.admin)
        self.assertContains(response, 'class="calendar-legend"')
        self.assertContains(response, "</span>Occupato</li>")
        self.assertNotContains(response, "La tua prenotazione")

    def test_rnf02_calendar_legend_in_english(self):
        self.mario.language = "en"
        self.mario.save()
        response = self.get(calendar_url(DAY), self.mario)
        for label in ("Free", "Taken", "Your booking", "Blocked", "Past"):
            with self.subTest(label=label):
                self.assertContains(response, f"</span>{label}</li>")

    def test_rf11_legend_also_in_htmx_grid(self):
        response = self.get(calendar_url(DAY), self.mario, HX_Request="true")
        self.assertContains(response, 'class="calendar-legend"')

    def test_calendar_defaults_to_today(self):
        for query in ("", "?date=not-a-date"):
            with self.subTest(query=query):
                response = self.get(reverse("calendar") + query, self.mario)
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
        self.assertContains(response, "disabled")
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
        for text in ("da te", "dall'admin", "20/10/2026 09:15", "Rete da riparare", "dal sistema", "campo bloccato"):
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
        response = self.get(calendar_url(DAY), self.mario)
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
