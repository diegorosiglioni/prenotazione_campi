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
| 2026-12-14 | Requisiti definitivi (lavoro 11) | `ASD-Richieste.md` (radice del progetto) è la versione corretta e definitiva dei requisiti. `requisiti-prenotazione-campi.md` è riscritto da lì; confronto, stime e decisioni D1–D28 in `piani/11-allineamento-requisiti.md`. Risposta dell'utente: "tutte come consigliato" |
| 2026-12-14 | Stack (D1) | Si **riscrive** con lo stack chiesto: FastAPI, PostgreSQL 18 con Alembic, Angular, tutto in Docker con un solo comando, test su PostgreSQL vero. In un lavoro successivo, con un piano per pezzo; il codice Django resta come riferimento finché quello nuovo non lo copre. Sostituisce la decisione "Stack" del 2026-10-20 |
| 2026-12-14 | ID dei requisiti (D2) | Gli ID ufficiali sono i REQ-… di `ASD-Richieste.md`. RF e RNF sono ritirati, mai riassegnati, con la tabella di corrispondenza in fondo ai requisiti. I test citano l'ID REQ (es. `test_req_book_05_...`) |
| 2026-12-14 | Decisioni superate (D3) | Le righe sopra restano come storia; quelle smentite dai nuovi requisiti sono elencate nella sezione "Decisioni superate dal 2026-12-14" |
| 2026-12-14 | Branch (D4) | Il lavoro dell'aspetto è salvato nel commit `b850d56` su `feature/aspetto`, non unito a `develop`; l'allineamento dei documenti si fa su `feature/requisiti-asd`, creato da `develop` |
| 2026-12-14 | Aspetto (D5) | Vale REQ-UI-16 (tema chiaro, verde, giallo, grigio, schede arrotondate, carattere di sistema). Il lavoro 10 ("Cartelli dei campi", su `feature/aspetto`) si chiude senza unirlo: non servono più le sue decisioni D1–D26 della revisione finale né `DESIGN.md` |
| 2026-12-14 | Foto dei campi e logo (D6) | Immagini provvisorie dichiarate come tali, da sostituire con foto e logo veri mandati dall'ASD. Supera la regola "niente foto inventate" della scheda `PRODUCT.md` (su `feature/aspetto`) |
| 2026-12-14 | Nome dell'ASD (D7) | «ASD Palle Girate» ovunque; «Pallegirate» di REQ-UI-16 è trattato come refuso |
| 2026-12-14 | Registro azioni (D8) | Tolto dai requisiti (escluso da `ASD-Richieste.md`, REQ-ROLE-01). Restano sulle prenotazioni autore e motivo di cancellazioni e condoni |
| 2026-12-14 | Revoca (D9) | "Revocato" è uno stato salvato: si accende quando una **nuova** penalità porta le penalità non annullate a 2 o più; si spegne con la riabilitazione oppure da solo quando un annullamento le porta sotto 2. L'avviso della 1ª penalità parte quando una nuova penalità lascia esattamente 1 penalità non annullata. Nessuna email per la revoca |
| 2026-12-14 | No-show già pagato (D10) | Dà comunque la penalità, senza debito; l'admin la può annullare subito, perché il pagamento c'è già |
| 2026-12-14 | Debito e penalità a tempo (D11) | Una prenotazione confermata diventa debito aperto all'inizio della sessione; la penalità parte se 24 ore dopo la fine non è pagata né condonata. Per una cancellazione tardiva vale la fine della sessione cancellata |
| 2026-12-14 | Accesso (D12) | Blocco di 15 minuti dopo il 5º errore in 15 minuti, contato per email anche sconosciuta; sessione di 12 ore dall'accesso; password: solo la lunghezza minima di 10 caratteri |
| 2026-12-14 | Password (D13) | Nessuna pagina per cambiare la password e nessun recupero autonomo: per una nuova password l'admin manda un nuovo codice di primo accesso |
| 2026-12-14 | Numero di tessera (D14) | Resta il formato attuale: lettere A–Z e cifre, da 1 a 20, salvato in maiuscolo, scritto dall'admin |
| 2026-12-14 | Inizio della tessera (D15) | Alla creazione l'admin indica la data di emissione, oggi come proposta o futura; il rinnovo parte sempre dal giorno del rinnovo |
| 2026-12-14 | Prezzi (D16) | Nessuna pagina dei prezzi per l'admin; le tariffe si cambiano solo con un intervento tecnico; il prezzo resta copiato sulla prenotazione |
| 2026-12-14 | Blocchi, disattivazione, campo attivo (D17) | Tolti tutti e tre: per la manutenzione l'admin riserva il campo a nome dell'ASD; al posto della disattivazione ci sono revoca e cancellazione dei dati; admin e controllo ingresso si gestiscono con il comando |
| 2026-12-14 | Regole non citate (D18) | RF-45 (nessuna modifica) e "un debito non impedisce di prenotare" non sono più requisiti a parte: seguono già dai nuovi (nessuna funzione di modifica; i debiti non sono tra le verifiche di REQ-BOOK-03) |
| 2026-12-14 | Ultima attività (D19) | La data più recente tra ultimo accesso, fine dell'ultima prenotazione (anche come beneficiario), ultimo rinnovo della tessera, ultimo pagamento, rimborso o condono |
| 2026-12-14 | Funzionamento locale (D20) | I requisiti descrivono solo la fase locale: tutto su `127.0.0.1`, HTTPS con certificato locale, email verso un server di posta locale (quale, da concordare con il codice). La messa online su un server è fuori da questa fase; `deploy.md` descrive il codice Django e resta come riferimento |
| 2026-12-14 | CI (D21) | Nessuna CI remota: nel lavoro sul codice si toglie GitHub Actions (`.github/workflows/tests.yml` e il badge del `README.md`); i test girano sul PC prima di ogni PR. GitHub resta per codice e PR |
| 2026-12-14 | Nomi (D22) | Nei documenti: socio, penalità, revoca, riabilitazione, amministratore, controllo ingresso, sessione. Nell'interfaccia l'admin risulta «admin» (REQ-ROLE-01) |
| 2026-12-14 | Incassato netto (D23) | Pagamenti delle prenotazioni più quote della tessera, meno rimborsi |
| 2026-12-14 | Dati di prova (D24) | Un secondo database nello stesso PostgreSQL, scelto dalla configurazione; il comando non parte sul database dei dati veri |
| 2026-12-14 | Pagina dopo l'accesso (D25) | Socio sulla Bacheca, admin sul Cruscotto, controllo ingresso sull'elenco del giorno |
| 2026-12-14 | Beneficiario (D26) | Si assegna una sola volta e solo prima dell'inizio; per cambiarlo si cancella e si riserva di nuovo. Una prenotazione fatta dall'admin per conto di un socio è del socio, che la cancella con le regole normali |
| 2026-12-14 | Penalità scadute (D27) | Si applicano quando servono (prima di prenotare, nelle consultazioni) e con un'operazione periodica, come chiede REQ-PEN-11 |
| 2026-12-14 | Ritardo e presenza (D28) | Il sistema non decide chi è in ritardo: lo decide chi sta all'ingresso. "Presente" si segna per tutto il giorno, anche dopo l'inizio, finché la prenotazione non è "non presente" |
| 2026-12-14 | Riscrittura: piano generale (lavoro 12) | Piano in `piani/12-riscrittura.md`, 9 pezzi in ordine, ognuno con il suo piano da approvare. Risposta dell'utente alle decisioni R1–R10: "tutte come consigliato" |
| 2026-12-14 | Riscrittura: cartelle e Django (R1, R2) | Nuovo codice nello stesso repository, in `backend/` e `frontend/`; il codice Django resta in radice come riferimento e si toglie nel pezzo 9 |
| 2026-12-14 | Lingue in Angular (R3) | Strumento ufficiale di Angular (`@angular/localize`), una versione del sito per lingua; il cambio di lingua ricarica la pagina e la scelta resta nel browser |
| 2026-12-14 | Accesso (R4, R5) | Cookie di sessione `HttpOnly`, `Secure`, `SameSite=Strict`, con il token salvato nel database solo come impronta; password con Argon2, con la libreria indicata dalla documentazione di FastAPI (verificata nel pezzo 1) |
| 2026-12-14 | Database (R6) | SQLAlchemy 2 con Alembic |
| 2026-12-14 | Operazioni periodiche (R7) | Worker Python scritto nel progetto, senza librerie: registro dell'ultima esecuzione nel database e recupero delle esecuzioni saltate |
| 2026-12-14 | Sviluppo sul PC (R8) | Sistema completo con `docker compose up --build`; per lavorare, backend da `.venv` e frontend con `npx ng serve` sul PC, contro il database in Docker |
| 2026-12-14 | Prove del frontend (R9) | Test dei componenti con lo strumento predefinito di Angular e prova nel browser con Claude in Chrome a fine pezzo; nessun framework di prove automatiche nel browser per ora |
| 2026-12-14 | Partenza del pezzo 1 (R10) | Prima si unisce `feature/requisiti-asd` a `develop` (PR, merge dell'utente); il pezzo 1 parte da `develop` |
| 2026-12-14 | Stack, rivista (D1 → b) | L'utente chiarisce: "mantenere il mio progetto ma aggiungere i nuovi requisiti". **Si tiene Django** (template lato server, HTMX, migrazioni di Django, PostgreSQL 18.6) e lo si adatta ai requisiti REQ un pezzo alla volta, partendo dal codice e dai test esistenti. È uno **scostamento** dai vincoli tecnici di `ASD-Richieste.md` (FastAPI, Angular, Alembic), scritto nei requisiti; va segnalato a chi ha scritto il file. Sostituisce la riga "Stack (D1)" sopra |
| 2026-12-14 | Riscrittura abbandonata | `piani/12-riscrittura.md` e le decisioni R1–R10 sono superati. Il pezzo 1 della riscrittura (`piani/12-1-base.md`, approvato con B1–B7) era iniziato ed è stato scartato senza commit; i file modificati sono tornati com'erano, i contenitori creati sono stati tolti e il database è tornato all'immagine 18.6 (403 test Django superati dopo). Le cartelle `backend/` e `frontend/` le ha cancellate l'utente, perché il controllo di sicurezza di Claude Code non permette a Claude di farlo |
| 2026-12-14 | Decisioni D2–D28 con Django | Restano valide: non dipendevano dallo stack, e le stime del lavoro 11 erano già fatte tenendo Django. D20 (solo funzionamento locale) e D21 (nessuna CI remota) confermate dall'utente; `.github/workflows/tests.yml` cancellato dall'utente con `git rm`; badge e riferimenti alla CI tolti dal `README.md` |
| 2026-12-14 | Tempo reale (REQ-TIME-07), da verificare nel codice Django | Scoperta del pezzo 1 scartato: in Python la differenza tra due orari con lo stesso fuso conta l'orologio a muro (la notte del cambio dell'ora 01:30 → 03:30 vale 2 ore invece di 1). Django legge gli orari dal database in UTC, quindi probabilmente non è toccato: da verificare con un test quando si adattano cancellazioni (2 ore) e penalità (24 ore) |
| 2026-12-14 | Adattamento: piano generale (lavoro 13) | Piano in `piani/13-adattamento.md`: 19 pezzi in ordine (A1), ognuno con il suo piano da approvare. Risposta dell'utente alle decisioni A1–A12, chieste anche a parte per A3 e A4: "fai quello che è più corretto". **Scelte prese da Claude su delega**: tutte le opzioni consigliate, che per A3 e A4 sono quelle che conservano codice e dati esistenti |
| 2026-12-14 | Branch e PR dell'adattamento (A2) | Il piano generale va in `develop` con una PR da `feature/adattamento-django`; ogni pezzo ha il suo branch `feature/adattamento-<n>-<nome>` da `develop` e la sua PR |
| 2026-12-14 | Socio e account (A3) | Resta un solo `accounts.User` con il ruolo (socio, admin, controllo ingresso); i dati da socio restano vuoti per admin e controllo ingresso, con vincoli nel database. Scostamento voluto dal modello dati concettuale dei requisiti, che separa "Socio" e "Account": stessi dati, una tabella invece di due |
| 2026-12-14 | Migrazioni e dati esistenti (A4) | Migrazioni nuove aggiunte a quelle esistenti, che convertono le righe già presenti; nessuna migrazione riscritta. Un dato obbligatorio che manca e non si può dedurre riceve un valore riconoscibile e non valido (per esempio `t001@esempio.invalid`), elencato nel piano del pezzo, da correggere a mano |
| 2026-12-14 | Aspetto (A5) | Base di REQ-UI-16 nel pezzo 3; da lì ogni pezzo scrive le sue pagine già nel nuovo aspetto |
| 2026-12-14 | Francese e tedesco (A6) | Scelta della lingua con 4 voci dal pezzo 3; traduzioni in francese e tedesco tutte insieme nel pezzo 18 (fino ad allora mostrano l'italiano); l'inglese si traduce in ogni pezzo. Traduzioni scritte da Claude, da far rileggere a chi conosce la lingua prima dell'apertura ai soci |
| 2026-12-14 | Email (A7) | Mailpit come contenitore in `compose.yaml` (versione verificata nel pezzo 2); invio con l'SMTP di Django, senza librerie nuove; coda delle email in una tabella del progetto |
| 2026-12-14 | Operazioni periodiche (A8) | Un solo comando lanciato ogni minuto da `scheduler`, che esegue le operazioni dovute in base all'ultima esecuzione salvata nel database e recupera quelle saltate (REQ-NFR-06) |
| 2026-12-14 | Denaro (A9) | Resta la tabella dei movimenti, con i soli tipi "pagamento" e "rimborso" e l'annullamento invece della cancellazione; prezzo dovuto e condono sulla prenotazione; quota della tessera in una tabella a parte |
| 2026-12-14 | Nomi nel codice (A10) | Il pezzo che riscrive una parte usa i nomi nuovi anche nel codice (`Strike` → `Penalty`, bloccato → revocato, tesserato → socio nei testi), rinominando le tabelle con una migrazione |
| 2026-12-14 | Foto e logo (A11) | File statici nel progetto, segnati come provvisori; nessuna pagina di caricamento e nessuna libreria per le immagini |
| 2026-12-14 | Test esistenti (A12) | I test delle funzioni tolte si tolgono con il codice, elencati nel piano del pezzo; quelli delle regole cambiate si riscrivono prima del codice come `test_req_...`; a fine pezzo si riporta il numero dei test prima e dopo, con il motivo |
| 2026-12-14 | Pezzo 1 dell'adattamento: piano (`piani/13-1-pulizia.md`) | Approvato dall'utente con le opzioni consigliate P1–P7 |
| 2026-12-14 | Tabella del registro azioni (P1) | L'app `audit` si toglie nel pezzo 1; una migrazione di `accounts` cancella la tabella `audit_actionlog` se c'è (e le righe di `audit` in `django_migrations`), così ogni database si pulisce con `migrate`. All'indietro non fa niente |
| 2026-12-14 | `User.is_active` (P2) | Resta solo come segno dell'account reso anonimo; restano i controlli che lo usano (accesso, elenco soci della prenotazione dell'admin, errore `account_inactive` con il testo «L'account non è più attivo.», promemoria). Si ripensa nel pezzo 17 |
| 2026-12-14 | Stato "Annullata dal sistema" (P3) | Nessuno lo crea più dal pezzo 1, ma stato, `system_reason`, `SystemReason`, vincolo e testo della notifica restano fino al pezzo 7, che converte tutti gli stati vecchi |
| 2026-12-14 | Informativa e registro (P4) | Nel pezzo 1 si tolgono le due frasi sul registro delle azioni e si aggiorna `PRIVACY_NOTICE_DATE`; il resto si rifà nel pezzo 17 |
| 2026-12-14 | Nomi dei test, chiarimento di A12 (P5) | Un test `test_rfNN_...` si rinomina `test_req_...` quando un pezzo tocca la **regola** che prova, non solo il suo file. Nel pezzo 1 cambiano nome solo i test di REQ-BOOK-06 e REQ-PEN-04 |
| 2026-12-14 | Test dell'assenza (P6) | Nessun test apposta per le funzioni tolte (non c'è un REQ da citare): l'assenza si controlla con una ricerca nel codice e con la prova nel browser |
| 2026-12-14 | Notifiche del blocco già salvate (P7) | Mostrano il testo nuovo, senza la frase sulle prenotazioni annullate: accettato, le notifiche interne spariscono nel pezzo 2 |

