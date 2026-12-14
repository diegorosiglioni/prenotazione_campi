# Image of the web and scheduler services (compose.prod.yaml).
FROM python:3.13.18-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

# gettext provides msgfmt, used by compilemessages below.
RUN apt-get update \
    && apt-get install --yes --no-install-recommends gettext \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
# Settings need these variables to load; the real values arrive when the container starts.
RUN DJANGO_SECRET_KEY=build-only POSTGRES_DB=build POSTGRES_USER=build POSTGRES_PASSWORD=build \
    python manage.py compilemessages

# Run without root privileges. staticfiles/ becomes the volume shared with Caddy.
RUN useradd --system --uid 1000 --no-create-home app \
    && mkdir staticfiles \
    && chown app staticfiles
USER app

EXPOSE 8000
CMD ["sh", "docker/start-web.sh"]
