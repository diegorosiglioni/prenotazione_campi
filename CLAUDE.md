# Prenotazione campi sportivi

Web app che sostituisce le prenotazioni a voce, al bar e per telefono per i 5 campi dell'ASD Palle Girate.
I requisiti sono in `docs/requisiti-prenotazione-campi.md` e sono la fonte di verità; vengono da `ASD-Richieste.md`
(radice del progetto), la versione definitiva data al progetto.
Le decisioni prese durante il progetto sono in `docs/decisioni.md`.

## Stato attuale
- **Requisiti riscritti il 14/12/2026** da `ASD-Richieste.md` (lavoro 11, unito in `develop` con la PR #19): confronto e decisioni D1–D28 in `docs/piani/11-allineamento-requisiti.md`, risposte in `docs/decisioni.md`. ID ufficiali REQ-…; RF/RNF ritirati, con tabella di corrispondenza in fondo ai requisiti.
- **Si tiene Django** (D1 rivista il 14/12/2026, scostamento dai vincoli tecnici di `ASD-Richieste.md`): il codice esistente si adatta ai requisiti REQ un pezzo alla volta, ognuno con il suo piano approvato. La riscrittura in FastAPI e Angular (`docs/piani/12-riscrittura.md`, `12-1-base.md`) è abbandonata. Piano generale approvato: `docs/piani/13-adattamento.md` (19 pezzi in ordine, regole comuni, decisioni A1–A12). **Pezzo 1 (pulizia):** piano `docs/piani/13-1-pulizia.md` approvato il 14/12/2026 (decisioni P1–P7), su `feature/adattamento-1-pulizia` (spostato sopra `feature/adattamento-django` perché la PR #20 era ancora aperta). Fatti i commit 1–7 della sezione 9 (ultimo `d239471`, **348 test verdi**, migrazioni applicate al database di sviluppo, verifiche nella sezione 12 del piano); **prossimo passo:** prova nel browser con Claude in Chrome (sezione 7, punto 7: era scollegato), poi commit 8 con `specifiche-tecniche.md`, `CLAUDE.md`, `handoff.md` e il piano. Domanda aperta all'utente: correggere nel commit 8 anche le righe di `README.md` sulle funzioni tolte (consigliato). Il codice descritto nelle righe seguenti segue ancora i requisiti vecchi (RF/RNF) finché non viene adattato; `docs/specifiche-tecniche.md` si aggiorna insieme al codice.
- Pezzi 1–6 di `docs/specifiche-tecniche.md` (base, account e login, campi e prenotazione, cancellazioni, esiti, pagamenti, debiti e strike, notifiche e job giornaliero) realizzati e uniti in `develop`. Pezzo 7 (pannello admin e deploy) unito in `develop` con la PR #15. I piani dei pezzi sono in `docs/piani/`.
- Rifiniture dell'11/12/2026 unite in `develop` (PR #16). Abbellimento del sito (piano 8) unito in `develop` (PR #17). Privacy (piano 9) unita in `develop` (PR #18).
- Aspetto con Impeccable (lavoro 10) **chiuso senza unirlo** (D5: i nuovi requisiti fissano un altro aspetto, REQ-UI-16): ultimo commit `b850d56` su `feature/aspetto`.
- Aspetto in `static/css/site.css`, scritto a mano e senza librerie; pulsanti: normale (azione principale), `btn-secondary`, `btn-danger`.
- Con `manage.py test` le password usano l'hash veloce MD5 (`TESTING` in `config/settings.py`); il sito tiene quello predefinito.
- Produzione: `compose.prod.yaml` (db, web, caddy, scheduler) con i valori di `.env.prod`; guida in `docs/deploy.md`. Le impostazioni HTTPS si accendono solo con `DJANGO_HTTPS=true`, che c'è solo in produzione.
- Utente personalizzato `accounts.User` (login con codice tessera). Il registro delle azioni dell'admin (`audit`) è stato tolto nel pezzo 1 (D8).
- Le regole violate sollevano `common.errors.DomainError(codice)`; ogni codice ha il suo messaggio tradotto in `common/errors.py`.
- Prenotazioni create solo con `bookings.services.booking.create_booking()` (lo stesso socio può avere più campi nello stesso orario, REQ-BOOK-06);
  `cancel_by_system()` è tolta (pezzo 1): il sistema non annulla più prenotazioni da solo; cancellazioni del tesserato e dell'admin con `bookings.services.cancellation.cancel_booking()`.
- Esiti in `bookings/services/outcomes.py`, debiti, saldi e rimborsi in `payments.py`, strike e sblocco in `sanctions.py`.
  Debito e rimborsi si calcolano sempre dai movimenti validi, mai salvati a parte. Dopo ogni nuovo strike si chiama
  `block_if_second_strike(actor, member_id, new_strike)`: blocca l'account senza annullare le prenotazioni (REQ-PEN-04);
  `new_strike` (lo strike appena creato, o `None`) serve all'avviso del primo strike.
- Notifiche create solo con `notifications.services.notify()`, dentro la transazione del servizio che le causa;
  si salvano tipo e dati, il testo lo scrive `notifications/texts.py` nella lingua di chi legge.
- I test di concorrenza usano `TransactionTestCase` con `serialized_rollback = True`, altrimenti spariscono i campi creati dalla migrazione di dati.
- Stack concordato: Django + PostgreSQL, template lato server (HTMX solo per il calendario), Docker per sviluppo e deploy (D1 rivista). Nessuna CI remota (D21).
- Le versioni delle librerie si fissano in `requirements.txt`, verificandole sulla documentazione ufficiale.

## Lingua
- Rispondere in italiano. I documenti in `docs/` sono in italiano.
- Codice in inglese: nomi di classi, funzioni, variabili e commenti.
- Ogni testo dell'interfaccia passa da gettext: italiano predefinito, inglese (RNF-02).

## Metodo: Ask → Plan → Execute → Verifica e commit
1. Ask: leggere i file e i requisiti coinvolti senza modificarli; separare i fatti dalle assunzioni da verificare.
2. Plan: proporre un piano breve con file, modifiche e prove; attendere l'approvazione prima di modificare.
3. Execute: applicare solo il piano concordato, con modifiche circoscritte.
4. Verifica: distinguere le prove eseguite davvero da quelle ancora da fare; non simulare risultati.
   Un risultato inatteso richiede una nuova diagnosi, non un commit.

- Una funzionalità alla volta. Non ampliare il perimetro oltre la richiesta né oltre il "Fuori perimetro" dei requisiti.
- Non inventare regole: se un requisito è ambiguo o marcato "(ipotesi)", fermarsi e chiedere.
  Le risposte vanno registrate in `docs/decisioni.md`.
- Non aggiungere dipendenze senza motivarle e concordarle.

## Regole critiche dei requisiti
- Nessuna sovrapposizione sullo stesso campo (REQ-TIME-05), massimo 3 prenotazioni attive (REQ-BOOK-05, 07) e nessuna
  doppia penalità (REQ-PEN-02), garantiti lato server e nel database anche con richieste simultanee (REQ-NFR-01):
  vincolo di esclusione PostgreSQL e transazioni, non solo controlli nell'interfaccia.
- Orari timezone-aware in Europe/Rome, con gestione corretta dell'ora legale (REQ-TIME-07).
  L'ora corrente si legge solo da `common.now()`; nei test si fissa con `common.clock.fixed_now()`. Le durate (2 ore, 24 ore, 72 ore) si calcolano sul tempo reale, non sull'orologio a muro (vedi `decisioni.md`, "Tempo reale").
- Nessun registro delle azioni dell'admin: è escluso dai requisiti (D8); l'app `audit` e `log_action()` sono già tolte (pezzo 1, commit 2). Tolti anche blocchi dei campi e `Court.is_active`, pagina dei prezzi, incassi del giorno, disattivazione degli account (pezzo 1, commit 5–7); `User.is_active` resta solo come segno dell'account reso anonimo (P2).
- I test citano l'ID del requisito che verificano (es. `test_req_book_05_...`); i test esistenti `test_rfNN_...` si rinominano quando si adatta il loro codice.
  Gli ID non si riassegnano: RF/RNF sono ritirati, i REQ-… vengono da `ASD-Richieste.md`.

## Ambiente (Windows)
- Comandi in PowerShell.
- Ambiente Python in `.venv`, creato con `py -3.13 -m venv .venv`; usare direttamente `.\.venv\Scripts\python.exe`, senza attivarlo.
- Configurazione reale in `.env`, esclusa da Git; il modello condiviso è `.env.example`, senza segreti.
- PostgreSQL di sviluppo in Docker sulla porta 5433 (la 5432 è occupata da un PostgreSQL locale).
  Host `127.0.0.1`, non `localhost`: su Windows `localhost` prova prima IPv6 e la connessione resta appesa.
- La chiave segreta non deve contenere `$`: Docker Compose legge anche `.env` e lo scambierebbe per una variabile.
- gettext (traduzioni) e `gh` (GitHub CLI) sono installati con winget; in un terminale aperto prima dell'installazione
  non sono nel PATH.
- Non modificare file di testo con `Get-Content`/`Set-Content` di Windows PowerShell 5.1: legge l'UTF-8 come ANSI e
  rovina le lettere accentate. Usare lo strumento di modifica dei file o Python.

## Git
- Branch: `main` contiene solo versioni rilasciabili; `develop` integra il lavoro;
  ogni funzionalità ha un `feature/<nome>` creato da `develop`.
- Integrazione con Pull Request su GitHub (feature → develop, develop → main). Il merge lo fa l'utente.
- Prima di ogni commit: `git status`, `git diff`, `git add` dei soli file scelti, `git diff --staged`.
- Un commit per ogni modifica verificata e spiegabile; codice, test e documentazione dello stesso risultato possono stare insieme.
- Conventional Commits, `tipo(ambito): descrizione`, con descrizione in italiano. Tipi: feat, fix, docs, test, chore.
  Esempio: `feat(prenotazioni): impedisce la sovrapposizione sullo stesso campo`.
- Commit, push e Pull Request solo su richiesta esplicita.
- Niente reset distruttivi, force push o riscrittura della storia; in caso di blocco indicare l'ultimo commit funzionante.
- Niente segreti, `.env` o `.venv/` in Git.

## Comandi
Si aggiungono qui solo dopo averli eseguiti davvero.

- Dipendenze: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`, poi `.\.venv\Scripts\python.exe -m pip check`.
- Database: `docker compose up -d db`; `docker compose ps` deve mostrare `db` "healthy".
  Se Docker Desktop è spento, i test si fermano con "connection timeout expired".
- Migrazioni: `.\.venv\Scripts\python.exe manage.py migrate`.
- Test: `.\.venv\Scripts\python.exe manage.py test --noinput` (circa 20 secondi con l'hash veloce dei test)
  (`--noinput` elimina senza chiedere un database di test rimasto da un'esecuzione interrotta; senza, Django chiede conferma).
- Controlli: `.\.venv\Scripts\python.exe manage.py check` e `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run`.
- Promemoria della tessera: `.\.venv\Scripts\python.exe manage.py send_card_reminders` (stampa quanti ne ha creati; rieseguito non crea doppioni).
- Pulizia dei dati vecchi (RNF-06): `.\.venv\Scripts\python.exe manage.py purge_old_data` (stampa quante righe ha tolto per tipo; rieseguito non toglie altro). Tempi in `accounts/privacy.py`.
- Traduzioni: `.\.venv\Scripts\python.exe manage.py makemessages -l en --ignore=.venv`, tradurre `locale/en/LC_MESSAGES/django.po`,
  poi `.\.venv\Scripts\python.exe manage.py compilemessages --ignore=.venv`.
- Stack di produzione sul PC (serve `.env.prod` con `SITE_DOMAIN=localhost`, `PRIVACY_OWNER` e `PRIVACY_CONTACT`, escluso da Git): `docker compose -f compose.prod.yaml --env-file .env.prod up -d --build`, poi `... ps`, `... logs web scheduler`, `... exec web python manage.py check --deploy` (attesi solo gli avvisi W005 e W021); `curl.exe -I http://localhost/login/` (308 verso https) e `curl.exe -k -I https://localhost/login/` (200 con HSTS). Si ferma con `docker compose -f compose.prod.yaml --env-file .env.prod down`, **mai** con `-v` (cancellerebbe i volumi). Usa le porte 80 e 443 del PC.
