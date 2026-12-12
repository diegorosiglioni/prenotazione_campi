#!/bin/sh
# Card reminders every hour (RF-36). A failed run is retried an hour later: the command
# catches up by itself and never creates duplicates.
while true; do
    python manage.py send_card_reminders || echo "send_card_reminders failed: retrying in one hour" >&2
    sleep 3600
done
