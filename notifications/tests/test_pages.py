import datetime

from django.test import TestCase
from django.urls import reverse

from accounts.tests.helpers import make_admin, make_member
from bookings.tests.helpers import rome
from common.clock import fixed_now
from notifications.models import Notification
from notifications.services import notify

K = Notification.Kind
NOW = rome(2026, 10, 20, 10, 0)
START = rome(2026, 10, 22, 18, 0)

BOOKED_TEXT = "L&#x27;admin ha prenotato per te Tennis 1 il 22/10/2026 alle 18:00."
UNBLOCKED_TEXT = "Il tuo account è stato sbloccato"


def read_url(notification):
    return reverse("notification_read", args=[notification.pk])


class NotificationPageTestCase(TestCase):
    def setUp(self):
        self.admin = make_admin()
        self.mario = make_member(card_code="MARIO", must_change_password=False)
        self.lucia = make_member(card_code="LUCIA", must_change_password=False)
        with fixed_now(rome(2026, 10, 18, 9, 0)):
            self.older = notify(self.mario, K.ACCOUNT_UNBLOCKED)
        with fixed_now(rome(2026, 10, 19, 9, 0)):
            self.newer = notify(self.mario, K.BOOKING_CREATED, court="tennis_1", start=START, offered=False)
            self.other = notify(self.lucia, K.CARD_EXPIRES_TODAY)

    def get(self, url, user):
        self.client.force_login(user)
        with fixed_now(NOW):
            return self.client.get(url)

    def post(self, url, user):
        self.client.force_login(user)
        with fixed_now(NOW):
            return self.client.post(url)


class ListTests(NotificationPageTestCase):
    def test_rf38_list_shows_own_notifications(self):
        response = self.get(reverse("notifications"), self.mario)
        self.assertContains(response, BOOKED_TEXT)
        self.assertContains(response, UNBLOCKED_TEXT)
        self.assertNotContains(response, "La tua tessera scade oggi")
        content = response.content.decode()
        # Newest first, with date and time in Italian time.
        self.assertLess(content.index(BOOKED_TEXT), content.index(UNBLOCKED_TEXT))
        self.assertContains(response, "19/10/2026 09:00")
        self.assertContains(response, 'class="unread"', count=2)
        self.assertContains(response, "Segna come letta", count=2)
        self.assertContains(response, "Segna tutte come lette")

    def test_rf38_empty_list(self):
        Notification.objects.filter(user=self.lucia).delete()
        response = self.get(reverse("notifications"), self.lucia)
        self.assertContains(response, "Nessuna notifica.")
        self.assertNotContains(response, "Segna tutte come lette")

    def test_rf38_page_requires_login(self):
        url = reverse("notifications")
        response = self.client.get(url)
        self.assertRedirects(response, f"{reverse('login')}?next={url}")

    def test_rnf02_notifications_page_in_english(self):
        self.mario.language = "en"
        self.mario.save()
        response = self.get(reverse("notifications"), self.mario)
        self.assertContains(response, "<h1>Notifications</h1>", html=True)
        self.assertContains(response, "The admin has booked Tennis 1 for you on 22/10/2026 at 18:00.")
        self.assertContains(response, "Mark as read")

    def test_admin_block_notice_links_to_member_page(self):
        notify(self.admin, K.MEMBER_BLOCKED, member_id=self.mario.pk, name="Mario Rossi", card_code="MARIO")
        response = self.get(reverse("notifications"), self.admin)
        self.assertContains(response, "L&#x27;account di Mario Rossi (MARIO) è stato bloccato al secondo strike.")
        self.assertContains(response, f'href="{reverse("staff_user_detail", args=[self.mario.pk])}"')


class MarkReadTests(NotificationPageTestCase):
    def test_rf38_mark_read_and_mark_all_read(self):
        response = self.post(read_url(self.newer), self.mario)
        self.assertRedirects(response, reverse("notifications"), fetch_redirect_response=False)
        self.newer.refresh_from_db()
        self.older.refresh_from_db()
        self.assertEqual(self.newer.read_at, NOW)
        self.assertIsNone(self.older.read_at)

        response = self.get(reverse("notifications"), self.mario)
        # Read notifications stay in the history (RF-38).
        self.assertContains(response, BOOKED_TEXT)
        self.assertContains(response, "Segna come letta", count=1)

        response = self.post(reverse("notifications_read_all"), self.mario)
        self.assertRedirects(response, reverse("notifications"), fetch_redirect_response=False)
        self.assertFalse(Notification.objects.filter(user=self.mario, read_at__isnull=True).exists())
        # Other users' notifications are not touched.
        self.other.refresh_from_db()
        self.assertIsNone(self.other.read_at)

    def test_rf38_marking_again_keeps_first_read_time(self):
        self.post(read_url(self.newer), self.mario)
        self.client.force_login(self.mario)
        with fixed_now(NOW + datetime.timedelta(hours=1)):
            self.client.post(read_url(self.newer))
        self.newer.refresh_from_db()
        self.assertEqual(self.newer.read_at, NOW)

    def test_rf38_cannot_mark_other_users_notification(self):
        response = self.post(read_url(self.other), self.mario)
        self.assertEqual(response.status_code, 404)
        self.other.refresh_from_db()
        self.assertIsNone(self.other.read_at)

    def test_rf38_mark_read_only_with_post(self):
        response = self.get(read_url(self.newer), self.mario)
        self.assertEqual(response.status_code, 405)
        response = self.get(reverse("notifications_read_all"), self.mario)
        self.assertEqual(response.status_code, 405)


class CounterTests(NotificationPageTestCase):
    def test_rf38_unread_counter_in_menu(self):
        notify(self.admin, K.MEMBER_BLOCKED, member_id=self.mario.pk, name="Mario Rossi", card_code="MARIO")
        # The number is in a badge, with the hidden words for screen readers (piano 10, F36).
        link = '<a href="{url}">Notifiche<span class="nav-count">{n}</span><span class="visually-hidden">{words}</span></a>'
        url = reverse("notifications")
        response = self.get(reverse("account"), self.mario)
        self.assertContains(response, link.format(url=url, n=2, words="non lette"), html=True)
        response = self.get(reverse("calendar"), self.admin)
        self.assertContains(response, link.format(url=url, n=1, words="non letta"), html=True)

        self.post(reverse("notifications_read_all"), self.mario)
        response = self.get(reverse("account"), self.mario)
        self.assertContains(response, f'<a href="{url}">Notifiche</a>', html=True)
        self.assertNotContains(response, "nav-count")
