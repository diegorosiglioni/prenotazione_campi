#!/bin/sh
# Start of the web service: database migrations, static files for Caddy, then gunicorn.
set -e
python manage.py migrate --noinput
python manage.py collectstatic --noinput
# Two workers are plenty for the expected load (RNF-09). The control socket (remote admin
# commands) is not used, and the user has no home folder to hold it.
exec gunicorn config.wsgi --bind 0.0.0.0:8000 --workers 2 --access-logfile - --no-control-socket
