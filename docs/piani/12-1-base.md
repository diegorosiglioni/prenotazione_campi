# 12.1 – Pezzo 1 della riscrittura: base del nuovo progetto

> **Abbandonato il 14/12/2026, senza commit.** Durante il lavoro l'utente ha chiarito che vuole tenere il progetto Django (D1 rivista, `decisioni.md`). Erano fatti: backend FastAPI con 7 test verdi, frontend Angular con 10 test verdi e le 4 lingue costruite, file Docker; il sistema completo non era ancora partito (`alembic` non trovava il pacchetto `app`, corretto ma non riprovato). Tutto scartato: restano le scoperte registrate in `decisioni.md` (tempo reale e cambio dell'ora). Il piano resta come storia.

14/12/2026 · branch `feature/base-fastapi` (da `develop` dopo la PR #19) · passo **Plan**: in attesa dell'approvazione dell'utente (decisioni B1–B7, sezione 6)

Primo dei 9 pezzi di `12-riscrittura.md`. Prepara lo scheletro su cui si costruiscono gli altri: cartelle, contenitori, database con migrazioni, backend e frontend vuoti ma funzionanti, HTTPS locale, posta locale, 4 lingue. **Nessuna regola di prenotazione in questo pezzo.**

Glossario minimo:
- **Scheletro**: il progetto che si avvia e risponde, senza ancora le funzioni.
- **Health check** (controllo di salute): un indirizzo, qui `/api/health`, che risponde "ok" se il backend vede il database.
- **Build per lingua**: con `@angular/localize` Angular produce una copia del sito per ogni lingua (`/it/`, `/en/`, `/fr/`, `/de/`), con i testi già tradotti dentro (R3).
- **Database di test**: un database separato, creato e cancellato dai test, mai quello di sviluppo.

## 1. Requisiti coperti

| Requisito | Cosa fa questo pezzo |
| --- | --- |
| REQ-NFR-04 | Tutti i servizi ascoltano solo su `127.0.0.1`; posta verso Mailpit locale |
| REQ-NFR-08 | Configurazione in `.env` (fuori da Git) con l'esempio in `.env.example` |
| REQ-NFR-03 (in parte) | HTTPS con certificato locale di Caddy; documentazione dell'API spenta (`/docs`, `/redoc`, `/openapi.json` rispondono 404); nessun segreto nel codice; servizi interni senza porte verso l'esterno |
| REQ-TIME-07 | Ora corrente da un solo punto (`app/clock.py`), sempre nel fuso di Roma, fissabile nei test |
| REQ-UI-09, 10 | Impaginazione responsive di base (smartphone e schermo grande) |
| REQ-UI-11 | 4 lingue, cambio immediato, scelta ricordata nel browser |
| REQ-UI-12 | Funzione unica del frontend per scrivere date e ore nel fuso di Roma |
| REQ-UI-13 | Il backend risponde agli errori con un **codice**; il frontend lo trasforma in una frase tradotta (B4) |
| REQ-UI-16, 17 | Colori in variabili (verde, giallo, grigio), carattere di sistema, schede arrotondate; intestazione con logo provvisorio (D6), menu con «Bacheca» per prima e voce corrente evidenziata, scelta della lingua; piè di pagina in fondo con privacy e «© anno ASD Palle Girate» |
| D21 | Tolta la CI di GitHub |

La pagina «Bacheca» in questo pezzo è solo un segnaposto ("in arrivo"); la griglia arriva nel pezzo 3. Il link alla privacy porta a una pagina segnaposto; il testo arriva nel pezzo 2.

## 2. Versioni (verificate il 14/12/2026)

Fonti: PyPI e npm (registri ufficiali dei pacchetti), Docker Hub (immagini ufficiali), documentazione ufficiale di FastAPI per le password (consiglia `pwdlib[argon2]`, algoritmo Argon2). Si fissano solo le dipendenze dirette, come per Django.

**Backend (Python 3.13)** – `backend/requirements.txt`:

| Pacchetto | Versione | Uscita | Perché serve |
| --- | --- | --- | --- |
| fastapi | 0.168.0 | 11/12/2026 | Vincolo dello stack |
| uvicorn[standard] | 0.56.0 | 07/12/2026 | Server che fa girare FastAPI. La 0.57.0 è uscita oggi: si aspetta (B2) |
| sqlalchemy | 2.1.10 | 04/12/2026 | Accesso al database (R6) |
| alembic | 1.20.1 | 22/10/2026 | Migrazioni, vincolo dello stack |
| psycopg[binary] | 3.3.10 | 08/12/2026 | Driver PostgreSQL (lo stesso del codice Django) |
| pydantic-settings | 2.16.4 | 03/12/2026 | Legge la configurazione da `.env` |
| pwdlib[argon2] | 0.4.2 | 15/11/2026 | Password (R5); si usa dal pezzo 2, ma si fissa ora |

`backend/requirements-dev.txt` (solo per i test, include il precedente): pytest 9.2.0 (27/10/2026), httpx 0.29.0 (26/11/2026, serve al client di prova di FastAPI).

**Frontend** – Angular 22.3 (CLI 22.3.1 del 09/12/2026, `@angular/core` e `@angular/localize` 22.3.3), TypeScript 6.0.3 (Angular 22 accetta solo `>=6.0 <6.1`, non la 7), Node 24 (sul PC c'è 24.15.0, il minimo richiesto da Angular 22). Il resto lo decide `ng new` (strumento di test predefinito compreso, R9).

**Immagini Docker**: `python:3.13.18-slim-trixie`, `node:24.24.0-alpine3.25` (solo per costruire il frontend), `caddy:2.11.9-alpine`, `axllent/mailpit:v1.35.1`, `postgres:18.7` (B1).

## 3. File

```
backend/
  app/main.py          FastAPI: router /api, docs spente, gestione degli errori con codice
  app/config.py        impostazioni da .env (pydantic-settings), nessun valore segreto predefinito
  app/db.py            motore e sessioni SQLAlchemy
  app/clock.py         now() nel fuso di Roma; fixed_now() per i test
  app/errors.py        DomainError(code) e risposta {"code": ...} con stato 400/404/409
  app/api/health.py    GET /api/health: "ok" se il database risponde
  alembic.ini, alembic/env.py, alembic/versions/0001_base.py   (estensione btree_gist, che servirà ai vincoli di esclusione)
  tests/conftest.py    database di test separato, migrazioni applicate, ogni test in una transazione annullata
  tests/test_*.py
  requirements.txt, requirements-dev.txt, Dockerfile
frontend/              creato con ng new (senza SSR, CSS semplice, routing), più:
  src/app/layout/      intestazione, menu, scelta della lingua, piè di pagina
  src/app/pages/       bacheca e privacy segnaposto
  src/app/shared/      formato delle date nel fuso di Roma; messaggi d'errore dai codici
  src/locale/          messages.xlf (italiano, sorgente), messages.en.xlf, .fr.xlf, .de.xlf
  src/styles.css       variabili dei colori e base responsive
  Dockerfile           costruisce le 4 lingue con Node e le copia in Caddy
  Caddyfile            HTTPS locale, /api verso il backend, / verso la lingua scelta
compose.yaml           db, backend, web (Caddy con il frontend), mailpit (B3)
.env.example           nuove variabili del backend e di Mailpit, senza segreti
```

Tolti: `.github/workflows/tests.yml` e il badge del `README.md` (D21). Non si tocca il codice Django né `compose.prod.yaml` (restano fino al pezzo 9, R2).

## 4. Test (scritti prima del codice)

Backend (pytest su PostgreSQL vero, database di test separato):
- `test_req_nfr_03_api_docs_not_exposed`: `/docs`, `/redoc`, `/openapi.json` → 404.
- `test_env_health_ok`: `/api/health` → 200 con il database acceso.
- `test_req_time_07_now_is_rome_aware` e `test_req_time_07_dst_change`: l'ora è nel fuso di Roma e il passaggio all'ora legale non sposta i calcoli.
- `test_req_ui_13_domain_error_returns_code`: un errore di dominio risponde con il suo codice e lo stato giusto.
- `test_env_migrations_up_to_date`: `alembic check` non trova differenze tra modelli e migrazioni.

Frontend (strumento di test predefinito di Angular):
- `test_req_ui_17`: «Bacheca» è la prima voce del menu e la pagina corrente è evidenziata.
- `test_req_ui_16`: il piè di pagina ha il link alla privacy e «© <anno corrente> ASD Palle Girate».
- `test_req_ui_11`: la scelta della lingua viene ricordata nel browser.
- `test_req_ui_12`: una data UTC viene scritta nell'ora di Roma (anche con l'ora legale).
- `test_req_ui_13`: un codice d'errore noto diventa la sua frase; uno sconosciuto una frase generica.

(Nei test Angular il nome del requisito va nel titolo del test, perché non sono funzioni Python.)

## 5. Prove e verifiche

1. `pytest` del backend e test del frontend tutti verdi; ogni test nuovo visto fallire prima del codice.
2. `ng build` delle 4 lingue senza testi non tradotti.
3. `docker compose up --build` con un solo comando: tutti i servizi "healthy"; `docker compose ps` mostra porte solo su `127.0.0.1`.
4. `curl.exe -k https://localhost/api/health` → ok; `http://localhost/` → reindirizzato a HTTPS; `https://localhost/` → la lingua scelta (italiano la prima volta); `/docs` → 404.
5. Pagina di Mailpit su `http://127.0.0.1:8025` raggiungibile (nessuna email ancora: le manda il pezzo 2).
6. Prova nel browser con Claude in Chrome: intestazione, menu, cambio lingua (ricordato dopo una nuova apertura), piè di pagina in fondo anche con poco contenuto, larghezza da smartphone e da 1280 px.
7. Il codice Django funziona ancora: `docker compose up -d db` e i suoi 440 test.

Commit (solo su richiesta): uno per backend, uno per frontend, uno per Docker e la CI tolta, uno per i documenti (`CLAUDE.md` con i nuovi comandi davvero eseguiti, `handoff.md`, `decisioni.md`, questo piano).

## 6. Decisioni da prendere

**B1 – PostgreSQL 18.6 → 18.7.** È un aggiornamento di correzione: stesso formato dei dati, il volume esistente resta valido.
- **a) Passare a 18.7, anche per il database di sviluppo (consigliata).**
- b) Restare su 18.6.

