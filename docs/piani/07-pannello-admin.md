# Piano 7 – Pannello admin e deploy

09/12/2026 · approvato dall'utente con le proposte consigliate

Settimo e ultimo dei pezzi di `specifiche-tecniche.md` (sezione 7). Alla fine di questo pezzo:
- l'admin ha le pagine "Da chiudere" (con il contatore sempre visibile), "Debiti e rimborsi" di tutti i tesserati e "Incassi del giorno" (RF-56);
- il sito si può mettere in produzione con `compose.prod.yaml`: database, Django con gunicorn, Caddy per HTTPS e file statici, `scheduler` che lancia `send_card_reminders` ogni ora;
- le impostazioni di produzione (HTTPS, cookie sicuri, log degli errori) sono attive e provate.

Glossario minimo:
- **gunicorn**: il programma che fa girare Django in produzione, al posto di `runserver`, che serve solo per lo sviluppo.
- **Caddy**: il "portiere" davanti a Django (*reverse proxy*). Riceve le richieste dal browser, ottiene da solo il certificato HTTPS, serve i file statici (CSS, JavaScript) e passa il resto a gunicorn.
- **Volume**: una cartella gestita da Docker che sopravvive quando il contenitore viene ricreato (lì stanno i dati del database e i certificati).
- **HSTS**: un'intestazione che dice al browser "con questo sito usa sempre HTTPS".

## 1. Prerequisiti

- Branch `feature/pannello-admin`, creato da `develop`. La PR #14 (`docs/stato-pezzo-6`) era ancora aperta: il suo branch è stato unito qui con un merge normale, come nel pezzo 6, perché tocca gli stessi file (`CLAUDE.md`, `handoff.md`).
- Database di sviluppo avviato (`docker compose up -d db`).
- Docker Desktop per costruire e provare sul PC lo stack di produzione.
- Nessuna nuova dipendenza Python. Una nuova immagine Docker, `caddy`, già prevista dalle specifiche (sezione 5).

## 2. Requisiti coperti

| Requisito | Cosa si realizza qui |
| --- | --- |
| Funzioni admin, punto 4 | Lista "da chiudere" con il contatore sempre visibile |
| Funzioni admin, punto 8; RF-26, RF-48, RF-54 | Debiti aperti e rimborsi da restituire di tutti i tesserati, con saldo e rimborso dalla pagina |
| Funzioni admin, punto 11; RF-56 | Riepilogo incassi di un giorno: pagamenti, saldi, rimborsi e totale in contanti |
| RNF-03 | Gli incassi si raggruppano per data italiana, anche a mezzanotte e nei giorni del cambio dell'ora |
| RNF-05 | HTTPS obbligatorio (Caddy, redirect, HSTS), cookie di sessione e CSRF solo su HTTPS |
| RF-36 | Il servizio `scheduler` lancia il comando dei promemoria ogni ora |
| RNF-02 | Pagine d'errore (403, 404, 500) tradotte |
| Specifiche, sezione 3 "Errori" | Gli errori non previsti finiscono nel log del server |

## 3. Scelte prese

Approvate dall'utente il 09/12/2026 con la proposta consigliata di ciascuna. Le scelte 1, 4, 6 e 9 riguardano il significato dei requisiti o cosa fare in questo pezzo; le altre sono tecniche.

### Pannello admin

1. **Lista "da chiudere".** Contiene le prenotazioni `booked` già finite (fine ≤ adesso), dalla più vecchia; quelle in corso non ci sono ancora (il requisito dice "concluse"). Colonne: tesserato, campo, data, orario, prezzo.
   - **A (consigliata).** Ogni riga ha il link "Dettaglio", e l'esito si mette nella pagina della prenotazione, che esiste già. Lì l'admin vede anche il debito del tesserato (RF-53), quindi un solo posto con le regole degli esiti.
   - B. Pulsanti "Pagata", "Offerta", "No-show", "Non pagata" direttamente nella riga: più veloce al bar, ma un secondo posto da cui impostare gli esiti, con altri test.

