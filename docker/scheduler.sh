#!/bin/sh
# Every hour: card reminders (RF-36) and removal of data past their retention period (RNF-06).
# A failed run is retried an hour later: both commands catch up by themselves and never
# create duplicates or remove anything twice.
while true; do
    python manage.py send_card_reminders || echo "send_card_reminders failed: retrying in one hour" >&2
    python manage.py purge_old_data || echo "purge_old_data failed: retrying in one hour" >&2
    sleep 3600
done
