# Passaggio di consegne

14/12/2026 · da aggiornare alla fine di ogni sessione

**Novità del 14/12/2026.** I requisiti sono cambiati: `ASD-Richieste.md` (radice del progetto) è la versione definitiva e `requisiti-prenotazione-campi.md` è stato riscritto da lì (lavoro 11, PR #19 unita). **Si tiene Django** (D1 rivista): il codice esistente si adatta ai nuovi requisiti un pezzo alla volta. La riscrittura in FastAPI e Angular è stata iniziata e abbandonata lo stesso giorno, senza commit (`decisioni.md`, "Riscrittura abbandonata").

Punto di partenza per chi riprende il lavoro (una persona o una nuova sessione di Claude Code). Le regole di lavoro sono in `CLAUDE.md`; requisiti, specifiche e decisioni sono in `docs/`.

Per ripartire con Claude Code basta scrivere: *"guarda docs/handoff.md e continua"*.

## Per ripartire (PowerShell, nella cartella del progetto)

1. Avviare **Docker Desktop** dal menu Start e aspettare che sia pronto.
2. Accendere il database e controllare che sia pronto:
   ```powershell
   docker compose up -d db
   docker compose ps                    # "db" deve essere "healthy"
   ```
3. Mettersi su `develop` aggiornato e creare da lì il branch del lavoro successivo (per il lavoro in corso basta `git switch feature/adattamento-1-pulizia`):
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
| 7. Pannello admin e deploy | Unito in `develop` (PR #15), CI verde, provato sul PC e nel browser | `piani/07-pannello-admin.md` |
| Rifiniture (lavoro notturno dell'11/12/2026) | Unito in `develop` (PR #16), CI verde | `../PROGRESS.md` |
| 8. Abbellimento del sito | Unito in `develop` (PR #17), CI verde, provato nel browser | `piani/08-abbellimento.md` |
| 9. Privacy (RNF-06) | Unito in `develop` (PR #18), provato nel browser | `piani/09-privacy.md` |
| 10. Aspetto con Impeccable | **Chiuso senza unirlo** (D5 del lavoro 11): ultimo commit `b850d56` su `feature/aspetto` (passi 0–5 e prime correzioni del passo 6, 440 test superati il 14/12/2026). I nuovi requisiti fissano un altro aspetto (REQ-UI-16) | `piani/10-aspetto*.md` su `feature/aspetto` |
| 11. Allineamento dei requisiti | Unito in `develop` (PR #19, 14/12/2026): requisiti riscritti con gli ID REQ, decisioni D1–D28 | `piani/11-allineamento-requisiti.md` |
| 12. Riscrittura in FastAPI e Angular | **Abbandonata** il 14/12/2026 (D1 rivista): piano generale unito con la PR #19 e segnato come superato; pezzo 1 iniziato e scartato senza commit | `piani/12-riscrittura.md`, `piani/12-1-base.md` |
| 13. Adattamento di Django ai requisiti REQ | **Piano generale approvato** il 14/12/2026 su `feature/adattamento-django` (19 pezzi, decisioni A1–A12 scelte da Claude su delega: "fai quello che è più corretto"); piano in un commit (`f4e9228`), PR #20 verso `develop` aperta. **Pezzo 1 (pulizia): quasi finito** su `feature/adattamento-1-pulizia`: fatti i commit 1–7 (ultimo `d239471`, 348 test verdi, migrazioni applicate al database di sviluppo); mancano la prova nel browser e il commit 8 | `piani/13-adattamento.md`, `piani/13-1-pulizia.md` |

Rifiniture, 3 commit dal più vecchio: `ec2d9e6` (hash veloce delle password solo nei test: la suite passa da circa 400 a circa 20 secondi), `2d57a95` (errore 500 con `?date=0001-01-01` o `?date=9999-12-31` nel calendario dell'admin e negli incassi), `a097c93` (il messaggio del blocco del campo dice quante prenotazioni ha annullato), poi i documenti. Scelte prese da Claude da solo, in `decisioni.md` con la data 2026-12-11, approvate dall'utente il 12/12/2026. Verifiche: 364 test superati, `check` e `makemigrations --check` senza problemi, traduzioni senza voci vuote o "fuzzy". **Non provate nel browser.**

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

1. **Pulizia fatta dall'utente il 14/12/2026:** cancellate le cartelle `backend/` e `frontend/` del lavoro scartato e `.github/workflows/tests.yml` (D21); badge e riferimenti alla CI tolti dal `README.md`. Facoltativo: togliere le immagini Docker `prenotazioni_campi-backend` e `prenotazioni_campi-web` (`docker image rm ...`).
2. **Piano generale dell'adattamento** (`piani/13-adattamento.md`, decisioni A1–A12): in un commit, **PR #20 ancora aperta** il 14/12/2026 (il merge lo fa l'utente).
3. **Pezzo 1 – Pulizia: quasi finito.** Piano approvato (`piani/13-1-pulizia.md`, decisioni P1–P7 in `decisioni.md`). Branch `feature/adattamento-1-pulizia`, sopra `feature/adattamento-django` (commit `f4e9228`) perché la PR #20 era aperta (**ancora aperta** a fine sessione, verificato con `gh pr view 20`), senza branch remoto collegato. **Fatti** (14/12/2026), dal più vecchio:
   - `a5f6d2d` piano · `3eb132d` registro azioni tolto · `bd18901` stesso socio su due campi nello stesso orario (REQ-BOOK-06) · `64957b0` il 2° strike blocca senza annullare (REQ-PEN-04) · `c5ccffb` via blocchi, campo attivo e pagina dei prezzi · `60ee55b` via disattivazione e riattivazione (e `cancel_by_system()`) · `d239471` via incassi del giorno.
   - Verifiche della sezione 7 eseguite e scritte nella **sezione 12 del piano**: **348 test verdi** (403 − 55, come previsto), `check` e `makemigrations --check` puliti, le 3 migrazioni (`accounts.0003`, `bookings.0004`, `courts.0003`) applicate al database di sviluppo, ricerca nel codice pulita, traduzioni senza voci vuote o "fuzzy". Note e piccoli scostamenti nella sezione 11.
   - **Da fare:**
     1. **Prova nel browser con Claude in Chrome** (sezione 7, punto 7): l'estensione era scollegata. Fatti solo controlli via HTTP (superati); manca soprattutto la prenotazione dei due campi da tennis alla stessa ora con lo stesso socio (T001 ha 0 prenotazioni attive). Scrivere l'esito nella sezione 12 del piano, punto 7.
     2. **Domanda aperta all'utente:** `README.md` descrive ancora le funzioni tolte (righe sulle funzioni dell'admin, "Registro azioni", "incassi", la cartella `audit/` e "prezzi e blocchi" nell'elenco delle cartelle). Non è nel piano; consigliato correggere solo quelle righe nel commit 8.
     3. **Commit 8** `docs(adattamento): aggiorna specifiche, CLAUDE.md e handoff dopo la pulizia`: aggiornare `specifiche-tecniche.md` (moduli, modello dati, servizi, errori, pagine: tolti registro, blocchi, `Court.is_active`, prezzi, incassi, disattivazione, `cancel_by_system()`, vincolo per persona) e mettere nel commit anche `CLAUDE.md`, `handoff.md` e il piano, **già aggiornati ma senza commit**.
     4. Poi, su richiesta dell'utente: push e PR verso `develop` (dopo il merge della #20, la PR conterrà solo i commit del pezzo 1).
   - **Per entrare nel sito senza cambiare password** (le password di prova non sono salvate): con il server acceso, creare una sessione con `manage.py shell -c` e `django.test.Client().force_login(User.objects.get(card_code="DIEGO"))`, leggere `client.cookies["sessionid"].value` e mettere quel cookie `sessionid` nel browser per `127.0.0.1`. Le sessioni scadono dopo 30 minuti senza attività.
4. **Dati da chiedere all'ASD** prima di aprire il sito ai soci: titolare (nome, indirizzo, email) per l'informativa, foto dei campi e logo (`decisioni.md`, "Ipotesi aperte").

**Da leggere per ripartire:** `CLAUDE.md`, questo file, `requisiti-prenotazione-campi.md` (fonte di verità), `decisioni.md` (righe del 2026-12-14 e "Decisioni superate"), `piani/11-allineamento-requisiti.md` (sezione 2: cosa cambia nel codice per argomento), poi `specifiche-tecniche.md` e il codice.

## Cose da ricordare per i prossimi pezzi

Valgono per il codice Django attuale; alcune cambieranno con l'adattamento (notifiche interne, strike e sblocco).

- **Notifiche.** Si creano solo con `notifications.services.notify(user, kind, **params)` dentro la transazione del servizio; un tipo nuovo va aggiunto a `Notification.Kind` e a `notifications/texts.py`, con traduzione. Dopo un nuovo strike si passa lo strike a `block_if_second_strike(actor, member_id, new_strike)`: blocca senza annullare le prenotazioni (REQ-PEN-04).
- **Scheduler.** `docker/scheduler.sh` lancia `send_card_reminders` e `purge_old_data` subito e poi ogni ora (nessuno dei due crea doppioni o toglie due volte).
- **Privacy.** I tempi di conservazione stanno solo in `accounts/privacy.py`: la pulizia e l'informativa li leggono da lì. Un dato personale nuovo va aggiunto all'informativa (`templates/privacy.html`) e, se serve, alla pulizia.
- **Pannello admin.** `bookings/services/payments.py`: `all_open_debts()`, `all_refunds_due()`, `daily_takings(day)`, tutti dai movimenti validi; `bookings/services/outcomes.py`: `bookings_to_close()`, `to_close_count()` (il contatore del menu viene da `bookings.context_processors.to_close`).
- **Produzione.** Le impostazioni HTTPS dipendono da `DJANGO_HTTPS`, che c'è solo in `compose.prod.yaml`: i test e il PC girano senza. Con `DJANGO_HTTPS=true` i file statici hanno l'impronta nel nome e serve `collectstatic`. Le pagine d'errore sono `templates/403.html`, `404.html`, `500.html` (la 500 non usa `base.html`).
- **Errori.** Nuovi codici in `common/errors.py` (`MESSAGES`), con traduzione.
- **Ora corrente.** Solo da `common.now()`; nei test `common.clock.fixed_now()`. I campi `created_at` usano `default=common.clock.now`, mai `auto_now_add`.
- **Funzioni tolte nel pezzo 1.** Registro azioni (`log_action()`), blocchi dei campi e `Court.is_active`, pagina dei prezzi, incassi del giorno, disattivazione degli account, `cancel_by_system()`, vincolo "una persona, un campo alla volta". Restano per P3, fino al pezzo 7, lo stato "Annullata dal sistema" e `SystemReason` (4 prenotazioni così nel database di sviluppo). `User.is_active` è falso solo per gli account resi anonimi (P2).
- **Ordine dei blocchi delle righe.** Utente → campo → prenotazione, in ogni nuovo servizio.
- **Prove di concorrenza.** `TransactionTestCase` con `serialized_rollback = True`. Fare sempre la controprova: togliendo il blocco delle righe il test deve fallire, altrimenti non prova niente.

## Punti aperti

Elenco completo e aggiornato: `decisioni.md`, sezione "Ipotesi aperte".

- **Prima della produzione:** titolare e contatto in `.env.prod`, server nell'UE e informativa riletta dal titolare (lista in `deploy.md`). Nessuna ipotesi aperta in `decisioni.md`.
- **Grafica.** Rifatta con il piano 8 (`static/css/site.css`, diviso per sezioni). Le pagine nuove usano le classi che ci sono: pulsante normale per l'azione principale, `btn-secondary` per le azioni minori, `btn-danger` per quelle che annullano o disattivano. Un logo o i colori del circolo si potranno aggiungere più avanti.
- **Lezioni del corso.** In cartella c'è solo `LLM_Lez_3.pdf`. Quando arriva la lezione 4 (Docker e Superpowers), leggerla e proporre gli aggiornamenti a `CLAUDE.md`.

## Ambiente: cose che hanno fatto perdere tempo

- **Docker Desktop spento:** si può avviare da PowerShell con `Start-Process "C:\Program Files\Docker\Docker\Docker Desktop.exe"` e aspettare che `docker info` risponda. Altrimenti i test si fermano con "connection timeout expired", e `docker compose` dice "failed to connect to the docker API". Avviare Docker Desktop, poi `docker compose up -d db`.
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
