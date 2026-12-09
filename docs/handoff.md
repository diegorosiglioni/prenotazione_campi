# Passaggio di consegne

09/12/2026 · da aggiornare alla fine di ogni sessione

Punto di partenza per chi riprende il lavoro (una persona o una nuova sessione di Claude Code). Le regole di lavoro sono in `CLAUDE.md`; requisiti, specifiche e decisioni sono in `docs/`.

Per ripartire con Claude Code basta scrivere: *"guarda docs/handoff.md e continua"*.

## Per ripartire (PowerShell, nella cartella del progetto)

1. Avviare **Docker Desktop** dal menu Start e aspettare che sia pronto.
2. Accendere il database e controllare che sia pronto:
   ```powershell
   docker compose up -d db
   docker compose ps                    # "db" deve essere "healthy"
   ```
3. Mettersi su `develop` aggiornato e creare da lì il branch del lavoro successivo:
   ```powershell
   git switch develop
   git pull
   git status                           # deve dire "working tree clean"
   git switch -c feature/pannello-admin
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

**Utenti nel database di sviluppo** (09/12/2026): admin `DIEGO` e tesserati di prova `T001` (Mario Prova) e `T002` (Luca Prova), con password di prova generate di nuovo per la prova nel browser del pezzo 6 (non salvate nel progetto). Per sceglierne una propria: `.\.venv\Scripts\python.exe manage.py changepassword DIEGO` (lo stesso per `T001` e `T002`).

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
| 7. Pannello admin e deploy | **In corso** su `feature/pannello-admin`: piano approvato (`5f7e314`), passo 1 "da chiudere" fatto (`652fb47`) | `piani/07-pannello-admin.md` |

Commit del pezzo 3, dal più vecchio: `3673af4` (piano), `46082b7` (campi), `9578afb` (prenotazione e vincoli), `c4208f6` (prezzi, blocchi, disattivazione), `7517e7a` (concorrenza), `513788e` (pagine e traduzioni), `bf7e403` e successivi (documenti).

Verifiche del pezzo 3 (28/10/2026, sul PC): 194 test superati, `check` e `makemigrations --check` senza problemi, migrazioni applicate al database di sviluppo, server vero acceso. Dettagli: `piani/03-campi-prenotazione.md`, sezione 12.

Prova nel browser (09/12/2026, fatta da Claude con Claude in Chrome): tutti i controlli del passo 8 superati. Esito e 3 piccole osservazioni in `piani/03-campi-prenotazione.md`, sezione 12.

In `develop` ci sono anche README e licenza MIT (PR #8, 18/11/2026).

Verifiche del pezzo 6 (09/12/2026, sul PC): 333 test superati; `check` e `makemigrations --check` senza problemi; migrazione `notifications.0001_initial` applicata al database di sviluppo; `send_card_reminders` lanciato due volte (1 promemoria, poi 0); prova nel browser con Claude in Chrome superata. Dettagli e note: `piani/06-notifiche.md`, sezioni 11 e 12. La PR #13 conteneva anche `docs/stato-pezzo-5`, quindi la PR #12 risulta unita insieme a lei.

Verifiche del pezzo 5 (09/12/2026, sul PC): 284 test superati; `check` e `makemigrations --check` senza problemi; migrazione applicata al database di sviluppo; prova nel browser con Claude in Chrome superata. Dettagli e note: `piani/05-esiti-pagamenti.md`, sezioni 11 e 12. Nel database di sviluppo ora ci sono prenotazioni di prova di T001 e T002 con esiti, debiti (T001 € 60,00, T002 € 10,00) e strike.

Verifiche del pezzo 4 (09/12/2026, sul PC): 224 test superati, `check` e `makemigrations --check` senza problemi, migrazione applicata al database di sviluppo, prova nel browser con Claude in Chrome superata. Dettagli e note: `piani/04-cancellazioni.md`, sezioni 11 e 12. Le scelte del piano le ha prese Claude su delega (sezione 3, e `decisioni.md`): si possono rivedere.

## Prossimi passi

1. **Continuare il pezzo 7** su `feature/pannello-admin` (già creato, **non** ricrearlo da `develop`). Il piano è approvato: niente nuova fase Ask/Plan. Lo stato preciso è nella sezione 11 del piano:
   - passi 2 e 3 (debiti e rimborsi, incassi): i test sono scritti ma non ancora eseguiti; prima vanno visti fallire, poi il codice. Si può fare un commit per passo (commit 3 e 4 della sezione 10 del piano);
   - passo 4: impostazioni di produzione, con i test prima;
   - passo 5: provare sul PC i file del deploy già scritti (comandi nel piano e in `docs/deploy.md`); serve un `.env.prod` con `SITE_DOMAIN=localhost`;
   - passi 6 e 7: verifiche, prova nel browser, documenti (anche il `README.md`, fermo al pezzo 3).

   **Da leggere per ripartire (e basta):** `piani/07-pannello-admin.md` (tutto), `bookings/tests/test_admin_panel.py` e `bookings/tests/test_admin_pages.py`, le ultime funzioni di `bookings/services/payments.py` e `bookings/services/outcomes.py`, la fine di `bookings/views.py`, `templates/base.html`. Per il passo 4: `config/settings.py` e la sezione 5 delle specifiche. Requisiti e decisioni non servono: le scelte sono già nel piano.
2. Decidere se e quando correggere le osservazioni 2 e 3 della prova nel browser del pezzo 3 (piano 3, sezione 12); la 1 è risolta dal pezzo 4.
3. Decidere se accorciare i test con un hash veloce delle password solo per i test (vedi "Ambiente").
4. Più avanti, con un piano dedicato: **abbellimento del sito** (vedi "Punti aperti").

## Cose da ricordare per i prossimi pezzi

- **Notifiche.** Si creano solo con `notifications.services.notify(user, kind, **params)` dentro la transazione del servizio; un tipo nuovo va aggiunto a `Notification.Kind` e a `notifications/texts.py`, con traduzione. Dopo un nuovo strike si passa lo strike a `block_if_second_strike(actor, member_id, new_strike)`.
- **Scheduler (pezzo 7).** In `compose.prod.yaml` il servizio `scheduler` deve lanciare `manage.py send_card_reminders` ogni ora (il comando non crea doppioni).
- **Pannello admin (pezzo 7).** Per "Debiti e rimborsi" ci sono già `open_debts(member)` e `refunds_due(member)` in `bookings/services/payments.py`; per gli incassi del giorno si sommano i movimenti validi `payment` + `settlement` − `refund` per data italiana. La lista "da chiudere" sono le prenotazioni `booked` già finite.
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
- **Test lenti:** dal pezzo 3 la suite completa dura circa 5–6 minuti (333 test nel pezzo 6, circa 6–9 minuti), quasi tutti spesi nell'hash delle password degli utenti creati nei test. Si può accorciare con un hash veloce solo per i test.
- **Traduzioni "fuzzy":** `makemessages` propone traduzioni prese da testi simili, spesso sbagliate, marcate `#, fuzzy`. Vanno riscritte tutte e la marcatura tolta, altrimenti non vengono usate.
- **`create_admin`:** chiede la password in modo interattivo, quindi va lanciato da un terminale dell'utente. Per una nuova password dell'admin: `changepassword DIEGO`, con il codice in maiuscolo.

## Comandi principali

Elenco completo in `CLAUDE.md`, sezione "Comandi".

```powershell
docker compose up -d db
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py test --noinput
.\.venv\Scripts\python.exe manage.py runserver
```
