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
3. Mettersi sul branch giusto e aggiornarlo:
   ```powershell
   git switch feature/cancellazioni
   git pull
   git status                           # deve dire "working tree clean"
   ```
   Se nel frattempo la PR del pezzo 4 è stata unita: `git switch develop`, `git pull`, e da lì si crea il branch del lavoro successivo.
4. Preparare database e traduzioni (non fa danni ripeterlo):
   ```powershell
   .\.venv\Scripts\python.exe manage.py migrate
   .\.venv\Scripts\python.exe manage.py compilemessages --ignore=.venv
   ```
5. Accendere il sito e aprire **http://127.0.0.1:8000/** (si ferma con `Ctrl+C`):
   ```powershell
   .\.venv\Scripts\python.exe manage.py runserver
   ```

**Utenti nel database di sviluppo** (09/12/2026): admin `DIEGO` e tesserati di prova `T001` (Mario Prova) e `T002` (Luca Prova), con password di prova generate per la prova nel browser del pezzo 4 (non salvate nel progetto). Per sceglierne una propria: `.\.venv\Scripts\python.exe manage.py changepassword DIEGO` (lo stesso per `T001` e `T002`).

**Attenzione:** il 09/12/2026 Docker ha ricreato da zero il volume del database (`prenotazioni_campi_pgdata`) e i dati di prova di ottobre sono andati persi. Se succede di nuovo: `migrate`, poi ricreare l'admin con `create_admin` da un terminale dell'utente.

## Dove siamo

