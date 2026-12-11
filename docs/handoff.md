# Passaggio di consegne

11/12/2026 · da aggiornare alla fine di ogni sessione

Punto di partenza per chi riprende il lavoro (una persona o una nuova sessione di Claude Code). Le regole di lavoro sono in `CLAUDE.md`; requisiti, specifiche e decisioni sono in `docs/`.

Per ripartire con Claude Code basta scrivere: *"guarda docs/handoff.md e continua"*.

## Per ripartire (PowerShell, nella cartella del progetto)

1. Avviare **Docker Desktop** dal menu Start e aspettare che sia pronto.
2. Accendere il database e controllare che sia pronto:
   ```powershell
   docker compose up -d db
   docker compose ps                    # "db" deve essere "healthy"
   ```
3. Mettersi su `develop` aggiornato (dopo il merge della PR del pezzo 7) e creare da lì il branch del lavoro successivo:
   ```powershell
   git switch develop
   git pull
   git status                           # deve dire "working tree clean"
   git switch -c feature/<nome>
   ```
4. Preparare database e traduzioni (non fa danni ripeterlo):
   ```powershell
   .\.venv\Scripts\python.exe manage.py migrate
   .\.venv\Scripts\python.exe manage.py compilemessages --ignore=.venv
   ```
5. Accendere il sito e aprire **http://127.0.0.1:8000/** (si ferma con `Ctrl+C`):
   ```powershell
   .\.venv\Scripts\python.exe manage.py runserver
   ```

**Utenti nel database di sviluppo** (09/12/2026): admin `DIEGO` e tesserati di prova `T001` (Mario Prova) e `T002` (Luca Prova), con password di prova generate di nuovo per la prova nel browser del pezzo 7 (non salvate nel progetto). Per sceglierne una propria: `.\.venv\Scripts\python.exe manage.py changepassword DIEGO` (lo stesso per `T001` e `T002`).

**Attenzione:** il 09/12/2026 Docker ha ricreato da zero il volume del database (`prenotazioni_campi_pgdata`) e i dati di prova di ottobre sono andati persi. Se succede di nuovo: `migrate`, poi ricreare l'admin con `create_admin` da un terminale dell'utente.

## Dove siamo

