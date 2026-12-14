# Passaggio di consegne

14/12/2026 · da aggiornare alla fine di ogni sessione

Punto di partenza per chi riprende il lavoro (una persona o una nuova sessione di Claude Code). Le regole di lavoro sono in `CLAUDE.md`; requisiti, specifiche e decisioni sono in `docs/`.

Per ripartire con Claude Code basta scrivere: *"guarda docs/handoff.md e continua"*.

## Per ripartire (PowerShell, nella cartella del progetto)

1. Avviare **Docker Desktop** dal menu Start e aspettare che sia pronto.
2. Accendere il database e controllare che sia pronto:
   ```powershell
   docker compose up -d db
   docker compose ps                    # "db" deve essere "healthy"
   ```
3. Mettersi su `develop` aggiornato e creare da lì il branch del lavoro successivo (per il lavoro in corso basta `git switch feature/aspetto`):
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

**Utenti nel database di sviluppo** (09/12/2026): admin `DIEGO` e tesserati di prova `T001` (Mario Prova) e `T002` (Luca Prova), con password di prova generate di nuovo per le prove nel browser (l'ultima per `T001` il 12/12/2026, per la revisione dell'aspetto; non salvate nel progetto). Una nuova password di prova si può impostare senza domande con `manage.py shell -c` e `set_password()`. Il 13/12/2026 Claude ha creato con i servizi del progetto dati di prova per il calendario: per il 14/12/2026 tennis 1 alle 19:00 di `T001`, calcio alle 18:15 di `T002`, la pallacanestro alle 18:00 di `T001` (poi cancellata dalla pagina per provare la cancellazione) e un blocco delle bocce dalle 18:00 alle 21:00; tennis 2 di `T002` il 13/12 alle 17:00. C'è anche un calcio di `T001` il 13/12 alle 17:15 non creato da Claude (forse dall'utente). `T001` ha quindi 3 prenotazioni attive fino al 14/12 (il massimo). Per le prove nel browser Claude crea sessioni di prova dal server (senza password) con uno script `manage.py shell` che usa `SessionStore`, e le mette nel cookie `sessionid` dalla pagina di login; per cambiare utente prima clicca "Esci". Per sceglierne una propria: `.\.venv\Scripts\python.exe manage.py changepassword DIEGO` (lo stesso per `T001` e `T002`).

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
| 10. Aspetto con Impeccable | **In corso** su `feature/aspetto` (da `develop` del 12/12/2026): fatti `PRODUCT.md`, revisione, decisioni D1–D8, piano approvato; passi 0–4 fatti (direzione "Cartelli dei campi"; fondamenta e barra; calendario; "Le mie prenotazioni"), provati nel browser e nei commit (13/12/2026, passi 2–4 in un solo commit); passo 5 fatto, provato e nel commit (13/12/2026); passo 6 **in corso**: revisione finale, critique e audit fatti, prime correzioni applicate (non nel commit), decisioni D1–D26 in attesa dell'utente | `piani/10-aspetto-revisione.md` (criticità e decisioni), `piani/10-aspetto.md` (piano), `piani/10-aspetto-revisione-finale.md` (revisione finale e decisioni D1–D26) |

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