2. **Contatore sempre visibile.** Nel menu dell'admin la voce "Da chiudere (N)", su ogni pagina, calcolata da un *context processor* come il contatore delle notifiche.
   - **A (consigliata).** Il numero si vede sempre, anche "(0)": il requisito dice "sempre visibile", e "(0)" conferma che è tutto chiuso.
   - B. Il numero compare solo se è maggiore di zero, come per le notifiche.

3. **Pannello unico.** Nessuna nuova pagina iniziale: il menu dell'admin diventa Calendario · Da chiudere (N) · Debiti e rimborsi · Incassi · Utenti · Prezzi e blocchi · Notifiche · Il mio account · Cambia password · Esci. Dopo il login l'admin resta sul calendario. (In alternativa, una pagina "Pannello" con i riepiloghi: più lavoro, nessun requisito la chiede.) **Consigliato: solo il menu.**

4. **Pagina "Debiti e rimborsi"** (`/staff/money/`). Due tabelle: "Debiti aperti" e "Rimborsi da restituire", ciascuna con il totale in fondo. Una riga per prenotazione: tesserato (link alla sua pagina), campo, data e ora, stato, importo. Ordine: cognome e nome, poi data. Ci sono tutti i tesserati, anche quelli bloccati o disattivati: il debito resta (RF-40).
   - **A (consigliata).** In ogni riga c'è il pulsante "Registra saldo" o "Registra rimborso", oltre al link "Dettaglio". Il pulsante chiama i servizi che esistono già e torna alla stessa pagina con il messaggio. Come nel pezzo 5, nessuna finestra di conferma; un secondo invio mostra "nessun debito da saldare" (`no_debt_to_settle`) o "nessun rimborso" (`no_refund_due`). Le specifiche chiedono la registrazione da questa pagina (sezione 4).
   - B. Solo il link "Dettaglio": saldo e rimborso restano nella pagina della prenotazione.

5. **Pagina "Incassi del giorno"** (`/staff/takings/`). Senza parametri mostra oggi (data italiana); con `?date=aaaa-mm-gg` un altro giorno, passato o futuro; una data non valida torna a oggi. Link "giorno prima" e "giorno dopo" e un campo data. Righe: ora, tipo (pagamento, saldo, rimborso), tesserato, prenotazione (campo, data e ora, link al dettaglio), importo; i rimborsi con il segno meno. In fondo i totali di pagamenti, saldi e rimborsi e il **totale in contanti** = pagamenti + saldi − rimborsi. Gli addebiti non ci sono: non sono contanti. Il giorno è quello della registrazione del movimento (`created_at`), in ora italiana (RNF-03).

6. **Movimenti annullati negli incassi.** Una correzione dell'esito (per esempio Pagata → No-show, il giorno dopo) annulla il pagamento, che quindi sparisce dagli incassi del giorno in cui era stato registrato.
   - **A (consigliata).** Contano e si vedono solo i movimenti validi, come dicono le specifiche (sezione 2): un pagamento annullato era un errore, i contanti non sono entrati.
   - B. I movimenti annullati si vedono in grigio con "annullato il gg/mm/aaaa", ma non contano nel totale. Utile se al bar si confronta la cassa di un giorno già chiuso; è in più rispetto al requisito.

7. **Servizi e registro azioni.** I calcoli vanno nei servizi, non nelle view:
   - `bookings/services/outcomes.py`: `bookings_to_close()` e `to_close_count()`;
   - `bookings/services/payments.py`: `all_open_debts()`, `all_refunds_due()` e `daily_takings(day)`, sempre dai movimenti validi. Il raggruppamento per prenotazione già usato da `open_debts(member)` diventa una funzione comune, così le regole di debito e rimborso restano scritte una volta sola.

   Nessuna nuova riga del registro azioni: le tre pagine leggono soltanto, e saldo e rimborso scrivono già la loro riga (`settlement_registered`, `refund_registered`). Nessuna migrazione, nessun nuovo codice d'errore.

### Deploy