## Decisioni superate dal 2026-12-14

Smentite o rese inutili dai nuovi requisiti (decisione D3). Le righe originali sopra non si modificano. Dettagli in `piani/11-allineamento-requisiti.md`, sezione 4.

| Data originale | Tema | Stato | Cosa la sostituisce |
| --- | --- | --- | --- |
| 2026-10-20 | Stack; Dipendenze; Versioni (pezzo 1); HTMX; Architettura; Admin di Django; Tentativi di login | Restano | D1 rivista: si tiene Django |
| 2026-10-20 | Riepilogo incassi (RF-56) | Superata | REQ-DASH-02 |
| 2026-10-20, 2026-10-28 | Codice tessera (RF-31) | In parte | Non serve più per l'accesso (REQ-ACC-04); il formato resta (D14) |
| 2026-10-20 | Sblocco (RF-29) | Superata | REQ-PEN-06, REQ-PEN-08, D9 |
| 2026-10-20 | Admin e RF-44 | Superata | REQ-BOOK-06 |
| 2026-10-20 | Prenotazione attiva (RF-09) | Superata | REQ-BOOK-05 (attiva fino all'inizio) |
| 2026-10-20 | Cancellazione dell'admin (RF-17, RF-19) | Superata | REQ-ADM-01, REQ-BOOK-12 |
| 2026-10-20 | Motivo (RF-18) | Superata | REQ-CAN-05, REQ-ADM-02, REQ-PEN-10 |
| 2026-10-20 | Rimborsi (RF-48) | In parte | Resta il rimborso (REQ-REF-01); spariscono addebito dell'admin e annullamenti del sistema |
| 2026-10-20, 2026-10-28 | Disattivazione (RF-40); Riattivazione | Superate | D17 |
| 2026-10-20 | Strike su account bloccato (RF-28, RF-50) | In parte | Resta "nessun nuovo avviso" (REQ-PEN-09); un annullamento può ridare il diritto (REQ-PEN-08) |
| 2026-10-20, 2026-10-28, 2026-12-11 | Blocco campo; Blocchi dei campi; Messaggio del blocco del campo | Superate | D17 |
| 2026-10-20, 2026-10-28 | Sicurezza (RNF-05); Regole della password | Superate | REQ-ACC-05, REQ-ACC-06, D12 |
| 2026-10-20 | Formati (RNF-10), entrambe le righe | In parte | Stessi formati, anche in francese e tedesco (REQ-UI-11, REQ-UI-12) |
| 2026-10-20 | Prenotazioni da chiudere | Superata | Nessuna lista "da chiudere": le prenotazioni passate sono partite giocate |
| 2026-10-20, 2026-10-28, 2026-12-09 | Notifiche (RNF-02); Pezzo 3, 4 e 5: notifiche; Notifiche (tabella dei requisiti); Debito aperto e strike rimosso; Promemoria della tessera (RF-36); Pagina delle notifiche (RF-38) | Superate | Notifiche solo via email (REQ-NOT-01…11) |
| 2026-12-09 | Primo strike (RF-27) | In parte | La regola su quando parte l'avviso resta (D9) |
| 2026-10-20 | Movimenti | Da rivedere con il nuovo codice | Restano pagamento, rimborso, condono e quota; non più addebito dell'admin e saldo separato |
| 2026-10-20, 2026-12-12 | Responsive (RNF-01); Prove con altri browser | Superate | REQ-UI-09 (smartphone Android e iOS), REQ-UI-10 |
| 2026-10-20, 2026-12-09 | Job giornaliero (due righe) | Superate | Nessun invio automatico dei promemoria; operazioni periodiche di REQ-NFR-06 |
| 2026-10-20 | Backup del database | Superata | REQ-NFR-05 |
| 2026-10-20 | Traduzioni | In parte | Anche francese e tedesco |
| 2026-10-20 | CI | Superata | D21; la parte su GitHub e PR della riga "GitHub" resta |
| 2026-10-28, 2026-12-09, 2026-12-12 | Pezzo 2: perimetro (registro azioni); Registro degli annullamenti; Registro delle cancellazioni; Registro azioni e conservazione | Superate | D8 |
| 2026-10-28 | Creazione dell'admin (RF-01) | Superata | REQ-ACC-07, REQ-ROLE-02 |
| 2026-10-28 | Password temporanea (RF-32, RF-33) | Superata | REQ-ACC-02, REQ-ACC-03, D13 |
| 2026-10-28 | Lingua (RNF-02, RF-55) | Superata | REQ-UI-11 (lingua ricordata dal browser) |
| 2026-10-28, 2026-12-09 | Pagine del pezzo 2; Le mie prenotazioni (RF-12); Pagine delle cancellazioni; Pagine del pezzo 5; Prenotazione a nome di un tesserato | Superate | REQ-UI-14, REQ-UI-15, REQ-BOOK-08 |
| 2026-10-28 | Prezzi (RF-05) | Superata | D16 |
| 2026-10-28, 2026-12-09 | Prenotazione offerta (RF-23); Offerta cancellata dall'admin nelle ultime 2 ore | Superate | Riserva dell'ASD (REQ-BOOK-09) e condono (REQ-PAY-07) |
| 2026-10-28 | Calendario (RF-11) | In parte | Righe da 15 minuti restano; bacheca pubblica (REQ-UI-01…05), giornata dell'admin (REQ-DAY-01) |
| 2026-10-28 | Campo attivo | Superata | D17 |
| 2026-10-28 | Admin intestatario (`not_a_member`) | Superata | REQ-BOOK-09 |
| 2026-12-09 | Confine delle 2 ore (RF-15, RF-17) | In parte | Resta per il socio (REQ-CAN-02); per l'admin non serve più |
| 2026-12-09 | Errori delle cancellazioni; Coerenza dello storico (RF-20) | Da rivedere con il nuovo codice | Cambiano gli stati (REQ-BOOK-15) |
| 2026-12-09 | Motivo dell'admin (max 200) | Superata | 255 caratteri (REQ-ADM-02) |
| 2026-12-09 | Correzione dopo un saldo; Pagata e cancellata dall'admin con addebito; Correzione dell'esito | Superate | REQ-PAY-05, REQ-GATE-06 |
| 2026-12-09 | Configurazione di produzione | Superata | D20 |
| 2026-12-09, 2026-12-11 | Log degli errori; gunicorn; Hash delle password nei test; Date al limite nell'indirizzo | Restano | D1 rivista: si tiene Django |
| 2026-12-12 | Privacy (RNF-06, piano 9) | Superata | REQ-PRIV-01…08, D19 |
| 2026-10-28, 2026-12-12 | Aspetto delle pagine; Abbellimento del sito (piano 8); Barra in alto su due righe; e, su `feature/aspetto`, le decisioni del lavoro 10 (strumenti di design, `PRODUCT.md`, D1–D8 dell'aspetto, direzione "Cartelli dei campi", guida dello stile) | Superate | REQ-UI-16, D5 |

Restano valide, tra le altre: Lingue, Branch, Integrazione, Commit, Saldo parziale (RF-54, ora REQ-PAY-02), Finestra (RF-08, ora REQ-BOOK-04), Prezzi per tipo di campo, Strike che non si cancellano (ora penalità annullate), Ora corrente, Nomi dei test (con D2), Specifiche tecniche (un file e un piano per pezzo), Database di sviluppo, Messaggi del login (con l'email al posto del codice). I piani 1–9 restano come storia del lavoro fatto.

## Ipotesi aperte

Da confermare prima di implementare le parti collegate.

Nessuna ipotesi sulle regole. Dati da avere dall'ASD prima di aprire il sito ai soci: nome, indirizzo ed email del titolare per l'informativa (REQ-PRIV-01), foto dei campi e logo (REQ-UI-07, REQ-UI-08, D6).
