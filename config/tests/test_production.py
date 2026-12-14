"""Production settings (RNF-05), error log and translated error pages (RNF-02)."""

import io
import json
import logging
import os
import subprocess
import sys

from django.conf import settings
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import path, reverse

from accounts.tests.helpers import make_member

# Settings are read once per process: a separate interpreter shows what DJANGO_HTTPS changes.
READ_SETTINGS = """
import json, os
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
from django.conf import settings
print(json.dumps({
    "ssl_redirect": settings.SECURE_SSL_REDIRECT,
    "session_cookie_secure": settings.SESSION_COOKIE_SECURE,
    "csrf_cookie_secure": settings.CSRF_COOKIE_SECURE,
    "hsts_seconds": settings.SECURE_HSTS_SECONDS,
    "hsts_subdomains": settings.SECURE_HSTS_INCLUDE_SUBDOMAINS,
    "hsts_preload": settings.SECURE_HSTS_PRELOAD,
    "proxy_ssl_header": settings.SECURE_PROXY_SSL_HEADER,
    "staticfiles": settings.STORAGES["staticfiles"]["BACKEND"],
    "static_root": str(settings.STATIC_ROOT),
    "password_hasher": settings.PASSWORD_HASHERS[0],
}))
"""


PRIVACY_ENV = {"PRIVACY_OWNER": "Circolo", "PRIVACY_CONTACT": "segreteria@example.com"}


def run_settings(https, **extra_env):
    env = dict(os.environ, DJANGO_HTTPS=https, **extra_env)
    return subprocess.run(
        [sys.executable, "-c", READ_SETTINGS],
        cwd=settings.BASE_DIR,
        env=env,
        capture_output=True,
        text=True,
    )


def read_settings(https):
    result = run_settings(https, **PRIVACY_ENV)
    result.check_returncode()
    return json.loads(result.stdout)


class HttpsSettingsTests(SimpleTestCase):
    def test_rnf05_https_settings_on_when_enabled(self):
        values = read_settings("true")
        self.assertIs(values["ssl_redirect"], True)
        self.assertIs(values["session_cookie_secure"], True)
        self.assertIs(values["csrf_cookie_secure"], True)
        self.assertEqual(values["hsts_seconds"], 365 * 24 * 60 * 60)
        # Easy to undo: no subdomains, no preload list (choice 13 of piano 7).
        self.assertIs(values["hsts_subdomains"], False)
        self.assertIs(values["hsts_preload"], False)
        # Caddy tells Django the request was HTTPS.
        self.assertEqual(values["proxy_ssl_header"], ["HTTP_X_FORWARDED_PROTO", "https"])
        # File names carry a hash of their content (choice 12).
        self.assertEqual(values["staticfiles"], "django.contrib.staticfiles.storage.ManifestStaticFilesStorage")
        self.assertEqual(values["static_root"], str(settings.BASE_DIR / "staticfiles"))

    def test_rnf06_production_needs_privacy_owner_and_contact(self):
        for missing in ("PRIVACY_OWNER", "PRIVACY_CONTACT"):
            with self.subTest(missing=missing):
                env = dict(PRIVACY_ENV, **{missing: ""})
                result = run_settings("true", **env)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(f"Missing required environment variable {missing}", result.stderr)
        # On the PC they may be missing.
        self.assertEqual(run_settings("false", PRIVACY_OWNER="", PRIVACY_CONTACT="").returncode, 0)

    def test_rnf06_compose_requires_privacy_values(self):
        compose = (settings.BASE_DIR / "compose.prod.yaml").read_text(encoding="utf-8")
        self.assertIn("PRIVACY_OWNER: ${PRIVACY_OWNER:?set PRIVACY_OWNER}", compose)
        self.assertIn("PRIVACY_CONTACT: ${PRIVACY_CONTACT:?set PRIVACY_CONTACT}", compose)

    def test_rnf05_https_settings_off_by_default(self):
        values = read_settings("")
        self.assertIs(values["ssl_redirect"], False)
        self.assertIs(values["session_cookie_secure"], False)
        self.assertIs(values["csrf_cookie_secure"], False)
        self.assertEqual(values["hsts_seconds"], 0)
        self.assertIsNone(values["proxy_ssl_header"])
        self.assertEqual(values["staticfiles"], "django.contrib.staticfiles.storage.StaticFilesStorage")


class PasswordHashTests(SimpleTestCase):
    def test_rnf05_site_keeps_slow_password_hash(self):
        """Outside "manage.py test" passwords keep Django's default hash, with or without HTTPS."""
        for https in ("true", ""):
            with self.subTest(https=https):
                self.assertEqual(
                    read_settings(https)["password_hasher"], "django.contrib.auth.hashers.PBKDF2PasswordHasher"
                )

    def test_env_tests_use_fast_password_hash(self):
        """The tests create many users: they use the fast hash suggested by the Django docs."""
        self.assertEqual(settings.PASSWORD_HASHERS, ["django.contrib.auth.hashers.MD5PasswordHasher"])


def broken_view(request):
    raise RuntimeError("unexpected failure for the log test")


urlpatterns = [path("broken/", broken_view)]


@override_settings(ROOT_URLCONF="config.tests.test_production")
class ErrorLogTests(TestCase):
    def test_env_unexpected_errors_logged_to_console(self):
        """Specifiche, sezione 3 "Errori": unexpected errors end up in the server log, not in an email."""
        handlers = [h for h in logging.getLogger("django").handlers if isinstance(h, logging.StreamHandler)]
        self.assertTrue(handlers)
        stream = io.StringIO()
        previous = [handler.setStream(stream) for handler in handlers]
        self.client.raise_request_exception = False
        try:
            response = self.client.get("/broken/")
        finally:
            for handler, old in zip(handlers, previous):
                handler.setStream(old)
        self.assertIn("RuntimeError: unexpected failure for the log test", stream.getvalue())
        # The visitor sees a plain, translated page, never the details (RNF-02).
        self.assertContains(response, "Errore imprevisto", status_code=500)
        # It keeps the club's name and logo, without base.html (decisioni.md, 2026-12-14).
        self.assertContains(response, "<title>Errore imprevisto · Palle Girate</title>", status_code=500)
        self.assertContains(response, 'class="site-logo"', status_code=500)
        self.assertNotContains(response, "unexpected failure", status_code=500)


class ErrorPageTests(TestCase):
    def setUp(self):
        self.member = make_member(card_code="MARIO", must_change_password=False)

    def test_rnf02_error_pages_translated(self):
        response = self.client.get("/no-such-page/")
        self.assertContains(response, "Pagina non trovata", status_code=404)

        self.client.force_login(self.member)
        response = self.client.get(reverse("staff_money"))
        self.assertContains(response, "Accesso non consentito", status_code=403)

        self.member.language = "en"
        self.member.save()
        response = self.client.get("/no-such-page/")
        self.assertContains(response, "Page not found", status_code=404)
        response = self.client.get(reverse("staff_money"))
        self.assertContains(response, "Access denied", status_code=403)
