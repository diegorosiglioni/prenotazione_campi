"""Privacy notice page (RNF-06) and the settings that name the data controller."""

from django.conf import settings
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.tests.helpers import make_member

OWNER = {"PRIVACY_OWNER": "Circolo Sportivo Prova", "PRIVACY_CONTACT": "segreteria@example.com"}


@override_settings(**OWNER)
class PrivacyPageTests(TestCase):
    def test_rnf06_privacy_page_public(self):
        response = self.client.get(reverse("privacy"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "<h1>Informativa privacy</h1>", html=True)
        self.assertContains(response, "Circolo Sportivo Prova")
        self.assertContains(response, "segreteria@example.com")

    def test_rnf06_privacy_page_shows_retention_periods(self):
        response = self.client.get(reverse("privacy"))
        for text in ("24 ore", "12 mesi", "24 mesi", "30 minuti", "Garante per la protezione dei dati personali"):
            with self.subTest(text=text):
                self.assertContains(response, text)

    def test_rnf02_privacy_page_in_english(self):
        self.client.cookies[settings.LANGUAGE_COOKIE_NAME] = "en"
        response = self.client.get(reverse("privacy"))
        self.assertContains(response, "<h1>Privacy notice</h1>", html=True)
        self.assertContains(response, "24 hours")
        self.assertContains(response, "12 months")

    def test_rnf06_privacy_link_on_every_page(self):
        link = f'href="{reverse("privacy")}"'
        self.assertContains(self.client.get(reverse("login")), link)
        member = make_member(card_code="MARIO", must_change_password=False)
        self.client.force_login(member)
        self.assertContains(self.client.get(reverse("calendar")), link)

    def test_rnf06_privacy_page_reachable_before_password_change(self):
        # A member with a temporary password is sent to the password page everywhere else (RF-32).
        member = make_member(card_code="MARIO")
        self.client.force_login(member)
        self.assertEqual(self.client.get(reverse("privacy")).status_code, 200)


@override_settings(PRIVACY_OWNER="", PRIVACY_CONTACT="")
class PrivacyPageWithoutOwnerTests(TestCase):
    def test_rnf06_missing_owner_is_visible(self):
        response = self.client.get(reverse("privacy"))
        self.assertContains(response, "da completare prima della messa online", count=2)