1. **Aspetto con Impeccable** (`feature/aspetto`). Fatti i passi 0–4 del piano `piani/10-aspetto.md` (dettagli e scelte nella sezione 10, verifiche nella sezione 11). I commit 1–3 della sezione 9 del piano sono fatti. Fatto anche il **passo 5** (tutte le altre pagine nel nuovo stile; sezione 10 del piano), nel commit 4. **Passo 6 in corso** (sezione 5 del piano): fatte la revisione finale (`impeccable-finish-reviewer`), di nuovo critique (28/40, partenza 23) e audit (12/16, partenza 11); applicate 7 delle 8 correzioni della revisione finale, **non ancora nel commit**. Risultati e decisioni da prendere in `piani/10-aspetto-revisione-finale.md`: **si riparte facendo rispondere l'utente alle decisioni D1–D26 della sezione 4** ("ok" accetta le scelte consigliate), poi correzioni scelte (test prima del codice), traduzioni, prova nel browser, `DESIGN.md` con `impeccable-documenter` e documenti finali; poi i commit 5 e 6 della sezione 9 del piano, solo su richiesta. Per provare sul PC lo stack di produzione bisogna prima aggiungere `PRIVACY_OWNER` e `PRIVACY_CONTACT` a `.env.prod`; il passo 6 lo prevede facoltativo, ma ora ci sono font e JavaScript nuovi che `collectstatic` deve raccogliere.
2. **Barra in alto**: rifatta al passo 2 (una fascia scura; su due righe solo quando non c'è posto).
3. **Prove dell'utente sullo stack di produzione** (facoltative sul PC): aprire `https://localhost` accettando l'avviso del certificato. Le prove con Firefox, Edge e Safari non servono (decisione dell'utente, 12/12/2026). Comandi in `CLAUDE.md` e `docs/deploy.md`; serve il file `.env.prod` (già creato sul PC, escluso da Git).
4. **Messa online** quando c'è un server (VPS) con un nome di dominio, seguendo `docs/deploy.md`, dopo la lista "Prima di aprire il sito al pubblico" (conservazione dei dati e informativa privacy, RNF-06).

**Da leggere per ripartire:** `piani/10-aspetto-revisione-finale.md` (sezione 4: decisioni D1–D26 da far prendere all'utente; sezione 5: tutte le criticità), `piani/10-aspetto.md` (sezione 5 per il passo 6, sezioni 10 e 11 per cosa è già fatto e provato), il contratto della direzione con `.claude\skills\impeccable\scripts\impeccable.cmd surface-brief read bookings/templates/bookings/_calendar.html` (o il file in `.impeccable/surfaces/`), la bozza `.impeccable/mocks/decision/assigned.html`, `PRODUCT.md`, la sezione 4 di `piani/10-aspetto-revisione.md` solo per i punti del passo in corso, poi `static/css/site.css` (variabili dei colori in cima; sezioni per barra, pulsanti, moduli, messaggi, tabelle, calendario) e i template che il passo tocca. Prima di modificare l'interfaccia, leggere `.claude/skills/impeccable/reference/craft-floor.md` (regola di Impeccable). Per un lavoro nuovo, `CLAUDE.md`, questo file e il piano del pezzo che si tocca.

**Stato del lavoro 10 (14/12/2026):** passi 0–5 fatti, provati e nei commit su `feature/aspetto`; passo 6 in corso, con modifiche **fuori dal commit** in `static/css/site.css`, `bookings/templates/bookings/confirm.html`, `common/tests/test_layout.py` e nei documenti (questo file, `CLAUDE.md`, `piani/10-aspetto.md`, `piani/10-aspetto-revisione-finale.md` nuovo). Ultime verifiche (14/12/2026): 440 test superati, `check` e `makemigrations --check` senza problemi, traduzioni senza voci vuote o "fuzzy", prova nel browser con Claude in Chrome (dettagli nella sezione 11 del piano).
- *Passo 2 (fondamenta):* `static/css/site.css` riscritto da capo nella direzione (colori solo nelle variabili in cima, testo in `rem`, fuoco blu e bianco nella barra); caratteri Barlow e Barlow Condensed in `static/fonts/` con `OFL.txt` e `README.md` (scaricati con l'autorizzazione dell'utente da `github.com/jpt/barlow`); `templates/base.html` con "Vai al contenuto", barra su una fascia scura, menu con nome, numeri in un riquadro, blocco `scripts`; titolo della scheda in 11 pagine; `templates/500.html` nel nuovo aspetto.
- *Passo 3 (calendario):* `bookings/calendar.py` (griglia a blocchi con `rowspan`, stato "non prenotabile", ore passate raccolte per il tesserato), `bookings/views.py` (limiti e avviso della data corretta), `accounts/views.py` (`/?date=` conservato), `bookings/templates/bookings/_calendar.html`, `_day_link.html` (nuovo), `calendar.html`, `static/js/calendar.js` (nuovo), filtro `weekday_date` in `common/templatetags/dates.py` (nuovo).
- *Passo 4 (le mie prenotazioni):* `bookings/templates/bookings/_booking_table.html` e `_cancellation.html` (stato una volta, prezzo attenuato, "Cancella" con lo stesso aspetto, colonne fisse, intestazione "Azioni").
- *Test toccati:* `common/tests/test_layout.py` (nuovo contenuto), `bookings/tests/test_pages.py`, `bookings/tests/test_admin_pages.py`, `notifications/tests/test_pages.py`, `config/tests/test_locale.py`; traduzioni in `locale/en/LC_MESSAGES/django.po`.
- *Commit (sezione 9 del piano):* 1 `.gitignore`; 2 documenti (`PRODUCT.md`, revisione, piano, `decisioni.md`, `CLAUDE.md`, `handoff.md`); 3 passi 2–4 insieme, per scelta dell'utente del 13/12/2026, perché alcuni file contenevano modifiche di più passi.

## Cose da ricordare per i prossimi pezzi

- **Notifiche.** Si creano solo con `notifications.services.notify(user, kind, **params)` dentro la transazione del servizio; un tipo nuovo va aggiunto a `Notification.Kind` e a `notifications/texts.py`, con traduzione. Dopo un nuovo strike si passa lo strike a `block_if_second_strike(actor, member_id, new_strike)`.
- **Scheduler.** `docker/scheduler.sh` lancia `send_card_reminders` e `purge_old_data` subito e poi ogni ora (nessuno dei due crea doppioni o toglie due volte).
- **Privacy.** I tempi di conservazione stanno solo in `accounts/privacy.py`: la pulizia e l'informativa li leggono da lì. Un dato personale nuovo va aggiunto all'informativa (`templates/privacy.html`) e, se serve, alla pulizia.
- **Pannello admin.** `bookings/services/payments.py`: `all_open_debts()`, `all_refunds_due()`, `daily_takings(day)`, tutti dai movimenti validi; `bookings/services/outcomes.py`: `bookings_to_close()`, `to_close_count()` (il contatore del menu viene da `bookings.context_processors.to_close`).
- **Produzione.** Le impostazioni HTTPS dipendono da `DJANGO_HTTPS`, che c'è solo in `compose.prod.yaml`: i test e il PC girano senza. Con `DJANGO_HTTPS=true` i file statici hanno l'impronta nel nome e serve `collectstatic`. Le pagine d'errore sono `templates/403.html`, `404.html`, `500.html` (la 500 non usa `base.html`).
- **Errori.** Nuovi codici in `common/errors.py` (`MESSAGES`), con traduzione.
- **Ora corrente.** Solo da `common.now()`; nei test `common.clock.fixed_now()`. I campi `created_at` usano `default=common.clock.now`, mai `auto_now_add`.
- **Registro azioni.** Ogni azione dell'admin chiama `audit.services.log_action()` nella stessa transazione.
- **Ordine dei blocchi delle righe.** Utente → campo → prenotazione, in ogni nuovo servizio.
- **Prove di concorrenza.** `TransactionTestCase` con `serialized_rollback = True`. Fare sempre la controprova: togliendo il blocco delle righe il test deve fallire, altrimenti non prova niente.

## Punti aperti

Elenco completo e aggiornato: `decisioni.md`, sezione "Ipotesi aperte".

- **Prima della produzione:** titolare e contatto in `.env.prod`, server nell'UE e informativa riletta dal titolare (lista in `deploy.md`). Nessuna ipotesi aperta in `decisioni.md`.
- **Grafica.** Rifatta con il piano 8 (`static/css/site.css`, diviso per sezioni). Le pagine nuove usano le classi che ci sono: pulsante normale per l'azione principale, `btn-secondary` per le azioni minori, `btn-danger` per quelle che annullano o disattivano. Un logo o i colori del circolo si potranno aggiungere più avanti.
- **Strumenti di design** (installati dall'utente il 12/12/2026, `decisioni.md`). **Impeccable** solo in questo progetto, nella cartella `.claude/` (fuori da Git; `.claude/settings.local.json` non ci deve mai andare): si usa con `/impeccable <comando>` (per esempio `critique`, `audit`, `polish`); dopo ogni modifica a un file dell'interfaccia un controllo automatico di Impeccable segnala i difetti tipici. La scheda del prodotto che legge è `PRODUCT.md`, nella radice del progetto. Il plugin **frontend-design** è installato per l'utente. Nessuno dei due è una dipendenza del sito.
- **Lezioni del corso.** In cartella c'è solo `LLM_Lez_3.pdf`. Quando arriva la lezione 4 (Docker e Superpowers), leggerla e proporre gli aggiornamenti a `CLAUDE.md`.

## Ambiente: cose che hanno fatto perdere tempo

- **Docker Desktop spento:** i test si fermano con "connection timeout expired", e `docker compose` dice "failed to connect to the docker API". Avviare Docker Desktop, poi `docker compose up -d db`.
- **Host del database:** `127.0.0.1`, non `localhost` (su Windows `localhost` prova prima IPv6 e resta appeso).
- **Chiave segreta senza `$`:** Docker Compose legge anche `.env`.
- **gettext e `gh`:** in un terminale aperto prima dell'installazione non sono nel PATH.
- **Impeccable su Windows:** i comandi si lanciano con `.claude\skills\impeccable\scripts\impeccable.cmd <verbo>` dalla cartella del progetto. Il rilevatore (`detect`) sui template Django non legge il CSS (`{% static %}`): "0 segnalazioni" non vuol dire pagine a posto, servono le misure nel browser. La critique usa due sotto-agenti: farli lavorare uno dopo l'altro, perché condividono Chrome e il login. La pagina delle proposte (`serve-question --start`) si apre nel browser predefinito con `Start-Process <indirizzo>`; `serve-question --wait --key <chiave>` lanciato in background termina con codice 3 quando l'utente sta ancora leggendo: va rilanciato senza disturbare l'utente. Per non inviare le statistiche anonime della scelta: `$env:IMPECCABLE_NO_TELEMETRY='1'` prima del comando.
- **Claude in Chrome, dimensione della finestra:** la richiesta di 1280×800 non viene applicata; le pagine si vedono a circa 1536×826 punti.
- **Server di sviluppo e librerie dei template nuove:** dopo aver aggiunto un file in una cartella `templatetags/` il server già acceso dà `TemplateSyntaxError` ("is not a registered tag library") finché non si riavvia; i test passano lo stesso.
- **Claude in Chrome e pagine in memoria:** tornando su una pagina già vista il browser può mostrare la copia vecchia anche se il server manda quella nuova; ricaricare (`location.reload()`) prima di giudicare una modifica.
- **Righe dei file:** i file del progetto hanno gli a capo di Windows (CRLF); quelli scritti con lo strumento di scrittura di Claude escono con LF. Git li normalizza al commit (`core.autocrlf=true`), quindi non è un problema; quando si modifica un file con uno script Python conviene conservare gli a capo che ha.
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
