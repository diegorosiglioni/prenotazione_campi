# 13 – Adattamento del codice Django ai requisiti REQ: piano generale

14/12/2026 · branch `feature/adattamento-django` · piano **approvato**: decisioni A1–A12 prese (risposta dell'utente, chiesta anche a parte per A3 e A4: "fai quello che è più corretto"; Claude ha scelto le opzioni consigliate), registrate in `decisioni.md`

Il progetto resta in Django (D1 rivista) e si adatta ai requisiti di `requisiti-prenotazione-campi.md` (ID REQ-…) un pezzo alla volta. Questo file è il piano **generale**: in quali pezzi si divide il lavoro, in che ordine e con quali regole comuni. Ogni pezzo avrà poi il suo piano (`piani/13-1-….md`, `13-2-….md`, …) da approvare prima di scrivere codice. Il punto di partenza è la sezione 2 di `piani/11-allineamento-requisiti.md` (confronto per argomento e stima sul codice). **In questo lavoro non si modifica il codice.**

Glossario minimo:
- **Pezzo**: una parte del lavoro con un suo branch, un suo piano, i suoi test e una sua PR verso `develop`.
- **Migrazione**: file di Django che cambia la struttura del database (e, se serve, converte i dati già presenti) un passo alla volta.
- **Migrazione di dati**: migrazione che trasforma le righe esistenti (per esempio i vecchi stati delle prenotazioni nei nuovi).
- **Coda delle email (outbox)**: tabella in cui un servizio scrive l'email da mandare, nella stessa transazione dell'operazione; un'operazione periodica la spedisce dopo (REQ-NOT-05…07).
- **Operazione periodica**: un comando che il servizio `scheduler` lancia da solo a intervalli fissi (oggi `purge_old_data` ogni ora).
- **Mailpit**: piccolo server di posta che gira sul PC in Docker: riceve le email senza spedirle davvero e le mostra in una pagina web (D20).

## 1. Punto di partenza (verificato il 14/12/2026)

- Branch `feature/adattamento-django`, da `develop` dopo la PR #19; ultimo commit `9467ef5`; nessuna modifica in sospeso.
- Database di sviluppo in Docker "healthy"; **403 test superati** con `manage.py test --noinput`.
- App Django: `accounts` (utente unico con ruolo, login con codice tessera, privacy), `courts` (tipi di campo, campi, blocchi), `bookings` (prenotazioni con 8 stati, strike, movimenti di denaro, pagine del tesserato e dell'admin), `notifications` (notifiche dentro il sito, promemoria della tessera), `audit` (registro azioni), `common` (ora corrente, errori).
- Si possono tenere quasi senza cambiamenti: campi e tipi di campo, orari e passo di 15 minuti, vincolo di non sovrapposizione sullo stesso campo nel database, finestra di 14 giorni, ora corrente da `common.now()`, gestione degli errori con codice, calendario con HTMX come punto di partenza, file Docker.
- Da rifare in buona parte (stima del lavoro 11): account e accesso, stati ed esiti delle prenotazioni, pagamenti, penalità, notifiche, pagine dell'admin, privacy, aspetto.

## 2. Regole comuni a tutti i pezzi

1. **Branch e PR.** Ogni pezzo ha un branch `feature/adattamento-<n>-<nome>` creato da `develop` aggiornato e una PR verso `develop`; il merge lo fa l'utente (A2).
2. **Piano del pezzo.** File `piani/13-<n>-<nome>.md` con: requisiti coperti, cosa si toglie, cosa cambia nel modello dati e nelle migrazioni, servizi, pagine, test, decisioni con l'opzione consigliata. Niente codice prima dell'approvazione.
3. **Test prima del codice.** I test nuovi o riscritti citano l'ID REQ (`test_req_book_05_...`); i test `test_rfNN_...` del codice toccato si rinominano o si tolgono, con il motivo nel piano del pezzo (A12).
4. **Fine del pezzo.** Suite completa verde, `check`, `makemigrations --check --dry-run`, `migrate` sul database di sviluppo, traduzioni compilate senza voci vuote o "fuzzy", prova nel browser con Claude in Chrome quando cambiano le pagine. `specifiche-tecniche.md`, `CLAUDE.md` (stato e regole toccate) e `handoff.md` si aggiornano nello stesso pezzo.
5. **Perimetro.** Un pezzo fa solo quello che c'è nella sua riga della sezione 3. Se nel lavoro emerge una regola non scritta, ci si ferma e si chiede.

## 3. Pezzi, in ordine

Stime come nel lavoro 11 (piccola, media, grande): solo un'idea, non provate.

| N. | Pezzo | Cosa fa | Requisiti principali | Stima |
| --- | --- | --- | --- | --- |
| 1 | Pulizia di ciò che è escluso | Toglie: app `audit` e `log_action()` (D8); blocchi dei campi con pagina, vincolo e annullamenti (D17); campo attivo (D17); pagina dei prezzi (D16); riepilogo incassi del giorno (RF-56); disattivazione e riattivazione degli account (D17); `cancel_by_system()` e quindi l'annullamento automatico alla 2ª penalità; il vincolo "una persona, un campo alla volta" (RF-44). La pagina "Cambia password" resta fino al pezzo 5, perché oggi serve al primo accesso | REQ-BOOK-06, REQ-PEN-04 (nessun annullamento automatico), REQ-ROLE-01 (nessun registro) | Media, soprattutto codice e test che spariscono |
| 2 | Operazioni periodiche e coda delle email | Coda delle email nel database, invio verso Mailpit, nuovi tentativi, mittente e indirizzo del sito configurabili; comando unico delle operazioni periodiche con l'ultima esecuzione salvata, per recuperare quelle saltate (A7, A8). Toglie l'app `notifications` (pagina, contatore, testi) e `send_card_reminders` (RF-36); le due email già previste oggi come notifiche (cancellazione dell'admin, 1ª penalità) passano alla coda | REQ-NOT-01, 04…07, 10; REQ-NFR-06 | Grande |
| 3 | Aspetto di base | `base.html` e CSS secondo REQ-UI-16 (tema chiaro, verde, giallo, grigio, schede arrotondate, carattere di sistema); barra in alto con logo provvisorio, menu per ruolo e scelta della lingua; piè di pagina con privacy e «© anno ASD Palle Girate» (D7); impaginazione responsive di base. Lingua ricordata dal browser (cookie) invece che sull'utente. Le pagine esistenti prendono il nuovo aspetto dal CSS comune, senza essere rifatte (A5, A6) | REQ-UI-09…13, 16, 17; REQ-PRIV-01 (link da ogni pagina) | Media |
| 4 | Dati del socio, ruoli e accesso con email | Email obbligatoria, unica, in minuscolo; telefono visto solo dall'admin; 3 ruoli con login (socio, admin, controllo ingresso), più admin; comando per creare admin e controllo ingresso; login con email, blocco dopo 5 errori in 15 minuti per email, stesso messaggio per email sconosciuta e password sbagliata, sessione di 12 ore; pagina dopo l'accesso per ruolo; 404 per le prenotazioni altrui (A3, A4) | REQ-MEM-01…04; REQ-ACC-04, 05 (sessione), 06, 07, 08; REQ-ROLE-01…05 | Grande |
| 5 | Primo accesso con codice via email | L'admin crea socio e account insieme; codice monouso (salvato come impronta, 72 ore, uno nuovo annulla i vecchi) mandato per email; il codice nel link sta dopo `#` e lo legge un piccolo JavaScript; pagina di primo accesso con password di almeno 10 caratteri. Toglie la password temporanea e la pagina "Cambia password" (D13). Pulizia periodica di sessioni e codici scaduti | REQ-ACC-01, 02, 03, 05, 09; REQ-MEM-16 (nuovo codice); REQ-NOT-02 (primo accesso), 08, 09 | Media |
| 6 | Tessera annuale | Quota della tessera (5 €) al posto della data di scadenza scritta a mano; validità dalle 00:00 del giorno di emissione alle 23:59 del giorno prima dell'anniversario (29/2 → 28/2); data di emissione anche futura (D15); rinnovo con conferma, uno al giorno; messaggi «Tessera scaduta» e tessera non ancora iniziata; elenco delle tessere in scadenza nei 7 giorni con promemoria via email a mano | REQ-MEM-05…13; REQ-NOT-03 (promemoria); REQ-UI-19 (conferma del rinnovo) | Media |
| 7 | Stati della prenotazione | Da 8 stati a 3 (confermata, cancellata dal socio o dall'admin, non presente), con "pagato / non pagato" a parte; via Offerta, Non pagata, Annullata dal sistema e la lista "da chiudere"; attiva = confermata non ancora iniziata; anche l'admin rispetta il limite di 3; chi ha agito si salva come "socio" o "admin", non come persona; "Le mie prenotazioni" dalla più recente con le colonne nuove | REQ-BOOK-05, 07, 13, 14, 15; REQ-TIME-05, 06; REQ-NFR-01 (limite); REQ-ROLE-01 | Grande |
| 8 | Pagamenti, rimborsi e condono | Debito aperto dall'inizio della sessione (D11); pagamento anche in anticipo e ritorno a "non pagata" con i suoi limiti; elenco dei debiti dal più vecchio; condono con motivo; rimborsi. Movimenti di denaro solo "pagamento" e "rimborso" (A9) | REQ-PAY-01…07; REQ-REF-01, 02 | Media-grande |
| 9 | Cancellazioni | Il socio cancella anche nelle ultime 2 ore (prezzo dovuto, campo libero, avviso prima); motivo facoltativo fino a 255 caratteri; l'admin cancella solo prima dell'inizio e mai con addebito, motivo visibile al socio ed email; niente cancellazioni dopo l'inizio; pagine di conferma. Test del tempo reale al cambio dell'ora (`decisioni.md`, "Tempo reale") | REQ-CAN-01…05; REQ-ADM-01…05; REQ-BOOK-12; REQ-TIME-07; REQ-UI-19 | Media |
| 10 | Penalità e revoca | Strike → penalità (A10); penalità automatica 24 ore dopo la fine se il debito non è pagato né condonato, applicata "quando serve" e dall'operazione periodica (D11, D27); al massimo una per prenotazione anche con richieste simultanee; no-show già pagato (D10); revoca come stato salvato, riabilitazione che non azzera, ritorno automatico sotto la soglia (D9); annullamento dopo il pagamento; cancellazione in blocco delle future di un revocato con motivo «socio revocato» ed email | REQ-PEN-01…11; REQ-NFR-01 (doppia penalità); REQ-NOT-02 (1ª penalità) | Grande |
| 11 | Prenotazioni dell'admin e riserva dell'ASD | L'admin prenota per conto di un socio con le regole del socio; riserva a nome dell'ASD senza intestatario; beneficiario assegnato una volta, prima dell'inizio, con i suoi limiti e a suo carico; il beneficiario non la cancella (D26) | REQ-BOOK-08…11 | Media |
| 12 | Controllo ingresso | Elenco del giorno senza email né telefono; "presente" dal giorno stesso, anche dopo l'inizio, e si può togliere; "non presente" dall'inizio, con conferma; solo l'admin annulla un "non presente" (email «Penalità annullata»); riserve dell'ASD senza nomi e senza penalità (D28) | REQ-GATE-01…09; REQ-NOT-02 (penalità annullata); REQ-UI-19 | Media |
| 13 | Bacheca pubblica e prenotazione del socio | Bacheca senza accesso per qualsiasi data (oltre 14 giorni "non disponibile"); stati libero, prenotato, non disponibile; le proprie evidenziate; foto provvisorie in cima alle colonne e, su schermo stretto, un campo alla volta (A11); animazione iniziale; barra dei giorni; «Prenota» porta all'accesso chi non è entrato; riepilogo e prenotazione | REQ-UI-01…08, 15, 18; REQ-BOOK-01…04; REQ-TIME-01…04 | Media-grande |
| 14 | Giornata dell'admin | Griglia di un giorno (da 30 giorni prima a 14 dopo) con pannello laterale aggiornato con HTMX, esito chiaro e pulsanti disattivati finché la riga non è aggiornata | REQ-DAY-01…05 | Grande |
| 15 | Pagine Soci ed Email | Ricerca per tessera, elenco per cognome, filtri "con debiti" e "in scadenza"; scheda del socio con tutte le azioni; sollecito di pagamento; pagina "Email" con filtro e "rimanda"; menu dell'admin completo | REQ-MEM-14…16; REQ-NOT-03 (sollecito), 11; REQ-UI-14 | Media |
| 16 | Cruscotto | Oggi, soldi del mese (D23), soci, andamento con due grafici SVG scritti a mano, avvisi, link agli elenchi filtrati | REQ-DASH-01…08 | Grande |
| 17 | Privacy | Informativa con versione e titolare con indirizzo; conferma al primo accesso e a ogni nuova versione (senza, niente nuove prenotazioni); archiviazione dopo 24 mesi dall'ultima attività (D19) e anonimato dopo 10 anni; esportazione in JSON; cancellazione su richiesta; nessuna azione su archiviati e anonimi | REQ-PRIV-01…08; REQ-BOOK-03 (informativa confermata); REQ-UI-19 | Grande |
| 18 | Francese, tedesco e controllo responsive | Traduzioni complete in inglese, francese e tedesco; controllo di tutte le pagine su smartphone e, per l'admin, da 1280 px in su | REQ-UI-09, 10, 11 | Media |
| 19 | Funzionamento locale e operazioni | Tutto il sistema in Docker con un solo comando, solo su `127.0.0.1`, HTTPS con il certificato locale di Caddy, Mailpit; copia giornaliera del database e procedura di ripristino; dati di prova in un database separato (D24); prova di carico con circa 20 persone attive; guida completa; `deploy.md` segnato come "fase successiva" (D20) | REQ-NFR-02…05, 07, 08, 09 | Grande |

**Perché quest'ordine.**
- **Prima si toglie** (pezzo 1): ogni riga di codice tolta è una riga che i pezzi dopo non devono adattare, e i test che restano descrivono solo regole ancora valide.
- **Poi gli strumenti comuni** (2 e 3): coda delle email, operazioni periodiche e aspetto servono a quasi tutti i pezzi successivi; farli prima evita di scrivere due volte le stesse pagine e le stesse notifiche.
- **Poi i dati di base** (4–8): socio e account, tessera, stati e pagamenti sono letti da tutto il resto; cambiarli presto vuol dire che le regole costruite sopra nascono già sul modello giusto.
- **Poi le regole** (9–12), **poi le pagine nuove** (13–16), che mostrano dati ormai stabili.
- **Privacy, lingue e operazioni alla fine** (17–19): esportazione e archiviazione devono conoscere tutti i dati definitivi; le traduzioni si fanno una volta sola sui testi definitivi; la messa in Docker completa riguarda il sistema finito.
- Tra un pezzo e l'altro il sito resta funzionante, ma per un po' è un misto di regole vecchie e nuove (per esempio, dopo il pezzo 1 e prima del pezzo 10 il 2° strike blocca senza annullare le prenotazioni). Non è un problema finché il sito non è aperto ai soci.

## 4. Copertura dei requisiti

Ogni gruppo di REQ-… compare in almeno un pezzo:

| Gruppo | Pezzi |
| --- | --- |
| REQ-TIME-01…07 | 13 (01–04), 7 (05, 06), 9 (07) |
| REQ-ROLE-01…05 | 4, 1 e 7 (01) |
| REQ-MEM-01…16 | 4 (01–04), 6 (05–13), 15 (14–16), 5 (16, nuovo codice) |
| REQ-ACC-01…09 | 4 (04–08), 5 (01–03, 05, 09) |
| REQ-BOOK-01…15 | 13 (01–04), 7 (05, 07, 13–15), 1 (06), 11 (08–11), 9 (12) |
| REQ-CAN-01…05, REQ-ADM-01…05 | 9 |
| REQ-DAY-01…05 | 14 |
| REQ-GATE-01…09 | 12 |
| REQ-PAY-01…07, REQ-REF-01, 02 | 8 |
| REQ-PEN-01…11 | 10 (04 anche nel 1) |
| REQ-NOT-01…11 | 2 (01, 04–07, 10), 5 (02, 08, 09), 9, 10, 12 (02), 6 e 15 (03), 15 (11) |
| REQ-DASH-01…08 | 16 |
| REQ-PRIV-01…08 | 17 (01 anche nel 3) |
| REQ-UI-01…19 | 13 (01–08, 15, 18), 3 e 18 (09–13, 16, 17), 15 (14), 6, 9, 12, 17 (19) |
| REQ-NFR-01…09 | 7 e 10 (01), 2 (06), 19 (02–05, 07–09) |

Alla fine di ogni pezzo si controlla con una ricerca sui nomi dei test quali REQ-… hanno già un test; alla fine del pezzo 19 l'elenco dei REQ-… senza test deve essere vuoto (o motivato riga per riga, per esempio i requisiti di documentazione).

## 5. Decisioni da prendere

Ogni punto ha un'opzione consigliata. **A3 e A4 hanno conseguenze grosse su tutto il lavoro: vanno confermate a parte**, anche se per le altre basta "come consigliato".

**A1 – Divisione e ordine dei pezzi.**
- **a) I 19 pezzi della sezione 3, in quell'ordine (consigliata).** Un pezzo si può ancora dividere nel suo piano, se risulta troppo grande.
- b) Un altro ordine (indicare quale), per esempio la bacheca pubblica subito dopo gli stati.

**A2 – Branch e PR.**
- **a) (consigliata)** Questo piano va in `develop` con una PR da `feature/adattamento-django`; ogni pezzo ha poi il suo branch da `develop` e la sua PR, come per i pezzi 1–9.
- b) Tutti i pezzi su `feature/adattamento-django`, con un'unica PR alla fine. Sconsigliata: una PR enorme, difficile da controllare.

