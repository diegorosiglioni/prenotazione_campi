from django.db import IntegrityError, transaction
from django.test import TestCase

from accounts.tests.helpers import make_member
from notifications.models import Notification


class DedupKeyConstraintTests(TestCase):
    def setUp(self):
        self.mario = make_member(card_code="MARIO")
        self.lucia = make_member(card_code="LUCIA")

    def insert(self, user, dedup_key=None):
        return Notification.objects.create(user=user, kind=Notification.Kind.CARD_EXPIRING, dedup_key=dedup_key)

    def test_rf36_dedup_key_unique_per_user_in_db(self):
        self.insert(self.mario, "card_expiring:2026-11-30")
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.insert(self.mario, "card_expiring:2026-11-30")
        # Another user, another key, or no key at all: allowed.
        self.insert(self.lucia, "card_expiring:2026-11-30")
        self.insert(self.mario, "card_expiring:2027-11-30")
        self.insert(self.mario)
        self.insert(self.mario)
        self.assertEqual(Notification.objects.count(), 5)

    def test_rf38_new_notification_is_unread(self):
        notification = self.insert(self.mario)
        self.assertIsNone(notification.read_at)
        self.assertFalse(notification.is_read)