| Pezzo (specifiche, sezione 7) | Stato | Piano |
| --- | --- | --- |
| 1. Base del progetto | Unito in `develop` (PR #6), CI verde | `piani/01-base-progetto.md` |
| 2. Account e login | Unito in `develop` (PR #7), CI verde | `piani/02-account-login.md` |
| 3. Campi e prenotazione | Unito in `develop` (PR #9), CI verde, provato nel browser | `piani/03-campi-prenotazione.md` |
| 4. Cancellazioni | Unito in `develop` (PR #10), CI verde, provato nel browser | `piani/04-cancellazioni.md` |
| 5. Esiti, pagamenti, debiti e strike | Unito in `develop` (PR #11), CI verde, provato nel browser | `piani/05-esiti-pagamenti.md` |
| 6. Notifiche e job giornaliero | Unito in `develop` (PR #13), CI verde, provato nel browser | `piani/06-notifiche.md` |
| 7. Pannello admin e deploy | **Fatto** su `feature/pannello-admin`, provato sul PC e nel browser; **non ancora pushato**, PR verso `develop` da aprire | `piani/07-pannello-admin.md` |
| Rifiniture (lavoro notturno dell'11/12/2026) | **Fatto** su `feature/rifiniture`, creato da `feature/pannello-admin`; **non pushato**. Da unire dopo il pezzo 7 | `../PROGRESS.md` |

Rifiniture, 3 commit dal più vecchio: `ec2d9e6` (hash veloce delle password solo nei test: la suite passa da circa 400 a circa 20 secondi), `2d57a95` (errore 500 con `?date=0001-01-01` o `?date=9999-12-31` nel calendario dell'admin e negli incassi), `a097c93` (il messaggio del blocco del campo dice quante prenotazioni ha annullato), poi i documenti. Scelte prese da Claude da solo, in `decisioni.md` con la data 2026-12-11: si possono rivedere. Verifiche: 364 test superati, `check` e `makemigrations --check` senza problemi, traduzioni senza voci vuote o "fuzzy". **Non provate nel browser.**

Commit del pezzo 3, dal più vecchio: `3673af4` (piano), `46082b7` (campi), `9578afb` (prenotazione e vincoli), `c4208f6` (prezzi, blocchi, disattivazione), `7517e7a` (concorrenza), `513788e` (pagine e traduzioni), `bf7e403` e successivi (documenti).

Verifiche del pezzo 3 (28/10/2026, sul PC): 194 test superati, `check` e `makemigrations --check` senza problemi, migrazioni applicate al database di sviluppo, server vero acceso. Dettagli: `piani/03-campi-prenotazione.md`, sezione 12.

Prova nel browser (09/12/2026, fatta da Claude con Claude in Chrome): tutti i controlli del passo 8 superati. Esito e 3 piccole osservazioni in `piani/03-campi-prenotazione.md`, sezione 12.

In `develop` ci sono anche README e licenza MIT (PR #8, 18/11/2026).

Commit del pezzo 7, dal più vecchio: `5f7e314` (piano), `652fb47` (da chiudere), `50d4102` (note), `b4cd96b` (debiti e rimborsi), `1f4d267` (incassi), `f1f8c15` (impostazioni di produzione, log, pagine d'errore), `16a90db` (Dockerfile, compose, Caddy, scheduler), poi i documenti.

Verifiche del pezzo 7 (09/12/2026, sul PC): 358 test superati; `check` e `makemigrations --check` senza problemi; nessuna migrazione nuova; stack di produzione provato con `SITE_DOMAIN=localhost` (redirect a HTTPS, HSTS, cookie sicuri, CSS con impronta, migrazioni all'avvio, scheduler, `check --deploy` con i soli avvisi voluti); prova nel browser con Claude in Chrome superata sul server di sviluppo. Su `https://localhost` Chrome mostra l'avviso del certificato: Claude non l'ha scavalcato, la pagina è verificata con `curl`. Dettagli: `piani/07-pannello-admin.md`, sezioni 11 e 12. Nel database di sviluppo ora T002 ha 2 debiti (€ 20,00) e T001 nessuno; ci sono saldi, rimborsi e pagamenti del 09/12/2026.

Verifiche del pezzo 6 (09/12/2026, sul PC): 333 test superati; `check` e `makemigrations --check` senza problemi; migrazione `notifications.0001_initial` applicata al database di sviluppo; `send_card_reminders` lanciato due volte (1 promemoria, poi 0); prova nel browser con Claude in Chrome superata. Dettagli e note: `piani/06-notifiche.md`, sezioni 11 e 12. La PR #13 conteneva anche `docs/stato-pezzo-5`, quindi la PR #12 risulta unita insieme a lei.

Verifiche del pezzo 5 (09/12/2026, sul PC): 284 test superati; `check` e `makemigrations --check` senza problemi; migrazione applicata al database di sviluppo; prova nel browser con Claude in Chrome superata. Dettagli e note: `piani/05-esiti-pagamenti.md`, sezioni 11 e 12. Nel database di sviluppo ora ci sono prenotazioni di prova di T001 e T002 con esiti, debiti (T001 € 60,00, T002 € 10,00) e strike.

Verifiche del pezzo 4 (09/12/2026, sul PC): 224 test superati, `check` e `makemigrations --check` senza problemi, migrazione applicata al database di sviluppo, prova nel browser con Claude in Chrome superata. Dettagli e note: `piani/04-cancellazioni.md`, sezioni 11 e 12. Le scelte del piano le ha prese Claude su delega (sezione 3, e `decisioni.md`): si possono rivedere.

## Prossimi passi

1. **Chiudere il pezzo 7.** Quando l'utente lo chiede: push di `feature/pannello-admin` e PR verso `develop` (con `gh`, collegato a `diegorosiglioni`); controllare che la CI sia verde. Il merge lo fa l'utente. La PR #14 (`docs/stato-pezzo-6`) è ancora aperta, ma il suo contenuto è già in questo branch: con il merge risulterà unita anche lei.
   Poi, dopo il merge, le **rifiniture**: rivedere le 3 scelte del 2026-12-11 in `decisioni.md`, push di `feature/rifiniture` e PR verso `develop` (conterrà solo i 4 commit nuovi). Facoltativo: provare nel browser il messaggio del blocco del campo.
2. **Prove dell'utente sullo stack di produzione** (facoltative sul PC): aprire `https://localhost` accettando l'avviso del certificato, e provare Firefox, Edge e Safari prima della messa online (RNF-01). Comandi in `CLAUDE.md` e `docs/deploy.md`; serve il file `.env.prod` (già creato sul PC, escluso da Git).
3. **Messa online** quando c'è un server (VPS) con un nome di dominio, seguendo `docs/deploy.md`, dopo la lista "Prima di aprire il sito al pubblico" (conservazione dei dati e informativa privacy, RNF-06).
4. Osservazione 3 della prova nel browser del pezzo 3 (etichette dei campi data e ora del blocco): resta per l'abbellimento del sito. La 1 è risolta dal pezzo 4, la 2 dalle rifiniture.
5. Più avanti, con un piano dedicato: **abbellimento del sito** (vedi "Punti aperti"), anche per la piccola osservazione sulla pagina degli incassi (piano 7, sezione 11).

**Da leggere per ripartire:** per la PR, `piani/07-pannello-admin.md`, sezioni 10–12. Per un lavoro nuovo, `CLAUDE.md`, questo file e il piano del pezzo che si tocca.

## Cose da ricordare per i prossimi pezzi

- **Notifiche.** Si creano solo con `notifications.services.notify(user, kind, **params)` dentro la transazione del servizio; un tipo nuovo va aggiunto a `Notification.Kind` e a `notifications/texts.py`, con traduzione. Dopo un nuovo strike si passa lo strike a `block_if_second_strike(actor, member_id, new_strike)`.
- **Scheduler.** `docker/scheduler.sh` lancia `send_card_reminders` subito e poi ogni ora (il comando non crea doppioni).
- **Pannello admin.** `bookings/services/payments.py`: `all_open_debts()`, `all_refunds_due()`, `daily_takings(day)`, tutti dai movimenti validi; `bookings/services/outcomes.py`: `bookings_to_close()`, `to_close_count()` (il contatore del menu viene da `bookings.context_processors.to_close`).
- **Produzione.** Le impostazioni HTTPS dipendono da `DJANGO_HTTPS`, che c'è solo in `compose.prod.yaml`: i test e il PC girano senza. Con `DJANGO_HTTPS=true` i file statici hanno l'impronta nel nome e serve `collectstatic`. Le pagine d'errore sono `templates/403.html`, `404.html`, `500.html` (la 500 non usa `base.html`).
- **Errori.** Nuovi codici in `common/errors.py` (`MESSAGES`), con traduzione.
- **Ora corrente.** Solo da `common.now()`; nei test `common.clock.fixed_now()`. I campi `created_at` usano `default=common.clock.now`, mai `auto_now_add`.
- **Registro azioni.** Ogni azione dell'admin chiama `audit.services.log_action()` nella stessa transazione.
- **Ordine dei blocchi delle righe.** Utente → campo → prenotazione, in ogni nuovo servizio.
- **Prove di concorrenza.** `TransactionTestCase` con `serialized_rollback = True`. Fare sempre la controprova: togliendo il blocco delle righe il test deve fallire, altrimenti non prova niente.

## Punti aperti

Elenco completo e aggiornato: `decisioni.md`, sezione "Ipotesi aperte".

- **Prima della produzione:** per quanto tempo si conservano i dati (RNF-06).
- **Grafica.** L'aspetto attuale (`static/css/site.css`) è provvisorio: l'utente vuole rifarlo più avanti ("abbellimento del sito"), con un piano dedicato. Fino ad allora le pagine nuove usano lo stesso stile semplice.
- **Lezioni del corso.** In cartella c'è solo `LLM_Lez_3.pdf`. Quando arriva la lezione 4 (Docker e Superpowers), leggerla e proporre gli aggiornamenti a `CLAUDE.md`.

## Ambiente: cose che hanno fatto perdere tempo

- **Docker Desktop spento:** i test si fermano con "connection timeout expired", e `docker compose` dice "failed to connect to the docker API". Avviare Docker Desktop, poi `docker compose up -d db`.
- **Host del database:** `127.0.0.1`, non `localhost` (su Windows `localhost` prova prima IPv6 e resta appeso).
- **Chiave segreta senza `$`:** Docker Compose legge anche `.env`.
- **gettext e `gh`:** in un terminale aperto prima dell'installazione non sono nel PATH.
- **Account GitHub:** in Chrome (Claude in Chrome) GitHub è collegato a `diegogott`, che non può fare il merge; `gh` sul PC è collegato a `diegorosiglioni`, il proprietario. Le PR #10 e #11 le ha unite Claude con `gh pr merge --merge`, su richiesta dell'utente; la #13 l'ha unita l'utente.
- **Push dei workflow:** `gh` ha il permesso `workflow`; senza, GitHub rifiuta il push di `.github/workflows/`.
- **File con lettere accentate:** non modificarli con `Get-Content`/`Set-Content` di Windows PowerShell 5.1, che li legge come ANSI e rovina gli accenti.
- **Test lenti (risolto nelle rifiniture):** fino al pezzo 7 la suite completa durava circa 6–7 minuti, quasi tutti spesi nell'hash delle password degli utenti creati nei test. Con `feature/rifiniture` i test usano un hash veloce e la suite dura circa 20 secondi; il sito tiene l'hash lento.
- **Traduzioni "fuzzy":** `makemessages` propone traduzioni prese da testi simili, spesso sbagliate, marcate `#, fuzzy`. Vanno riscritte tutte e la marcatura tolta, altrimenti non vengono usate.
- **Stack di produzione sul PC:** usa le porte 80 e 443; si ferma con `down`, mai con `down -v` (cancellerebbe i volumi). Chrome segnala il certificato di `https://localhost` come non attendibile: è normale per la prova.
- **gunicorn 26:** senza `--no-control-socket` stampa un errore all'avvio, perché l'utente del contenitore non ha una cartella home.
- **`create_admin`:** chiede la password in modo interattivo, quindi va lanciato da un terminale dell'utente. Per una nuova password dell'admin: `changepassword DIEGO`, con il codice in maiuscolo.

## Comandi principali

Elenco completo in `CLAUDE.md`, sezione "Comandi".

```powershell
docker compose up -d db
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py test --noinput
.\.venv\Scripts\python.exe manage.py runserver
```