**B2 – Versioni appena uscite.** uvicorn 0.57.0 è uscito oggi.
- **a) Usare la versione precedente di un pacchetto uscito da meno di 3 giorni, qui uvicorn 0.56.0 (consigliata)**; le altre versioni hanno tutte almeno 3 giorni.
- b) Sempre l'ultima.

**B3 – `compose.yaml`.**
- **a) Diventa il sistema completo (consigliata)**: il servizio `db` resta uguale, quindi il codice Django funziona ancora con `docker compose up -d db`; `compose.prod.yaml` (Django) resta com'è fino al pezzo 9.
- b) Un file nuovo a parte (per esempio `compose.new.yaml`), con un comando più lungo.

**B4 – Testi degli errori.**
- **a) Il backend manda solo un codice; il frontend scrive la frase nella lingua della pagina (consigliata)**: tutte le traduzioni stanno in un posto solo (Angular).
- b) Il backend traduce i messaggi: servirebbero traduzioni anche in Python.

**B5 – Lingua della prima visita.** `ASD-Richieste.md` non dice quale sia la lingua di partenza.
- **a) Italiano, finché il visitatore non ne sceglie un'altra (consigliata)**: come la decisione attuale (italiano predefinito).
- b) La lingua del browser, se è una delle 4.

**B6 – Porte sul PC.**
- **a) (consigliata)** Sito su `https://localhost` (porte 443 e 80 di `127.0.0.1`), pagina di Mailpit su `127.0.0.1:8025`, database su `127.0.0.1:5433` come oggi, backend su `127.0.0.1:8000` solo per lo sviluppo. Le porte 80 e 443 sono le stesse dello stack di produzione Django: i due non si accendono insieme.
- b) Porte diverse per il nuovo sito (per esempio `https://localhost:8443`).

**B7 – Ambiente Python del backend.**
- **a) Un ambiente separato `backend/.venv` (consigliata)**, così le librerie di FastAPI non si mescolano con quelle di Django; già escluso da Git (`.venv/` vale in ogni cartella).
- b) Lo stesso `.venv` di Django.
