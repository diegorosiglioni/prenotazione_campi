# 12 – Riscrittura con FastAPI e Angular: piano generale

> **Superato il 14/12/2026.** L'utente ha chiarito che vuole tenere il progetto Django e adattarlo ai nuovi requisiti (D1 rivista, `decisioni.md`). Questo piano e le decisioni R1–R10 non valgono più; restano come storia.

14/12/2026 · branch `feature/requisiti-asd` · piano **approvato**: decisioni R1–R10 prese ("tutte come consigliato"), registrate in `decisioni.md`

La decisione D1 del lavoro 11 dice di riscrivere il progetto con lo stack chiesto da `ASD-Richieste.md`. Questo file è il piano **generale**: come è fatto il nuovo progetto, in quali pezzi si divide e in che ordine. Ogni pezzo avrà poi il suo piano (`piani/12-1-….md`, `12-2-….md`, …) da approvare prima di scrivere codice, come per i pezzi Django. **Nessun codice viene scritto prima dell'approvazione di questo piano e del piano del pezzo 1.**

Glossario minimo:
- **Backend**: il programma sul server che applica le regole e parla con il database (qui FastAPI, in Python).
- **Frontend**: le pagine che girano nel browser (qui Angular, in TypeScript).
- **API**: gli indirizzi che il frontend chiama per leggere e scrivere dati (per esempio `POST /api/bookings`).
- **ORM**: libreria che traduce le tabelle del database in classi Python (qui SQLAlchemy).
- **Migrazione**: un file che cambia la struttura del database un passo alla volta (qui Alembic).
- **Reverse proxy**: il programma davanti a tutto che riceve le richieste HTTPS e le passa al frontend o al backend (qui Caddy, come oggi).
- **Coda delle email (outbox)**: tabella in cui si scrivono le email da mandare, nella stessa transazione dell'operazione; un processo a parte le spedisce (REQ-NOT-05…07).

## 1. Cosa c'è sul PC (verificato il 14/12/2026)

- Python 3.13.14, Node 24.15.0 con npm 11.12.1, Docker 29.9.1 con Compose 5.6.0. Angular CLI non è installato globalmente: si usa con `npx` dalla cartella del frontend.
- PostgreSQL 18.6 di sviluppo in Docker sulla porta 5433, come oggi.
- Il codice Django è a livello della radice (`accounts/`, `bookings/`, …), con 440 test.

## 2. Come è fatto il nuovo progetto (proposta)

```
backend/            FastAPI: app/, tests/, alembic/, pyproject o requirements.txt, Dockerfile
frontend/           Angular: src/, angular.json, package.json, Dockerfile (build) 
docker/             Caddyfile (HTTPS locale), script di backup e ripristino
compose.yaml        db, backend, worker, frontend+caddy, mailpit, backup: tutto con "docker compose up"
```

- **Backend**: FastAPI con SQLAlchemy 2 e Alembic su PostgreSQL 18. Le regole stanno in funzioni di servizio (come oggi in Django), le API sono sottili. Ora corrente da un solo punto, fissabile nei test (REQ-TIME-07). Vincoli nel database: esclusione per la sovrapposizione (REQ-TIME-05), conteggio delle 3 attive sotto blocco di riga (REQ-BOOK-07), una sola penalità per prenotazione (REQ-PEN-02). Errori di dominio con un codice e un messaggio tradotto.
- **Accesso**: cookie di sessione `HttpOnly`, `Secure`, `SameSite=Strict`, con un token casuale salvato nel database solo come impronta (REQ-NFR-03), scadenza 12 ore (REQ-ACC-05), sessioni cancellate dal worker (REQ-ACC-09). Documentazione automatica dell'API (`/docs`) spenta (REQ-NFR-03).
- **Frontend**: Angular, pagine per ruolo (REQ-UI-14, 15), responsive (REQ-UI-09), 4 lingue (REQ-UI-11), carattere di sistema e colori di REQ-UI-16, nessuna libreria grafica, grafici in SVG scritti a mano (REQ-DASH-08). Il codice di primo accesso arriva nella parte del link dopo `#`, che il browser non manda al server (REQ-NOT-09).
- **Worker**: un processo Python, nello stesso codice del backend, che ogni minuto spedisce le email in coda e a intervalli fissi applica le penalità scadute, pulisce sessioni e codici e applica la conservazione dei dati; ricorda nel database l'ultima esecuzione di ogni operazione, così al riavvio recupera quelle saltate (REQ-NFR-06).
- **Caddy**: unico servizio raggiungibile, solo su `127.0.0.1`, HTTPS con certificato locale (REQ-NFR-04); serve il frontend e passa `/api/` al backend. Database, backend, worker e Mailpit non hanno porte aperte verso l'esterno, salvo le porte di sviluppo su `127.0.0.1`.
- **Mailpit**: server di posta locale; le email si leggono dalla sua pagina web su `127.0.0.1` (D20).
- **Backup**: un contenitore che una volta al giorno fa `pg_dump` in una cartella del PC, più uno script di ripristino (REQ-NFR-05).
- **Test**: backend con pytest su PostgreSQL vero (database di test separato), scritti prima del codice; i nomi citano l'ID REQ (`test_req_book_05_...`). Frontend con lo strumento di test predefinito di Angular. Prove nel browser con Claude in Chrome alla fine di ogni pezzo. Nessuna CI remota (D21).