**A3 – Socio e account: una tabella o due. (Grossa: confermala a parte.)** Il modello dati concettuale dei requisiti separa "Socio" (dati della persona e della tessera) da "Account" (email, password, ruolo); oggi c'è un solo `accounts.User` con il ruolo, e tutte le prenotazioni, gli strike e i movimenti puntano lì.
- **a) Tenere un solo `User` (consigliata)**: si aggiungono il ruolo "controllo ingresso" e i campi nuovi; i dati da socio (numero di tessera, tessera, revoca, informativa) restano vuoti per admin e controllo ingresso, con vincoli nel database come oggi. All'archiviazione (REQ-PRIV-03) si tolgono email, telefono e password, e restano nome, cognome e tessera. Conserva quasi tutto il codice e i test che puntano a `User`.
- b) Due tabelle `Member` e `User`, come il modello concettuale: più fedele al disegno, ma prenotazioni, penalità, movimenti, servizi, pagine e la maggior parte dei test vanno ricollegati a `Member`. È quasi una riscrittura della parte dati.

**A4 – Migrazioni e dati già nel database. (Grossa: confermala a parte.)** Oggi ci sono 8 migrazioni e un database di sviluppo con dati di prova (admin `DIEGO`, tesserati `T001` e `T002`, prenotazioni, debiti e strike).
- **a) Migrazioni nuove che si aggiungono a quelle esistenti e convertono i dati che ci sono (consigliata)**: ogni pezzo scrive come trasformare le righe vecchie (per esempio "Pagata" → confermata e pagata, "Offerta" → confermata con condono, data di scadenza → quota della tessera). Dove un dato obbligatorio manca e non si può dedurre (per esempio l'email di un tesserato), la migrazione mette un valore riconoscibile e non valido, come `t001@esempio.invalid`, elencato nel piano del pezzo, che l'admin corregge. Non si perde niente e `migrate` funziona su qualsiasi database; costa un po' più di lavoro in ogni pezzo.
- b) Migrazioni nuove che **non** convertono i dati: il database di sviluppo si svuota una volta (lo fa l'utente) e si riempie di nuovo a mano, poi con il comando dei dati di prova del pezzo 19. Meno lavoro, ma i dati di prova attuali si perdono.
- c) Rifare tutte le migrazioni da zero. Sconsigliata: riscrive la storia delle migrazioni e obbliga comunque a svuotare il database.

