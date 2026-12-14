# Decisioni di progetto

Registro delle decisioni prese durante il progetto. I requisiti sono in `requisiti-prenotazione-campi.md`.
Questo è l'unico elenco delle ipotesi aperte: i requisiti rimandano qui.

## Decisioni prese

| Data | Tema | Decisione |
| --- | --- | --- |
| 2026-10-20 | Stack | Django + PostgreSQL, template lato server, HTMX solo per il calendario, Docker per sviluppo e deploy |
| 2026-10-20 | Lingue | Comunicazione, documenti e descrizioni dei commit in italiano; codice (nomi e commenti) in inglese |
| 2026-10-20 | Branch | Gitflow semplificato: `main` (versioni rilasciabili), `develop` (integrazione), `feature/<nome>` da `develop` |
| 2026-10-20 | Integrazione | Pull Request su GitHub (feature → develop, develop → main); il merge lo fa l'utente |
| 2026-10-20 | Commit | Conventional Commits, descrizione in italiano |
| 2026-10-20 | Saldo parziale (RF-54) | Confermata l'ipotesi: il saldo si registra per intero, una prenotazione alla volta |
| 2026-10-20 | Riepilogo incassi (RF-56) | Confermata l'ipotesi: riepilogo giornaliero di pagamenti, saldi e rimborsi, con totale in contanti |
| 2026-10-20 | Codice tessera (RF-31) | Lettere e numeri, da 1 a 20 caratteri, maiuscole e minuscole non distinte. L'admin usa un codice riservato |
| 2026-10-20 | Sblocco (RF-29) | Resta solo manuale: saldo, rimozione o correzione di uno strike non sbloccano l'account |
| 2026-10-20 | Prezzi (RF-05) | Il prezzo è per tipo di campo: i due campi da tennis hanno sempre lo stesso prezzo |
| 2026-10-20 | Admin e RF-44 | Anche l'admin non può creare due prenotazioni sovrapposte per la stessa persona |
| 2026-10-20 | Finestra (RF-08) | 14 giorni di calendario da oggi, ultimo giorno incluso; lo slot deve iniziare dopo il momento attuale |
| 2026-10-20 | Prenotazione attiva (RF-09) | Stato Prenotata, Pagata o Offerta e slot non ancora finito |
| 2026-10-20 | Cancellazione dell'admin (RF-17, RF-19) | Dalle ultime 2 ore alla fine dello slot valgono addebito e strike a scelta; si cancellano solo Prenotata, Pagata e Offerta |
| 2026-10-20 | Motivo (RF-18) | Motivi di sistema fissi e tradotti; motivo dell'admin a testo libero, non tradotto |
| 2026-10-20 | Rimborsi (RF-48) | Rimborso per ogni prenotazione pagata cancellata o annullata senza addebito; con addebito il pagamento copre l'importo |
| 2026-10-20 | Disattivazione (RF-40) | Le prenotazioni non ancora iniziate vengono annullate dal sistema; l'admin non prenota per account disattivati |
| 2026-10-20 | Strike su account bloccato (RF-28, RF-50) | Uno strike successivo si registra senza nuova notifica; una correzione non sblocca l'account |
| 2026-10-20 | Blocco campo (RF-14, RNF-04) | Solo intervalli futuri; annulla le prenotazioni non ancora iniziate sovrapposte anche in parte; garantito anche nel database |
| 2026-10-20 | Sicurezza (RNF-05) | 5 tentativi di login falliti bloccano il codice per 15 minuti; sessione di 30 minuti per tutti gli utenti |
| 2026-10-20 | Formati (RNF-10) | Date gg/mm/aaaa in entrambe le lingue, orari a 24 ore |
| 2026-10-20 | Prenotazioni da chiudere | Nessuna notifica: contatore nella lista "da chiudere" del pannello admin |
| 2026-10-20 | Notifiche (RNF-02) | Si salvano tipo e dati, non il testo; la notifica di scadenza del giorno stesso dice "La tessera scade oggi" |
| 2026-10-20 | Movimenti | Un'unica entità con pagamento, addebito, saldo e rimborso |
| 2026-10-20 | Strike | Non si cancellano: si segnano come rimossi, con data e causa |
| 2026-10-20 | Responsive (RNF-01) | Fuori dalla prima versione, possibile sviluppo futuro |
| 2026-10-20 | Specifiche tecniche | Unico file `specifiche-tecniche.md` per tutta l'app; piani di realizzazione un pezzo alla volta; niente user story |
| 2026-10-20 | Architettura | Pagine proprie per tesserato e admin, regole nelle funzioni di servizio; pannello admin di Django non esposto |
| 2026-10-20 | Job giornaliero | Comando `send_card_reminders` eseguito ogni ora dal servizio `scheduler` di Docker Compose, senza duplicare gli avvisi |
| 2026-10-20 | Tentativi di login | Gestiti nel progetto, senza librerie esterne |
| 2026-10-20 | Dipendenze | Django, psycopg, gunicorn, python-dotenv; HTMX come file statico; test con il runner di Django |
| 2026-10-20 | Backup del database | Escluso per ora, per scelta dell'utente |
| 2026-10-20 | Versioni (pezzo 1) | Python 3.13, Django 5.2.18 LTS, psycopg[binary] 3.3.6, gunicorn 26.2.0, python-dotenv 1.2.4, PostgreSQL 18.6. `requirements.txt` fissa solo le dipendenze dirette |
| 2026-10-20 | HTMX | Versione 2.0.11; il file si scarica nel pezzo 3, con il calendario |
| 2026-10-20 | Database di sviluppo | PostgreSQL in Docker sulla porta 5433, perché sul PC la 5432 è occupata da un PostgreSQL locale |
| 2026-10-20 | Traduzioni | Testi sorgente in italiano, traduzione in `locale/en/`. gettext installato con winget; i file `.mo` non vanno in Git |
| 2026-10-20 | Formati (RNF-10) | Moduli di formato per italiano e inglese: date gg/mm/aaaa e ore HH:MM, anche nei moduli da compilare |
| 2026-10-20 | Ora corrente (RNF-03) | `common.now()`; nei test si fissa con `fixed_now()`, che funziona anche con `from common import now` |
| 2026-10-20 | Admin di Django | Escluso dalle app installate. Nessun `migrate` sul database di sviluppo prima dell'utente personalizzato (pezzo 2) |
| 2026-10-20 | Nomi dei test | I test di sola infrastruttura, senza un requisito, usano il prefisso `test_env_` |
| 2026-10-20 | CI | GitHub Actions su ogni Pull Request e a ogni push su `develop` e `main` |
| 2026-10-20 | GitHub | `develop` è il branch predefinito; Claude Code crea le PR con `gh` su richiesta, il merge resta all'utente |
| 2026-10-28 | Pezzo 2: perimetro | Registro azioni (`ActionLog`, `log_action()`) creato nel pezzo 2. La disattivazione per ora blocca solo l'accesso; l'annullamento delle prenotazioni arriva nel pezzo 3. Strike e sblocco nel pezzo 5 |
| 2026-10-28 | Creazione dell'admin (RF-01) | Comando `create_admin`, usato da chi gestisce il server; rifiuta un secondo admin |
| 2026-10-28 | Codice tessera (RF-31) | Solo lettere A–Z senza accenti e cifre 0–9, salvato in maiuscolo; stesso formato per il codice dell'admin. Il database rifiuta i codici non validi |
| 2026-10-28 | Messaggi del login (RNF-05) | Un messaggio generico per password sbagliata, codice inesistente e account disattivato; un messaggio di blocco dopo 5 errori, anche per codici inesistenti. I tentativi durante il blocco non si contano: il blocco finisce 15 minuti dopo il quinto errore |
| 2026-10-28 | Regole della password (RNF-05) | Solo la lunghezza minima di 8 caratteri; gli altri controlli di Django non si usano |
| 2026-10-28 | Password temporanea (RF-32, RF-33) | La scrive l'admin, alla creazione dell'account e quando ne assegna una nuova |
| 2026-10-28 | Riattivazione (RF-40) | **Regola aggiunta.** L'admin può riattivare un account disattivato; l'azione va nel registro e le prenotazioni annullate non tornano |
| 2026-10-28 | Lingua (RNF-02, RF-55) | Il selettore della pagina di accesso vale solo prima del login; dopo vale la lingua salvata sull'utente, che si cambia da "Il mio account". L'admin la sceglie solo alla creazione dell'account |
| 2026-10-28 | Pagine del pezzo 2 | Dopo il login: tesserato su "Il mio account", admin sull'elenco utenti, fino al calendario del pezzo 3. Elenco utenti senza ricerca, in ordine di cognome |
| 2026-10-28 | Aspetto delle pagine | Un piccolo file CSS scritto a mano, senza librerie grafiche. È provvisorio: l'utente vuole rifare la grafica in futuro |
| 2026-10-28 | Pezzo 3: notifiche | Nessuna notifica nel pezzo 3: il pezzo 6 le aggiunge nei servizi già scritti (prenotazione dell'admin, annullamenti del sistema) |
| 2026-10-28 | Prezzi (RF-05) | La pagina dei prezzi nasce nel pezzo 3, in "Prezzi e blocchi"; prezzo maggiore di zero; ogni modifica va nel registro azioni |
| 2026-10-28 | Prenotazione offerta (RF-23) | Copia il prezzo del tipo di campo come le altre; la gratuità la indica lo stato "Offerta" |
| 2026-10-28 | Le mie prenotazioni (RF-12) | Pagina in sola lettura nel pezzo 3; il pulsante "Cancella" arriva con il pezzo 4 |
| 2026-10-28 | Calendario (RF-11) | Un giorno alla volta, 5 campi in colonne, righe da 15 minuti 8:00–22:45; link "Prenota" sulle caselle da cui parte uno slot intero; HTMX aggiorna solo la griglia. Tesserato: da oggi a 14 giorni; admin: qualsiasi giorno |
| 2026-10-28 | Campo attivo | **Regola aggiunta.** `Court.is_active` resta, tutti attivi, nessuna pagina per cambiarlo; un campo non attivo non compare nel calendario e il servizio lo rifiuta come "campo bloccato" |
| 2026-10-28 | Admin intestatario (RF-31) | Nuovo codice d'errore `not_a_member`: "La prenotazione deve essere intestata a un tesserato" |
| 2026-10-28 | Blocchi dei campi (RF-14) | Inizio e fine con data e ora, anche su più giorni, senza obbligo dei 15 minuti; inizio nel futuro; la pagina mostra i blocchi non ancora finiti, ognuno si può rimuovere |
| 2026-10-28 | Registro degli annullamenti (RNF-07) | Blocco del campo e disattivazione scrivono la riga dell'azione e una riga `booking_system_cancelled` per ogni prenotazione annullata |
| 2026-10-28 | Prenotazione a nome di un tesserato | Dal calendario dell'admin, stesso riepilogo con l'elenco dei tesserati attivi (ordine di cognome) e la casella "Offerta" |
| 2026-12-09 | Offerta cancellata dall'admin nelle ultime 2 ore (RF-17) | Confermata l'ipotesi: nessun addebito, perché non c'è un importo da addebitare; lo strike resta a scelta dell'admin, come per le altre prenotazioni |
| 2026-12-09 | Pezzo 4: perimetro | Il pezzo 4 fa le cancellazioni (tesserato, admin con motivo facoltativo, storico con autore e data) senza le scelte di addebito e strike. Queste arrivano nel pezzo 5, con movimenti, strike e blocco al secondo strike: nel frattempo la cancellazione dell'admin nelle ultime 2 ore porta a `admin_cancelled` senza addebito né strike |
| 2026-12-09 | Pezzo 4: scelte del piano | Prese da Claude con la proposta consigliata, su delega dell'utente; dettagli in `piani/04-cancellazioni.md`, sezione 3 |
| 2026-12-09 | Confine delle 2 ore (RF-15, RF-17) | Con 2 ore esatte il tesserato cancella ancora; per l'admin lo stesso confine separa `cancelled` da `admin_cancelled`. Alla fine esatta dello slot l'admin non cancella più |
| 2026-12-09 | Errori delle cancellazioni | `too_late_to_cancel` anche per prenotazioni già iniziate o finite; `invalid_transition` per stati finali e per l'admin dopo la fine dello slot |
| 2026-12-09 | Motivo dell'admin (RF-18) | `admin_reason` facoltativo, sia per `cancelled` sia per `admin_cancelled`. **Regola aggiunta:** al massimo 200 caratteri. Il tesserato vede il motivo nel suo storico |
| 2026-12-09 | Pagine delle cancellazioni | Il tesserato conferma su una pagina apposita. L'admin cancella dalla nuova pagina di dettaglio della prenotazione, raggiunta dal calendario; la pagina del tesserato elenca le sue prenotazioni |
| 2026-12-09 | Registro delle cancellazioni (RNF-07) | Riga `booking_cancelled` per ogni cancellazione dell'admin, nessuna per il tesserato. Le fotografie delle prenotazioni nel registro usano l'ora italiana (corregge l'osservazione 1 della prova del pezzo 3) |
| 2026-12-09 | Coerenza dello storico (RF-20) | Vincoli nel database: data di cancellazione presente solo e sempre negli stati di cancellazione; motivo di sistema solo e sempre in `system_cancelled` |
| 2026-12-09 | Pezzo 4: notifiche | Nessuna notifica: il pezzo 6 aggiunge in `cancel_booking` quella della cancellazione dell'admin |
| 2026-12-09 | Pezzo 5: piano | Approvato dall'utente con le proposte consigliate; dettagli in `piani/05-esiti-pagamenti.md`, sezione 3 |
| 2026-12-09 | Correzione dopo un saldo (RF-50, RF-54) | Dopo un saldo l'esito si corregge solo tra No-show e Non pagata (cambia solo il nome); verso Pagata o Offerta il sito rifiuta con `outcome_settled`. Gli incassi di un giorno passato non cambiano |
| 2026-12-09 | Pagata e cancellata dall'admin con addebito (RF-17, RF-48) | L'addebito si registra anche sulla prenotazione pagata; debito di una prenotazione = addebito − pagamento − saldo. Così "pagata con addebito" (nessun debito, nessun rimborso) si distingue da "pagata senza addebito" (rimborso da restituire). Corregge le specifiche |
| 2026-12-09 | Correzione dell'esito (RF-50) | Si annullano movimenti e strike ancora attivi dell'esito vecchio e si applicano quelli del nuovo. Tra No-show e Non pagata l'addebito resta e lo strike si sostituisce solo se è ancora attivo. Non si torna a Prenotata |
| 2026-12-09 | Pagine del pezzo 5 | Esiti, correzione, saldo, rimborso e scelte di addebito e strike nel dettaglio della prenotazione; strike, sblocco e debito nella pagina del tesserato; debito e strike nell'area personale. Caselle di addebito e strike non spuntate in partenza; nessuna finestra di conferma. Lista "da chiudere", debiti di tutti e incassi restano al pezzo 7 |
| 2026-12-09 | Pezzo 5: notifiche | Nessuna notifica: il pezzo 6 le aggiunge nei servizi di esiti, saldi, strike e sblocco |
| 2026-12-09 | Pezzo 6: piano | Approvato dall'utente con le proposte consigliate; dettagli in `piani/06-notifiche.md`, sezione 3 |
| 2026-12-09 | Notifiche (tabella dei requisiti) | Una notifica per ogni evento della tabella, anche quando un'azione ne genera più d'una; anche per gli account disattivati. Nessuna notifica per le azioni del tesserato su sé stesso, la rimozione manuale di uno strike e le correzioni che tolgono uno strike |
| 2026-12-09 | Primo strike (RF-27) | L'avviso parte quando un nuovo strike lascia il tesserato con esattamente 1 strike attivo e l'account non bloccato (quindi anche dopo uno sblocco o un saldo). La correzione tra No-show e Non pagata non genera avvisi |
| 2026-12-09 | Debito aperto e strike rimosso (RF-26, RF-39) | "Debito aperto" solo quando il debito della prenotazione diventa maggiore di zero (non per una pagata cancellata con addebito); "strike rimosso" solo se il saldo ha tolto uno strike attivo, ricordando il blocco se l'account è bloccato |
| 2026-12-09 | Promemoria della tessera (RF-36) | "Tessera in scadenza" alla prima esecuzione in cui mancano da 10 a 1 giorni, con la data di scadenza nel testo; "La tessera scade oggi" solo il giorno stesso. Solo account attivi; una volta per data di scadenza (`dedup_key`), quindi dopo un rinnovo ripartono |
| 2026-12-09 | Job giornaliero | Nel pezzo 6 solo il comando `send_card_reminders`; il servizio `scheduler` che lo lancia ogni ora arriva con il deploy (pezzo 7) |
| 2026-12-09 | Pagina delle notifiche (RF-38) | Per tesserato e admin: "Segna come letta" e "Segna tutte come lette", nessun segno automatico all'apertura, nessuna divisione in pagine; contatore dei non letti nel menu. L'avviso di blocco all'admin porta alla pagina del tesserato. Notifiche e letture non vanno nel registro azioni |
| 2026-12-09 | Pezzo 7: piano | Approvato dall'utente con le proposte consigliate; dettagli in `piani/07-pannello-admin.md`, sezione 3 |
| 2026-12-09 | Configurazione di produzione | Il file si chiama `.env.prod` sia sul PC sia sul server; contiene solo dominio (`SITE_DOMAIN`), chiave segreta e dati del database. `DJANGO_ALLOWED_HOSTS` si ricava da `SITE_DOMAIN` e `DJANGO_HTTPS=true` è scritto in `compose.prod.yaml` (variante della scelta 17 del piano 7) |
| 2026-12-09 | Log degli errori | Sull'uscita del contenitore vanno solo gli errori di Django (livello ERROR, cioè gli errori imprevisti); 403 e 404 sono risposte normali e non finiscono nel log |
| 2026-12-09 | gunicorn | Interfaccia di controllo spenta (`--no-control-socket`): non serve, e l'utente senza privilegi del contenitore non ha una cartella home dove crearla |
| 2026-12-11 | Hash delle password nei test | Presa da Claude da solo (lavoro notturno, `PROGRESS.md`), **approvata dall'utente il 2026-12-12**. Solo con `manage.py test` le password usano l'hash veloce MD5 consigliato dalla documentazione di Django per i test; il sito tiene l'hash predefinito (PBKDF2), controllato da una prova. La suite passa da circa 400 a circa 20 secondi. Riconoscere i test dal comando (`sys.argv`) è la via più semplice: Django non offre un segnale apposta, e un file di impostazioni separato cambierebbe i comandi e la CI |
| 2026-12-11 | Date al limite nell'indirizzo | Presa da Claude da solo, **approvata dall'utente il 2026-12-12**. `?date=0001-01-01` e `?date=9999-12-31` valgono come data non valida (la pagina mostra oggi), perché non hanno un giorno prima o dopo e davano errore 500 nel calendario dell'admin e negli incassi. Nessuna regola nuova per le date normali |
| 2026-12-11 | Messaggio del blocco del campo (RF-14) | Presa da Claude da solo, **approvata dall'utente il 2026-12-12**. "Campo bloccato. Prenotazioni annullate: N." anche con N = 0, così l'admin sa sempre se qualcuno è stato avvisato (osservazione 2 della prova del pezzo 3) |
| 2026-12-12 | Abbellimento del sito (piano 8) | Proposte di Claude accettate dall'utente ("ok a tutto"): solo aspetto e solo desktop; nessuna libreria grafica né font scaricati, un solo CSS scritto a mano; verde come colore principale e tre tipi di pulsante (principale verde, secondario grigio, pericoloso rosso); pagina corrente evidenziata nel menu; legenda dei colori nel calendario; etichette separate per data e ora del blocco e navigazione dei giorni degli incassi in una riga. Sostituisce l'aspetto provvisorio del 2026-10-28 |
| 2026-12-12 | Barra in alto su due righe | **Presa da Claude da solo** durante la prova nel browser, si può rivedere. In alto nome del sito e voci dell'account (notifiche, account, password, Esci), sotto una fascia con le pagine di lavoro; uguale per tesserato e admin, perché in una riga le voci dell'admin non stavano su uno schermo di circa 1150 punti |
| 2026-12-12 | Privacy (RNF-06, piano 9) | Proposte di Claude accettate dall'utente, che ha delegato la scelta ("fallo", "si va bene quello che hai scelto"). Tempi: tentativi di login 24 ore; sessioni scadute cancellate; notifiche 12 mesi; prenotazioni con pagamenti e strike, e registro azioni, 24 mesi dalla fine dello slot (o dalla scrittura), mai con debito aperto, strike attivo o rimborso da restituire. 24 mesi dopo la scadenza della tessera, senza niente di aperto, il tesserato diventa anonimo: la riga resta (RF-40), nome, cognome, email, telefono e codice tessera no. Pulizia ogni ora con `purge_old_data`. Informativa pubblica su `/privacy/`, con titolare e contatto obbligatori in produzione; server nell'UE. Il testo non è una consulenza legale: il titolare lo fa rileggere prima dell'apertura |
| 2026-12-12 | Registro azioni e conservazione | Le righe del registro non si modificano mai; si cancellano solo quando scade il tempo di conservazione (eccezione voluta di RNF-07 per RNF-06) |
| 2026-12-12 | Prove con altri browser (RNF-01) | L'utente ha deciso che le prove a mano con Firefox, Edge e Safari non servono: il sito è provato con Chrome. Il CSS e l'HTML restano standard, senza trucchi legati a un solo browser |
| 2026-12-12 | Strumenti di design | Installati dall'utente per rendere il sito bello e non "da AI": **Impeccable** (pbakaus/impeccable) solo per questo progetto, nella cartella `.claude/` (skill, agenti e controlli automatici in `.claude/settings.local.json`), che non va in Git; il plugin ufficiale **frontend-design** per l'utente, su tutti i progetti. Non sono dipendenze del sito: non cambiano `requirements.txt` né il CSS scritto a mano senza librerie |
| 2026-12-12 | Scheda del prodotto (`PRODUCT.md`) | Risposte dell'utente a `/impeccable init`: nessun nome di circolo, logo o colore ufficiale (il verde del piano 8 non è un vincolo); età e dimestichezza dei tesserati non note, quindi si progetta in modo prudente per età miste; progetto del corso trattato come se fosse vero, senza nomi, foto o testimonianze inventati. `PRODUCT.md` riassume i requisiti per Impeccable: in caso di contrasto valgono requisiti e decisioni |
| 2026-12-12 | Aspetto, quanto cambiare (D1 della revisione 10) | Risposta dell'utente: **nuovo stile completo** ("il funzionamento rimane lo stesso, il design e tutto il resto possiamo cambiarlo"). Si sceglie un nuovo mondo visivo con Impeccable (scelta dell'utente su una pagina di proposte), poi si rifanno CSS e template di tutte le pagine. Requisiti e regole non cambiano: stesse pagine, stessi moduli, stessi controlli del server |
| 2026-12-12 | Aspetto, pacchetti (D2) | Scelta delegata a Claude ("decidi te", con il vincolo che i requisiti restino gli stessi): nel lavoro 10 i pacchetti A (accessibilità), B (calendario leggibile), D ("Le mie prenotazioni" ordinate) ed E (barra in alto), dentro il nuovo stile e su tutte le pagine, anche quelle dell'admin. Il pacchetto C (regole spiegate al momento giusto) resta fuori: cambia testi e comportamenti, si farà in un lavoro a parte se l'utente lo chiede. Le piccole modifiche dell'interfaccia del pacchetto B che non toccano le regole sono elencate nel piano 10 |
| 2026-12-12 | Nome dell'admin nei testi (D3) | Risposta dell'utente: resta **"l'admin"** in tutti i testi |
| 2026-12-12 | Carattere tipografico (D4) | Scelta delegata a Claude. Cambia la decisione del piano 8: è **ammesso un font con licenza libera** (per esempio SIL Open Font License), con i file salvati nel progetto (`static/fonts/`) insieme alla licenza e mai caricati da internet dalle pagine; al massimo due famiglie. Quale font, lo dice la direzione scelta dall'utente; se la direzione sta bene con i font di sistema, restano quelli |
| 2026-12-12 | Barra in alto (D5) | Risposta dell'utente: si può cambiare liberamente nel nuovo stile, purché restino le stesse pagine raggiungibili. Sostituisce la scelta "barra su due righe" presa da Claude da solo il 2026-12-12 |
| 2026-12-12 | File fuori da Git (D6) | Scelta delegata a Claude: `.claude/` e `.impeccable/` (file di lavoro di Impeccable: schede delle pagine, foto, pagine delle proposte) si aggiungono a `.gitignore`, così `.claude/settings.local.json` non può finire in Git per errore |
| 2026-12-12 | File di Impeccable in Git (D7) | Risposta dell'utente ("ok"): in Git vanno `PRODUCT.md` e, alla fine, `DESIGN.md`; i resoconti di Impeccable non si salvano in `.impeccable/`, il resoconto resta `piani/10-aspetto-revisione.md` |
| 2026-12-12 | Direzione del nuovo stile (piano 10, passo 1) | Scelta dall'utente sulla pagina delle proposte di Impeccable: **"Cartelli dei campi"**, come i cartelli in lamiera smaltata all'ingresso dei campi di una polisportiva di paese. Barra scura in alto su un fondo chiaro; ogni campo ha un colore pieno usato solo per lui (calcio verde, tennis terra rossa, pallacanestro arancio, bocce ocra) e un "cartello" in cima alla sua colonna con nome, durata e prezzo; blu solo per ciò che è del tesserato e per le sue azioni; strisce gialle e nere da transenna solo per i blocchi; ogni stato si riconosce anche senza colore. Caratteri Barlow e Barlow Condensed (licenza libera, salvati nel progetto, D4). Risposte date prima della scelta: circolo immaginato come una polisportiva di paese; lo stile non deve essere difficile da leggere né sembrare un portale commerciale; il calendario dà il carattere a tutto il sito |
| 2026-12-12 | Guida dello stile (D8) | Risposta dell'utente ("ok"): alla fine del lavoro 10 si scrive `DESIGN.md` (colori, caratteri, pulsanti, regole del sito) con `/impeccable document` |

## Ipotesi aperte

Da confermare prima di implementare le parti collegate.

Nessuna. L'ultima, la conservazione dei dati (RNF-06), è chiusa il 2026-12-12 (vedi sopra e `piani/09-privacy.md`).