## 3. Pezzi, in ordine

Ogni pezzo: branch `feature/<nome>` da `develop`, piano approvato, test prima del codice, prova nel browser, PR verso `develop` su richiesta.

| N. | Pezzo | Requisiti principali | Note |
| --- | --- | --- | --- |
| 1 | Base del nuovo progetto | REQ-NFR-04, 08, REQ-NFR-03 (in parte); REQ-TIME-07; REQ-UI-09…13, 16, 17 (scheletro: intestazione, menu, lingue, piè di pagina, messaggi d'errore, pagine admin per schermo grande) | Cartelle, `compose.yaml` con tutti i servizi, Caddy HTTPS locale, Mailpit, backend vuoto con salute, database e migrazioni, frontend vuoto con le 4 lingue; tolta la CI di GitHub (D21); versioni verificate sulla documentazione ufficiale |
| 2 | Soci, tessere, account e accesso | REQ-MEM-01…13, REQ-ACC-01…09, REQ-ROLE-01…05, REQ-NOT-04…10 (coda e invio), REQ-NFR-06 (worker), REQ-PRIV-01, 02 | Comando per admin e controllo ingresso; primo accesso via email; informativa e sua conferma |
| 3 | Bacheca e prenotazione del socio | REQ-TIME-01…06, REQ-UI-01…08, 15, 18, REQ-BOOK-01…07, 13…15, REQ-NFR-01 | Vincoli nel database e prove di concorrenza; foto provvisorie (D6) e animazione iniziale |
| 4 | Cancellazioni, prenotazioni dell'admin e Giornata | REQ-CAN-01…05, REQ-ADM-01…05, REQ-BOOK-08…12, REQ-DAY-01…05, REQ-UI-19 | Riserva dell'ASD e beneficiario (D26) |
| 5 | Controllo ingresso, pagamenti, rimborsi e penalità | REQ-GATE-01…09, REQ-PAY-01…07, REQ-REF-01, 02, REQ-PEN-01…11 | Penalità a tempo nel worker e "pigre" (D11, D27); revoca (D9) |
| 6 | Pagine Soci ed Email dell'admin | REQ-MEM-14…16, REQ-NOT-01…03, 11, REQ-UI-14 | Promemoria e solleciti a comando |
| 7 | Cruscotto | REQ-DASH-01…08 | Grafici SVG senza librerie |
| 8 | Privacy completa | REQ-PRIV-03…08 | Archiviazione, anonimato, esportazione JSON, cancellazione su richiesta |
| 9 | Operazioni e consegna | REQ-NFR-02, 05, 07, 09 | Backup e ripristino, dati di prova in un database separato (D24), prova di carico, guida; **rimozione del codice Django** |

Copertura: ogni REQ-… compare in almeno un pezzo; il controllo finale (come nel lavoro 11) si rifà alla fine del pezzo 9 sui nomi dei test.

## 4. Decisioni da prendere

Ogni punto ha un'opzione consigliata. Basta rispondere come l'altra volta ("tutte come consigliato", oppure "R3 b, il resto come consigliato").

**R1 – Dove mettere il nuovo codice.**
- **a) Nello stesso repository, in `backend/` e `frontend/` (consigliata)**: storia, documenti e PR restano insieme; il codice Django resta in radice finché serve da riferimento.
- b) Un repository nuovo.