**A5 – Quando rifare l'aspetto (REQ-UI-16).**
- **a) Base nel pezzo 3, poi ogni pezzo scrive le sue pagine già nel nuovo aspetto (consigliata)**: nessuna pagina rifatta due volte; le pagine vecchie intanto prendono colori e caratteri dal CSS comune.
- b) Tutto alla fine: le pagine nuove nascono con l'aspetto vecchio e si ritoccano dopo.

**A6 – Francese e tedesco (REQ-UI-11).**
- **a) Scelta della lingua con 4 voci dal pezzo 3; traduzioni in francese e tedesco tutte insieme nel pezzo 18 (consigliata)**: molti testi di oggi spariscono nei pezzi 1–17, quindi tradurli prima sarebbe lavoro buttato. Fino al pezzo 18 francese e tedesco mostrano l'italiano. L'inglese si traduce in ogni pezzo, come oggi. Le traduzioni le scrive Claude; prima di aprire il sito andrebbero rilette da chi conosce la lingua.
- b) Ogni pezzo traduce i suoi testi in tutte e 3 le lingue.

**A7 – Email.**
- **a) (consigliata)** Mailpit come contenitore in `compose.yaml` (immagine nuova: versione verificata sulla documentazione ufficiale nel pezzo 2); invio con gli strumenti di Django (SMTP), senza librerie Python nuove; coda in una tabella nostra, spedita dall'operazione periodica (A8).
- b) Un'altra soluzione (per esempio una libreria di code come Celery). Sconsigliata: dipendenze e servizi in più per una ventina di email al giorno.

