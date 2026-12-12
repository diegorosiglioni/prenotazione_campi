# Messa in produzione

Guida per mettere online il sito su un server (VPS) con Docker. I file usati sono `compose.prod.yaml`, `docker/` e `.env.prod.example`; le scelte sono spiegate in `piani/07-pannello-admin.md`, sezione 3.

## Come è fatto

| Servizio | Cosa fa |
| --- | --- |
| `db` | PostgreSQL 18.6. I dati stanno nel volume `pgdata`; nessuna porta aperta verso l'esterno |
| `web` | Django con gunicorn. A ogni avvio applica le migrazioni e copia i file statici nel volume `static` |
| `caddy` | Riceve le richieste sulle porte 80 e 443, ottiene da solo il certificato HTTPS, serve i file statici e passa il resto a `web` |
| `scheduler` | Lancia `send_card_reminders` (RF-36) e `purge_old_data` (RNF-06) subito e poi ogni ora |

Tutti i servizi ripartono da soli dopo un errore o un riavvio del server.

## Prima di aprire il sito al pubblico

- [ ] Scegliere un server (VPS) che tiene i dati nell'Unione Europea: l'informativa privacy lo promette (RNF-06).
- [ ] Scrivere in `.env.prod` il titolare (`PRIVACY_OWNER`: nome e indirizzo del circolo) e il contatto per la privacy (`PRIVACY_CONTACT`): senza, lo stack non parte.
- [ ] Far rileggere al titolare l'informativa (`/privacy/`, testo in `templates/privacy.html`): segue lo schema del GDPR ma non è una consulenza legale. I tempi di conservazione sono in `accounts/privacy.py` (piano 9).
- Le prove con Firefox, Edge e Safari non servono: decisione dell'utente del 2026-12-12 (RNF-01).
- [ ] Ricordare che i backup del database sono esclusi per scelta (decisione del 2026-10-20): se il disco del server si rompe, i dati vanno persi.

## Cosa serve

- Un server Linux con Docker e il plugin Compose, raggiungibile da Internet sulle porte 80 e 443.
- Un nome di dominio (per esempio `campi.esempio.it`) che punta all'indirizzo IP del server. Caddy chiede il certificato a Let's Encrypt solo se il dominio arriva davvero al server.

## Prima installazione

Sul server, nella cartella del progetto (copiata con `git clone`):

```sh
cp .env.prod.example .env.prod
nano .env.prod          # SITE_DOMAIN, DJANGO_SECRET_KEY (senza "$"), PRIVACY_OWNER, PRIVACY_CONTACT, POSTGRES_PASSWORD
docker compose -f compose.prod.yaml --env-file .env.prod up -d --build
docker compose -f compose.prod.yaml --env-file .env.prod ps
```

Poi si crea l'account admin, una volta sola (chiede la password):

```sh
docker compose -f compose.prod.yaml --env-file .env.prod exec web python manage.py create_admin
```

## Aggiornamento a una nuova versione

```sh
git pull
docker compose -f compose.prod.yaml --env-file .env.prod up -d --build
```

Le migrazioni partono da sole all'avvio di `web`.

## Controlli e problemi

```sh
docker compose -f compose.prod.yaml --env-file .env.prod logs web          # errori di Django e richieste
docker compose -f compose.prod.yaml --env-file .env.prod logs scheduler    # ogni ora "Promemoria della tessera creati: N" e i conteggi della pulizia dei dati
docker compose -f compose.prod.yaml --env-file .env.prod logs caddy        # certificato HTTPS
docker compose -f compose.prod.yaml --env-file .env.prod exec web python manage.py check --deploy
```

- **`check --deploy`** segnala due avvisi, voluti: W005 (HSTS senza sottodomini) e W021 (HSTS senza *preload*). Così, se serve, è facile tornare indietro da HTTPS. Altri avvisi vanno capiti prima di aprire il sito.
- **Errori imprevisti:** finiscono in `logs web` con il traceback; chi usa il sito vede solo la pagina "Errore imprevisto".
- **Password dell'admin dimenticata** (RF-33): `docker compose -f compose.prod.yaml --env-file .env.prod exec web python manage.py changepassword CODICE`.
- **Fermare tutto** senza perdere i dati: `docker compose -f compose.prod.yaml --env-file .env.prod down`. **Mai** aggiungere `-v`: cancellerebbe i volumi, cioè il database e i certificati.

## Prova sul PC (Windows)

Per provare lo stack prima del server: in `.env.prod` si mette `SITE_DOMAIN=localhost`. Caddy usa allora un certificato suo, che il browser segnala come non attendibile: per la prova va bene. Il nome di progetto `prenotazioni_prod` tiene questo stack separato dal database di sviluppo.

```powershell
Copy-Item .env.prod.example .env.prod      # poi compilare i valori
docker compose -f compose.prod.yaml --env-file .env.prod up -d --build
curl.exe -I http://localhost/login/        # rimanda a https
curl.exe -k -I https://localhost/login/    # 200, con Strict-Transport-Security
docker compose -f compose.prod.yaml --env-file .env.prod down
```