**R2 – Quando togliere il codice Django.**
- **a) Alla fine, nel pezzo 9 (consigliata)**: fino ad allora si consultano regole e test vecchi; Git conserva comunque tutto.
- b) Subito, nel pezzo 1: radice più pulita, ma si perde il riferimento a portata di mano.

**R3 – Le 4 lingue in Angular (REQ-UI-11).**
- **a) Lo strumento ufficiale di Angular (`@angular/localize`) (consigliata)**: nessuna libreria esterna; si costruisce una versione del sito per lingua (`/it/`, `/en/`, `/fr/`, `/de/`); il cambio di lingua ricarica subito la pagina nella lingua scelta e la scelta resta nel browser.
- b) Una libreria che traduce senza ricaricare (per esempio Transloco): cambio senza ricarica, ma una dipendenza in più e traduzioni in file separati dal codice.

**R4 – Come si resta collegati.**
- **a) Cookie di sessione con token salvato come impronta nel database (consigliata)**: rispetta REQ-NFR-03 e REQ-ACC-09 (le sessioni si possono cancellare), si chiude con "Esci" lato server.
- b) Token JWT nel browser: non si può chiudere una sessione dal server prima della scadenza, e REQ-ACC-09 non avrebbe senso.

**R5 – Libreria per le password.**
- **a) Quella indicata dalla documentazione ufficiale di FastAPI al momento del pezzo 1 (consigliata)**, con l'algoritmo Argon2; verificata nel piano del pezzo 1.
- b) Indicarne un'altra.

**R6 – Accesso al database.**
- **a) SQLAlchemy 2 (consigliata)**: è la base di Alembic, che il vincolo chiede, e regge vincoli di esclusione e blocchi di riga.
- b) SQLModel (costruito sopra SQLAlchemy): più corto da scrivere, ma un livello in più e meno documentato per i vincoli PostgreSQL.

**R7 – Operazioni periodiche (REQ-NFR-06).**
- **a) Un worker Python scritto nel progetto, senza librerie (consigliata)**: ciclo ogni minuto, registro dell'ultima esecuzione nel database, recupero delle esecuzioni saltate.
- b) Una libreria di pianificazione (per esempio APScheduler).

**R8 – Sviluppo sul PC.**
- **a) (consigliata)** Sistema completo con `docker compose up --build` (il "solo comando" del vincolo); per lavorare più in fretta, backend da `.venv` e frontend con `npx ng serve` sul PC, contro il database in Docker, come oggi con Django.
- b) Sempre e solo dentro Docker, anche per i test.

**R9 – Prove del frontend.**
- **a) (consigliata)** Test dei componenti con lo strumento predefinito di Angular per la logica delle pagine (calendario, moduli), più la prova nel browser con Claude in Chrome a fine pezzo. Nessun framework di prove automatiche nel browser per ora.
- b) Aggiungere anche prove automatiche nel browser (per esempio Playwright): più sicurezza, una dipendenza e un tempo di prova in più.

**R10 – Da dove parte il pezzo 1.**
- **a) (consigliata)** Prima si unisce `feature/requisiti-asd` a `develop` (push e PR, il merge lo fai tu), poi il pezzo 1 parte da `develop`.
- b) Il pezzo 1 parte subito da `feature/requisiti-asd`.

## 5. Prossimi passi

1. ~~Risposte dell'utente a R1–R10~~ (fatto il 14/12/2026).
2. ~~Registrare le risposte in `decisioni.md` e mettere questo piano nel commit~~ (fatto; PR di `feature/requisiti-asd` verso `develop`).
3. Dopo il merge della PR (lo fa l'utente): piano del pezzo 1 (`piani/12-1-base.md`): versioni delle librerie verificate sulla documentazione ufficiale, file da creare, prove; da approvare prima di scrivere codice.