**A8 – Operazioni periodiche (REQ-NFR-06).**
- **a) (consigliata)** Un solo comando (per esempio `run_jobs`) che `scheduler` lancia ogni minuto: decide da solo cosa è "dovuto" guardando, in una tabella, l'ultima esecuzione di ogni operazione (email ogni minuto, penalità scadute ogni pochi minuti, pulizia e conservazione ogni ora o ogni giorno). Così al riavvio recupera quelle saltate. Sostituisce il ciclo di `docker/scheduler.sh` di oggi.
- b) Tenere il ciclo di oggi con un comando per operazione, senza tabella. Non recupera bene un'esecuzione saltata.

**A9 – Denaro.**
- **a) (consigliata)** Si tiene la tabella dei movimenti (con l'annullamento invece della cancellazione), ma con due soli tipi, "pagamento" e "rimborso"; spariscono "addebito" e "saldo". Il prezzo dovuto si legge dalla prenotazione (partita giocata, cancellazione tardiva, non presente); il condono sta sulla prenotazione (motivo e data); la quota della tessera ha la sua tabella (pezzo 6). La regola di `CLAUDE.md` resta: debiti e rimborsi si calcolano dai dati validi, mai salvati a parte.
- b) Tutto sulla prenotazione (pagata il, rimborsata il), senza tabella dei movimenti: più semplice, ma si perde la storia delle correzioni dei pagamenti (REQ-PAY-05).

