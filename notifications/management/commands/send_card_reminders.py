from django.core.management.base import BaseCommand
from django.utils.translation import gettext as _

from notifications.reminders import send_card_reminders


class Command(BaseCommand):
    help = "Create the card expiry reminders that are due (RF-36). Meant to run every hour."

    def handle(self, *args, **options):
        created = send_card_reminders()
        self.stdout.write(_("Promemoria della tessera creati: %(count)d") % {"count": created})