8. **Fin dove arriviamo in questo pezzo.**
   - **A (consigliata).** Prepariamo tutto (file, guida `docs/deploy.md`) e proviamo lo stack di produzione **sul PC**, con l'indirizzo `localhost`: per `localhost` Caddy crea un certificato suo, che il browser segnala come "non attendibile", e va bene così per la prova. La messa online vera si fa quando c'è un server (VPS) con un nome di dominio, seguendo la guida.
   - B. Messa online vera adesso: servono un VPS, un dominio che punti al VPS e l'accesso SSH. Dimmi se li hai già.

9. **Prima di aprire il sito al pubblico.** Restano fuori da questo pezzo e finiscono nella guida come lista di controllo: per quanto tempo si conservano i dati e l'informativa privacy (RNF-06, da decidere con il titolare); le prove manuali con Firefox, Edge e Safari (RNF-01; Chrome lo provo io); i backup, esclusi per scelta (decisione del 2026-10-20). **Consigliato: ok.**

10. **Immagine Docker** (`docker/Dockerfile`). Parte da `python:3.13-slim` (versione esatta da verificare sulla documentazione ufficiale); installa gettext e le dipendenze di `requirements.txt`; compila le traduzioni durante la costruzione; gira con un utente senza privilegi. La stessa immagine serve a `web` e a `scheduler`. Un file `.dockerignore` tiene fuori dall'immagine `.env`, `.venv/`, `.git/` e i PDF del corso: niente segreti dentro l'immagine. **Consigliato: ok.**

11. **Avvio di `web`.** Uno script di avvio (`docker/start-web.sh`) esegue in ordine `migrate`, `collectstatic` e poi gunicorn con 2 processi (bastano per il carico di RNF-09).
    - **A (consigliata).** Le migrazioni partono da sole a ogni avvio: un passo in meno da ricordare a ogni aggiornamento. Con un solo server non c'è rischio che due avvii le lancino insieme.
    - B. Migrazioni lanciate a mano con un comando della guida.

    In entrambi i casi l'admin si crea a mano una volta sola, con `create_admin`, che chiede la password (guida).

12. **File statici.** Caddy li serve da un volume condiviso, riempito da `collectstatic` all'avvio di `web`. I nomi dei file contengono un'impronta del contenuto (`site.3f2a9c.css`, con `ManifestStaticFilesStorage`, già incluso in Django): quando il CSS cambia, cambia il nome, e il browser non usa più la vecchia copia. Risolve l'osservazione della prova nel browser del pezzo 6. Caddy dice al browser di tenere questi file in memoria a lungo. **Consigliato: ok.**

13. **Impostazioni di produzione.** Una variabile nuova, `DJANGO_HTTPS=true`, che c'è solo in produzione, accende: redirect a HTTPS, cookie di sessione e CSRF solo su HTTPS, HSTS per un anno (senza sottodomini e senza *preload*, così è facile tornare indietro), lettura dell'intestazione con cui Caddy dice "la richiesta era HTTPS", e i nomi con l'impronta della scelta 12.
    - **A (consigliata).** Una variabile apposta, invece di legarle a `DJANGO_DEBUG=false`: la CI gira già con `DEBUG` falso, e con il redirect a HTTPS tutti i test delle pagine riceverebbero un rimando invece della pagina.
    - B. Legarle a `DJANGO_DEBUG=false`, sistemando i test.

14. **Log degli errori e pagine d'errore.** Oggi, con `DEBUG` falso, Django manda gli errori imprevisti per email agli amministratori; nel progetto non ci sono email, quindi andrebbero persi. Proposta: gli errori di Django vanno sull'uscita del contenitore e si leggono con `docker compose logs web`, come dicono le specifiche ("finiscono nel log del server"). Inoltre tre pagine semplici e tradotte per 403 (non permesso), 404 (non trovata) e 500 (errore imprevisto, messaggio generico): oggi Django mostra testi solo in inglese ("Not Found"), contro RNF-02. **Consigliato: ok.**