**A10 – Nomi nel codice.**
- **a) (consigliata)** Nel pezzo che riscrive una parte si usano i nomi nuovi anche nel codice: `Strike` → `Penalty`, "bloccato" → "revocato", "tesserato" → "socio" nei testi dell'interfaccia. Le tabelle si rinominano con una migrazione, senza perdere dati.
- b) Tenere i nomi vecchi nel codice e quelli nuovi solo nei documenti e nell'interfaccia.

**A11 – Foto dei campi e logo (D6).**
- **a) (consigliata)** File statici nel progetto, uno per campo più il logo, segnati come provvisori e sostituiti a mano quando l'ASD manda le foto vere. Nessuna pagina per caricarle e nessuna libreria per le immagini.
- b) Foto caricate dall'admin: serve la libreria Pillow e una pagina che i requisiti non chiedono.

**A12 – Test esistenti.**
- **a) (consigliata)** I test delle funzioni tolte si tolgono nello stesso commit del codice, con l'elenco nel piano del pezzo; quelli delle regole cambiate si riscrivono prima del codice con il nome `test_req_...`; quelli delle regole uguali si rinominano quando si tocca il loro file. A fine pezzo si riporta il numero dei test (prima e dopo) e il perché della differenza.
- b) Lasciare i test vecchi con i loro nomi finché passano.

## 6. Prossimi passi

1. ~~Risposte dell'utente~~ (fatto: opzioni consigliate, registrate in `decisioni.md`).
2. Commit di questo piano e PR verso `develop`, su richiesta.
3. Piano del pezzo 1 (`piani/13-1-pulizia.md`) su `feature/adattamento-1-pulizia`, da approvare prima del codice.