| Pezzo (specifiche, sezione 7) | Stato | Piano |
| --- | --- | --- |
| 1. Base del progetto | Unito in `develop` (PR #6), CI verde | `piani/01-base-progetto.md` |
| 2. Account e login | Unito in `develop` (PR #7), CI verde | `piani/02-account-login.md` |
| 3. Campi e prenotazione | Unito in `develop` (PR #9), CI verde, provato nel browser | `piani/03-campi-prenotazione.md` |
| 4. Cancellazioni | **Realizzato** su `feature/cancellazioni`, PR verso `develop` in attesa di merge; provato nel browser | `piani/04-cancellazioni.md` |
| 5. Esiti, pagamenti, debiti e strike | – | – |
| 6. Notifiche e job giornaliero | – | – |
| 7. Pannello admin e deploy | – | – |

Commit del pezzo 3, dal più vecchio: `3673af4` (piano), `46082b7` (campi), `9578afb` (prenotazione e vincoli), `c4208f6` (prezzi, blocchi, disattivazione), `7517e7a` (concorrenza), `513788e` (pagine e traduzioni), `bf7e403` e successivi (documenti).

Verifiche del pezzo 3 (28/10/2026, sul PC): 194 test superati, `check` e `makemigrations --check` senza problemi, migrazioni applicate al database di sviluppo, server vero acceso. Dettagli: `piani/03-campi-prenotazione.md`, sezione 12.

Prova nel browser (09/12/2026, fatta da Claude con Claude in Chrome): tutti i controlli del passo 8 superati. Esito e 3 piccole osservazioni in `piani/03-campi-prenotazione.md`, sezione 12.

In `develop` ci sono anche README e licenza MIT (PR #8, 18/11/2026).

Verifiche del pezzo 4 (09/12/2026, sul PC): 224 test superati, `check` e `makemigrations --check` senza problemi, migrazione applicata al database di sviluppo, prova nel browser con Claude in Chrome superata. Dettagli e note: `piani/04-cancellazioni.md`, sezioni 11 e 12. Le scelte del piano le ha prese Claude su delega (sezione 3, e `decisioni.md`): si possono rivedere.

## Prossimi passi

1. Merge della PR del pezzo 4 (lo fa l'utente), poi `git switch develop`, `git pull`.
2. Pezzo 5 (esiti, pagamenti, debiti e strike) su un nuovo `feature/...` da `develop`, compresi addebito e strike alla cancellazione dell'admin nelle ultime 2 ore: si aggiungono in `cancel_booking` e nella pagina di dettaglio della prenotazione.
3. Decidere se e quando correggere le osservazioni 2 e 3 della prova nel browser del pezzo 3 (piano 3, sezione 12); la 1 è risolta dal pezzo 4.
4. Decidere se accorciare i test con un hash veloce delle password solo per i test (vedi "Ambiente").
5. Più avanti, con un piano dedicato: **abbellimento del sito** (vedi "Punti aperti").

## Cose da ricordare per i prossimi pezzi

- **Notifiche (pezzo 6).** Vanno aggiunte nei servizi già scritti: `create_booking` quando agisce l'admin, `cancel_booking` quando cancella l'admin, `cancel_by_system` (blocco del campo, disattivazione, e dal pezzo 5 blocco dell'account).
- **Rimborsi (pezzo 5).** `cancel_by_system` non crea movimenti: il rimborso da restituire si ricava dai movimenti, come dicono le specifiche.
- **Pezzo 5.** `outcome_by` e `outcome_at` non esistono ancora. La pagina di dettaglio della prenotazione per l'admin è `bookings/templates/bookings/staff/booking_detail.html`: lì vanno esiti, scelte di addebito e strike, debito in evidenza (RF-53). `cancel_booking` decide già `cancelled` o `admin_cancelled`.
- **Errori.** Nuovi codici in `common/errors.py` (`MESSAGES`), con traduzione; `too_late_to_cancel` e `invalid_transition` ci sono; `outcome_too_early` arriva con il pezzo 5.
- **Ora corrente.** Solo da `common.now()`; nei test `common.clock.fixed_now()`. I campi `created_at` usano `default=common.clock.now`, mai `auto_now_add`.
- **Registro azioni.** Ogni azione dell'admin chiama `audit.services.log_action()` nella stessa transazione.
- **Ordine dei blocchi delle righe.** Utente → campo → prenotazione, in ogni nuovo servizio.
- **Prove di concorrenza.** `TransactionTestCase` con `serialized_rollback = True`. Fare sempre la controprova: togliendo il blocco delle righe il test deve fallire, altrimenti non prova niente.

## Punti aperti

Elenco completo e aggiornato: `decisioni.md`, sezione "Ipotesi aperte".

- **Nel piano del pezzo 5:** cosa succede se l'admin corregge un esito su cui è già stato registrato un saldo.
- **Prima della produzione:** per quanto tempo si conservano i dati (RNF-06).
- **Grafica.** L'aspetto attuale (`static/css/site.css`) è provvisorio: l'utente vuole rifarlo più avanti ("abbellimento del sito"), con un piano dedicato. Fino ad allora le pagine nuove usano lo stesso stile semplice.
- **Lezioni del corso.** In cartella c'è solo `LLM_Lez_3.pdf`. Quando arriva la lezione 4 (Docker e Superpowers), leggerla e proporre gli aggiornamenti a `CLAUDE.md`.

## Ambiente: cose che hanno fatto perdere tempo

- **Docker Desktop spento:** i test si fermano con "connection timeout expired", e `docker compose` dice "failed to connect to the docker API". Avviare Docker Desktop, poi `docker compose up -d db`.
- **Host del database:** `127.0.0.1`, non `localhost` (su Windows `localhost` prova prima IPv6 e resta appeso).
- **Chiave segreta senza `$`:** Docker Compose legge anche `.env`.
- **gettext e `gh`:** in un terminale aperto prima dell'installazione non sono nel PATH.
- **Push dei workflow:** `gh` ha il permesso `workflow`; senza, GitHub rifiuta il push di `.github/workflows/`.
- **Test lenti:** dal pezzo 3 la suite completa dura circa 6 minuti (194 test), quasi tutti spesi nell'hash delle password degli utenti creati nei test. Si può accorciare con un hash veloce solo per i test.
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