15. **Scheduler.**
    - **A (consigliata).** Un ciclo nel contenitore: `send_card_reminders`, poi un'ora di attesa, poi di nuovo, finché il contenitore è acceso. Un errore non ferma il ciclo: l'ora dopo si riprova, e il comando recupera da solo gli avvisi saltati (piano 6, scelta 9). Al primissimo avvio può girare prima che `web` abbia finito le migrazioni: in quel caso stampa l'errore e riprova l'ora dopo. Docker lo riavvia se si ferma.
    - B. Un vero *cron* (il programma che lancia comandi a orari fissi) nel contenitore: un programma in più da installare, per un comando che non ha bisogno di orari esatti.

16. **`compose.prod.yaml`.** Quattro servizi: `db` (PostgreSQL 18.6 come in sviluppo, nessuna porta aperta verso l'esterno), `web`, `caddy` (porte 80 e 443), `scheduler`; tutti si riavviano da soli. Il file dichiara un nome di progetto suo (`prenotazioni_prod`). Senza, provarlo sul PC userebbe lo stesso nome del database di sviluppo, con il rischio di toccarne il contenitore e il volume (il volume di sviluppo è già andato perso una volta). Volumi: dati del database, file statici, certificati di Caddy. **Consigliato: ok.**

17. **Configurazione di produzione.** Un nuovo modello `.env.prod.example`, senza segreti: `DJANGO_SECRET_KEY`, `DJANGO_ALLOWED_HOSTS`, `DJANGO_HTTPS=true`, `SITE_DOMAIN` (il dominio, che Caddy usa per il certificato), `POSTGRES_*`. Sul server si copia in `.env`; sul PC, per la prova, in `.env.prod` (escluso da Git). `compose.prod.yaml` prende i valori con `--env-file`, così la prova sul PC non legge il `.env` di sviluppo. **Consigliato: ok.**

## 4. Modello dati

Nessuna modifica: niente migrazioni.

## 5. Servizi, pagine e file

### Servizi (scelta 7)

| File | Funzioni |
| --- | --- |
| `bookings/services/outcomes.py` | `bookings_to_close()`, `to_close_count()` |
| `bookings/services/payments.py` | `all_open_debts()`, `all_refunds_due()`, `daily_takings(day)` (righe e totali) |

### Pagine

| Indirizzo | Contenuto |
| --- | --- |
| `/staff/to-close/` | Lista "da chiudere" (scelta 1) |
| `/staff/money/` | Debiti e rimborsi, con saldo e rimborso (scelta 4) |
| `/staff/takings/` | Incassi del giorno (scelte 5 e 6) |
| menu di `base.html` | Voci nuove e "Da chiudere (N)" (scelte 2 e 3) |
| `templates/403.html`, `404.html`, `500.html` | Pagine d'errore tradotte (scelta 14) |

Tutte le pagine `/staff/` solo per l'admin: il tesserato riceve 403, chi non ha fatto l'accesso va al login.

### File del deploy

| File | Contenuto |
| --- | --- |
| `docker/Dockerfile`, `.dockerignore` | Immagine di `web` e `scheduler` (scelta 10) |
| `docker/start-web.sh` | Migrazioni, file statici, gunicorn (scelta 11) |
| `docker/scheduler.sh` | Ciclo orario dei promemoria (scelta 15) |
| `docker/Caddyfile` | HTTPS, file statici, passaggio a gunicorn |
| `compose.prod.yaml` | I quattro servizi (scelta 16) |
| `.env.prod.example` | Variabili di produzione (scelta 17) |
| `config/settings.py` | `DJANGO_HTTPS`, `STATIC_ROOT`, file statici con impronta, log degli errori (scelte 12–14) |
| `docs/deploy.md` | Guida: prima installazione sul VPS, aggiornamento, creazione dell'admin, log, lista "prima di aprire al pubblico" |

## 6. Passi e comandi (PowerShell)

**Passo 1 – Da chiudere.** Prima i test dei servizi e delle pagine, **eseguiti e visti fallire**; poi servizi, view, URL, context processor, menu, traduzioni.

**Passo 2 – Debiti e rimborsi.** Come sopra.

**Passo 3 – Incassi del giorno.** Come sopra.

```powershell
.\.venv\Scripts\python.exe manage.py test bookings --noinput
.\.venv\Scripts\python.exe manage.py makemessages -l en --ignore=.venv
.\.venv\Scripts\python.exe manage.py compilemessages --ignore=.venv
```

**Passo 4 – Impostazioni di produzione.** Prima i test (variabile `DJANGO_HTTPS` accesa e spenta, log degli errori, pagine d'errore in italiano e inglese), visti fallire; poi `settings.py` e i template.

**Passo 5 – File del deploy.** Versioni di `python` e `caddy` verificate sulla documentazione ufficiale. Poi la prova sul PC:
```powershell
docker compose -f compose.prod.yaml --env-file .env.prod config
docker compose -f compose.prod.yaml --env-file .env.prod up -d --build
docker compose -f compose.prod.yaml --env-file .env.prod ps
docker compose -f compose.prod.yaml --env-file .env.prod logs web scheduler
docker compose -f compose.prod.yaml --env-file .env.prod exec web python manage.py check --deploy
curl.exe -I http://localhost/login/          # rimanda a https
curl.exe -k -I https://localhost/login/      # 200, con HSTS e cookie "Secure"
docker compose -f compose.prod.yaml --env-file .env.prod down   # senza -v: i volumi restano
```

**Passo 6 – Verifiche.** Test completi, `check`, `makemigrations --check --dry-run`, prova nel browser con Claude in Chrome sul server di sviluppo:
- "Da chiudere (N)" nel menu dell'admin, anche "(0)"; la lista mostra solo le `booked` finite; dopo un esito dal dettaglio il numero scende;
- "Debiti e rimborsi" con i debiti di T001 e T002 e i totali; "Registra saldo" e "Registra rimborso" dalla pagina; la riga sparisce;
- "Incassi" di oggi con il saldo appena registrato; giorno prima e giorno dopo; totale giusto;
- il tesserato non vede le voci nuove e riceve 403 aprendo gli indirizzi;
- le stesse pagine in inglese;
- sullo stack di produzione sul PC: la pagina di login su `https://localhost` con il foglio di stile caricato (nome con l'impronta).

**Passo 7 – Documenti.** `decisioni.md`, specifiche (sezioni 1, 4 e 5), `CLAUDE.md` (comandi provati davvero), `handoff.md` (con le sezioni da leggere per il lavoro successivo), `README.md` (oggi fermo al pezzo 3), questo piano (note ed esiti).

## 7. Test da scrivere prima del codice

Le funzioni admin non hanno un ID RF: i test citano il punto ("Funzioni admin, punto 4") nella descrizione e usano il prefisso `test_admin4_`, `test_admin8_`, `test_admin11_`.

| File | Test | Cosa verifica |
| --- | --- | --- |
| `bookings/tests/test_admin_panel.py` | `test_admin4_to_close_lists_ended_booked_bookings` | `booked` finita sì (anche con fine = adesso); `booked` in corso o futura no; Pagata, No-show e cancellate finite no; dalla più vecchia |
| | `test_admin4_to_close_count` | Il numero coincide con la lista |
| | `test_rf26_all_open_debts_across_members` | Debiti di più tesserati, disattivati compresi; movimenti annullati e saldi esclusi; pagata cancellata con addebito esclusa; ordine per cognome, poi data |
| | `test_rf48_all_refunds_due_across_members` | Solo le cancellate o annullate con pagamento, senza addebito e senza rimborso |
| | `test_rf56_daily_takings_totals` | Pagamenti + saldi − rimborsi; addebiti esclusi; annullati esclusi (scelta 6) |
| | `test_rnf03_daily_takings_use_italian_date` | Un pagamento alle 23:30 UTC conta nel giorno italiano successivo; un giorno di cambio dell'ora |
| `bookings/tests/test_admin_pages.py` | `test_admin4_counter_in_admin_menu` | "Da chiudere (2)" e "Da chiudere (0)" per l'admin; niente per il tesserato |
| | `test_admin4_to_close_page` | Righe e link al dettaglio |
| | `test_admin8_settle_and_refund_from_money_page` | Saldo e rimborso dalla pagina: movimento creato, riga del registro, ritorno alla pagina; secondo invio: messaggio d'errore |
| | `test_admin11_takings_page` | Oggi senza parametri; `?date=`; data non valida → oggi; totali mostrati |
| | `test_admin_panel_pages_admin_only` | Le tre pagine: 403 al tesserato, login per chi non è entrato |
| | `test_rnf02_admin_panel_pages_in_english` | Testi in inglese |
| `config/tests/test_production.py` | `test_rnf05_https_settings_on_when_enabled` | Con `DJANGO_HTTPS=true` (impostazioni lette in un processo separato): redirect, cookie sicuri, HSTS, intestazione del proxy, file statici con impronta |
| | `test_rnf05_https_settings_off_by_default` | Senza la variabile restano spente |
| | `test_env_unexpected_errors_logged_to_console` | Un errore imprevisto in una pagina finisce nel log (catturato dal test) |
| | `test_rnf02_error_pages_translated` | 404 e 403 in italiano e in inglese |

I file del deploy (Dockerfile, compose, Caddy, script) non hanno test automatici: si provano con i comandi del passo 5, annotando l'esito.

## 8. Verifiche da eseguire davvero

| Verifica | Comando | Risultato atteso |
| --- | --- | --- |
| Test rossi prima del codice | `manage.py test <app> --noinput` a ogni passo | Falliscono i test nuovi, per i motivi attesi |
| Test verdi | `manage.py test --noinput` | Tutti superati, con il numero dei test |
| Configurazione | `manage.py check` | "System check identified no issues" |
| Migrazioni | `makemigrations --check --dry-run` | "No changes detected" |
| Traduzioni | `compilemessages` | Nessun errore; nessuna voce vuota o "fuzzy" |
| Stack di produzione sul PC | Passo 5 | 4 servizi avviati; migrazioni fatte all'avvio; redirect a HTTPS; HSTS; `check --deploy` senza avvisi gravi (eventuali avvisi annotati e spiegati); lo scheduler stampa "Promemoria della tessera creati: N" |
| Prova nel browser | Passo 6 | Annotata come eseguita, con l'esito |
| Browser diversi da Chrome | – | Da fare dall'utente prima della messa online (scelta 9) |
| CI | Esito sulla PR | Verde |

## 9. Fuori da questo pezzo

- Messa online sul VPS vero, se si sceglie 8A.
- Conservazione dei dati e informativa privacy (RNF-06), backup: scelta 9.
- Abbellimento del sito: piano dedicato, più avanti.
- Pagina di consultazione del registro azioni: nessun requisito la chiede (specifiche, sezione 4).

## 10. Commit proposti

1. `docs(piani): aggiunge il piano del pannello admin e del deploy`
2. `feat(admin): aggiunge la lista da chiudere con il contatore nel menu`
3. `feat(admin): aggiunge debiti e rimborsi di tutti i tesserati`
4. `feat(admin): aggiunge il riepilogo degli incassi del giorno`
5. `feat(deploy): aggiunge le impostazioni di produzione, il log degli errori e le pagine d'errore tradotte`
6. `feat(deploy): aggiunge Dockerfile, compose.prod.yaml, Caddy e scheduler`
7. `docs: aggiorna decisioni, specifiche, README e passaggio di consegne del pezzo 7`

## 11. Note dall'esecuzione

- **PR #14.** Ancora aperta all'inizio del lavoro: `docs/stato-pezzo-6` è stato unito in questo branch (avanzamento veloce, nessun conflitto).
- **Passo 1 (fatto, commit `652fb47`).** Test visti fallire prima del codice: 6 errori (`ImportError` di `bookings_to_close`, `NoReverseMatch` di `staff_to_close`); il test in inglese è passato solo dopo la traduzione. Nel menu "Utenti" ora viene prima di "Prezzi e blocchi" (ordine della scelta 3).
- **Passo 2 (fatto, commit `b4cd96b`).** Test visti fallire prima del codice, lanciati insieme a quelli del passo 3: 13 errori (`ImportError` di `all_open_debts`, `NoReverseMatch` di `staff_money` e `staff_takings`); il test in inglese è passato solo dopo la traduzione. Il raggruppamento dei movimenti per prenotazione è ora `_amounts_by_booking(**filters)`, usato sia per un tesserato sia per tutti. Un errore della regola (secondo invio) si mostra nella pagina stessa, come nel dettaglio della prenotazione.
- **Commit separati per i passi 2 e 3.** I test dei due passi erano negli stessi file: per il commit del passo 2 la parte degli incassi è stata tolta per un momento (copia completa salvata a parte) e rimessa subito dopo il commit. La suite completa è stata eseguita sullo stato esatto di ciascun commit.
- **Passo 3 (fatto, commit `1f4d267`).** Test visti fallire prima del codice: 6 errori (`ImportError` di `daily_takings`, `NoReverseMatch` di `staff_takings`). Il giorno va da mezzanotte a mezzanotte in ora italiana (`TIME_ZONE`), quindi i giorni del cambio dell'ora durano 23 o 25 ore.
- **Passo 4 (fatto, commit `f1f8c15`).** Test visti fallire prima del codice: 3 su 4 (il test "spente di default" passava già, perché è lo stato di partenza). Le impostazioni con `DJANGO_HTTPS` accesa e spenta si leggono in un processo Python separato. Il test del log sostituisce per un momento il flusso del gestore del log di Django e controlla che il traceback ci finisca dentro. La pagina 500 non usa `base.html`, così funziona anche quando l'errore è proprio lì.
- **Passo 5 (fatto, commit `16a90db`).** Al primo avvio gunicorn 26 ha stampato `Control server error: [Errno 13] Permission denied: '/home/app'`: è l'interfaccia di controllo, che cerca di creare un file nella cartella home, che l'utente del contenitore non ha. Spenta con `--no-control-socket` (opzione letta dall'aiuto di gunicorn 26.2.0 nell'immagine); dopo, nessun errore.
- **Versioni verificate** (09/12/2026, scaricando le immagini): `python:3.13.18-slim` (Debian 13, ultima 3.13, ora solo correzioni di sicurezza) e `caddy:2.11.9` (ultima versione, 05/11/2026, dalle release ufficiali su GitHub). Il `.venv` del PC è Python 3.13.14.
- **`.gitattributes` (in più rispetto al piano).** Sul PC Git ha `core.autocrlf=true` e trasforma gli a-capo in formato Windows: gli script `.sh` non partirebbero nel contenitore Linux. Il file li tiene in formato Linux.
- **Differenze dalla scelta 17.** `DJANGO_ALLOWED_HOSTS` si ricava da `SITE_DOMAIN` e `DJANGO_HTTPS=true` è scritto in `compose.prod.yaml`: in `.env.prod` restano solo dominio, chiave segreta e dati del database. Anche sul server il file si chiama `.env.prod` (non `.env`), come sul PC.

## 12. Verifiche eseguite

| Verifica | Esito |
| --- | --- |
| Test rossi del passo 1 | Eseguita: 6 errori per i motivi attesi |
| Suite completa dopo il passo 1 | Eseguita: 340 test superati (478 secondi) |
| `check` e `makemigrations --check --dry-run` dopo il passo 1 | Eseguite: nessun problema, "No changes detected" |
| Test rossi dei passi 2, 3 e 4 | Eseguite: 13 errori (passi 2 e 3 insieme), poi 6 (passo 3, sopra il codice del passo 2), poi 3 fallimenti (passo 4), tutti per i motivi attesi |
| Suite completa dopo il passo 2 | Eseguita: 348 test superati (343 secondi); `check` e `makemigrations --check` senza problemi |
| Suite completa dopo il passo 3 | Eseguita: 354 test superati (355 secondi); `check` e `makemigrations --check` senza problemi |
| Suite completa dopo il passo 4 | Eseguita: 358 test superati (384 secondi); `check` e `makemigrations --check` senza problemi; nessun errore stampato nel log durante la suite |
| Traduzioni | Eseguita: `compilemessages` senza errori; nessuna voce vuota o "fuzzy" (controllo con uno script) |
| Immagine Docker | Eseguita: costruita; dentro non ci sono `.env`, `.env.prod`, `.venv`, `.git`, `docs`; `django.mo` compilato; utente `app` (uid 1000); script senza a-capo di Windows; Python 3.13.18, gunicorn 26.2.0 |
| Stack di produzione sul PC (`SITE_DOMAIN=localhost`) | Eseguita: `config` valido; 4 servizi avviati, `db` healthy; migrazioni applicate all'avvio di `web` (al riavvio "No migrations to apply"); `collectstatic` con 2 file post-elaborati; lo scheduler stampa "Promemoria della tessera creati: 0" |
| HTTPS | Eseguita: `http://localhost/login/` → 308 verso https; `https://localhost/login/` → 200 con `Strict-Transport-Security: max-age=31536000` e cookie CSRF `Secure`; il login inviato con `curl` supera il controllo CSRF dietro Caddy (200, non 403) |
| File statici | Eseguita: la pagina usa `/static/css/site.34d28be916aa.css`, servito da Caddy con `Cache-Control: public, max-age=31536000, immutable` |
| `check --deploy` nel contenitore | Eseguita: solo W005 (HSTS senza sottodomini) e W021 (senza *preload*), voluti dalla scelta 13 |
| Spegnimento e riavvio | Eseguita: `down` in 1,6 secondi (lo scheduler si ferma subito); i 4 volumi restano; database di sviluppo non toccato |
| Prova nel browser (sviluppo) | Eseguita con Claude in Chrome, tutto come atteso: "Da chiudere (1)" → lista con la prenotazione finita → esito Pagata dal dettaglio → "Da chiudere (0)"; "Debiti e rimborsi" con 3 debiti (€ 80,00) e 1 rimborso; "Registra saldo" e "Registra rimborso" dalla pagina, con messaggio e riga sparita; "Incassi" di oggi con saldo, rimborso e pagamento appena registrati e totale giusto; giorno prima e giorno dopo con "€ 0,00"; le tre pagine in inglese; il tesserato T001 non vede le voci nuove e riceve la pagina 403 tradotta |
| Prova nel browser (produzione) | Non fatta da Claude: avviso del certificato su `https://localhost` (vedi sezione 11); verificata con `curl` |
| Browser diversi da Chrome | Da fare dall'utente prima della messa online (scelta 9) |
| CI | Da vedere sulla PR |
- **Prova nel browser (passo 6).** Sul server di sviluppo, con Claude in Chrome. Per avere qualcosa da chiudere e da rimborsare sono state aggiunte al database di sviluppo una prenotazione di T001 di oggi alle 9:00 (inserita con l'aiuto dei test, perché il servizio non accetta orari passati) e una di T002 fra 3 giorni, pagata e poi cancellata dall'admin con i servizi normali. Le password di prova di `DIEGO`, `T001` e `T002` sono state generate di nuovo (non salvate nel progetto).
- **Stack di produzione nel browser.** Chrome mostra "Errore di privacy" su `https://localhost`, come previsto (certificato di Caddy non riconosciuto dal PC). Claude non ha scavalcato l'avviso: è una scelta dell'utente. La stessa pagina è stata verificata con `curl.exe -k`.
- **Osservazioni.** Nella pagina degli incassi i link "Giorno prima" e "Giorno dopo" sono attaccati e il campo data è sotto la sua etichetta: aspetto da rivedere con l'abbellimento del sito, nessun effetto sul funzionamento. **Risolta** il 12/12/2026 dal piano 8.
