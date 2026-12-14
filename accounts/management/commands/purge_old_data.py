from django.core.management.base import BaseCommand
from django.utils.translation import gettext as _

from accounts.privacy import purge_old_data


class Command(BaseCommand):
    help = "Remove personal data older than their retention period (RNF-06). Safe to run every hour."

    def handle(self, *args, **options):
        result = purge_old_data()
        lines = [
            (_("Tentativi di login cancellati: %(count)d"), result.login_attempts),
            (_("Sessioni scadute cancellate: %(count)d"), result.sessions),
            (_("Notifiche cancellate: %(count)d"), result.notifications),
            (_("Prenotazioni cancellate: %(count)d"), result.bookings),
            (_("Righe del registro azioni cancellate: %(count)d"), result.action_logs),
            (_("Tesserati resi anonimi: %(count)d"), result.anonymized_members),
        ]
        for text, count in lines:
            self.stdout.write(text % {"count": count})
