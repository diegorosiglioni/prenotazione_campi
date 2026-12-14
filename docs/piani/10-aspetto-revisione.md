# Revisione 10 – Aspetto con Impeccable: criticità e decisioni da prendere

12/12/2026 · branch `feature/aspetto` · decisioni prese il 12/12/2026 (sezione 2); piano in `10-aspetto.md`

Risultato della revisione senza modifiche (critique e audit di Impeccable) di tre pagine viste dal tesserato: login, calendario, "Le mie prenotazioni" (più uno sguardo al riepilogo della prenotazione). Serve come base per il piano `10-aspetto.md`, che si scrive dopo le risposte alla sezione 2.

Glossario minimo:
- **Fuoco**: il bordo che mostra dove si è quando si usa la tastiera (Tab).
- **Contrasto**: quanto un colore si distingue dall'altro. Testo normale: almeno 4,5 a 1; bordi dei campi e altri elementi non di testo: almeno 3 a 1 (regole WCAG AA).
- **Lettore di schermo**: programma che legge la pagina ad alta voce a chi non vede.
- **HTMX**: la piccola libreria che cambia il giorno del calendario senza ricaricare tutta la pagina.
- **Priorità**: P0 blocca il lavoro; P1 crea difficoltà serie (da correggere prima dell'uso vero); P2 fastidio con un modo per aggirarlo; P3 rifinitura.

## 1. Come è stata fatta

- **Strumenti:** Impeccable (`/impeccable init`, `critique`, `audit`), con la scheda del prodotto `PRODUCT.md` scritta dalle risposte dell'utente.
- **Due valutazioni separate**, fatte da due sotto-agenti uno dopo l'altro (stesso Chrome, stesso login):
  - **A, giudizio di design:** lettura dei template e del CSS, pagine guardate nel browser come T001.
  - **B, rilevatore e misure:** rilevatore automatico di Impeccable sui template e nelle pagine aperte, poi misure di contrasto, fuoco, dimensioni e struttura nel browser.
- **Browser:** Claude in Chrome, finestra di circa 1536×826 punti (la richiesta di 1280×800 non è stata applicata dal browser), server di sviluppo, 12/12/2026 verso le 18.
- **Limiti:**
  - nei dati di prova non ci sono prenotazioni future né blocchi dal 5/12 al 31/12: le celle "occupato", "tua" e "bloccato" non si sono viste, e i punti che le riguardano vengono dal codice (colonna "Visto" = "codice");
  - nessun modulo che cambia dati è stato inviato; nessuna prova con password sbagliata (conterebbe per il blocco del login);
  - i resoconti di Impeccable non sono stati salvati in `.impeccable/` (vedi decisione D7).
- **Rilevatore automatico:** 0 segnalazioni, sia sui file sia nelle pagine. Non vuol dire "tutto a posto": sui template non legge il CSS (non capisce `{% static %}`) e non controlla fuoco, colori tra stati e comportamento dell'HTMX. Tutti i problemi qui sotto vengono dal giudizio e dalle misure fatte a mano.

### Punteggi

**Critique: 23 su 40, "accettabile"** (10 criteri di usabilità, le euristiche di Nielsen, da 0 a 4).

| # | Criterio | Voto | Punti che fanno salire il voto |
|---|---|---|---|
| 1 | Si capisce cosa succede | 2 | F3, F2, F16, F22, F35 |
| 2 | Parole del mondo reale | 3 | F37, F5, F30 |
| 3 | Libertà di tornare indietro | 3 | F2, F14 |
| 4 | Coerenza | 2 | F7, F25, F23, F8, F18 |
| 5 | Prevenire gli errori | 2 | F4, F3, F2 |
| 6 | Riconoscere invece di ricordare | 2 | F5, F10, F22 |
| 7 | Efficienza | 2 | F1, F14, F41 |
| 8 | Essenzialità | 3 | F1, F9, F11 |
| 9 | Uscire dagli errori | 3 | F20, F37 |
| 10 | Aiuto | 1 | F17, F29 |

**Audit tecnico: 11 su 16.**

| Aspetto | Voto | Nota |
|---|---|---|
| Accessibilità | 2 | Fuoco invisibile nella barra, bordi dei campi troppo chiari, fuoco perso dopo il cambio di giorno, nessun "Vai al contenuto" |
| Prestazioni | 4 | Un CSS piccolo, nessuna immagine, solo HTMX |
| Colori in variabili | 2 | Circa 15 colori scritti direttamente nel CSS invece che nelle variabili; tema scuro fuori perimetro |
| Layout per telefoni | — | Fuori dai requisiti (RNF-01), non contato |
| Coerenza del codice | 3 | Piccole differenze (etichette con i due punti, "Cancella" in due forme) |

### Giudizio generale

- **Aspetto "da AI"? In parte.** Barra verde, schede bianche, tabelle grigie, pulsanti verde/grigio/rosso: uno schema da gestionale generico, che con un altro nome potrebbe prenotare aule o ambulatori. Le regole del circolo (durata diversa per campo, 14 giorni, 3 prenotazioni attive, cancellazione gratis fino a 2 ore prima, contanti in sede) ci sono, ma il tesserato le scopre solo quando sbaglia.
- **Cosa funziona:** messaggi d'errore chiari e legati alla regola; riepilogo onesto prima di confermare e pagina di cancellazione con l'avviso; stile sobrio e coerente; nessun contenuto inventato.
- **Momento più debole:** il calendario di oggi (righe grigie vuote del mattino, poi un muro di "Prenota" tutti uguali).
- **Momento più delicato:** il riepilogo, dove si conferma senza sapere fino a quando si può cancellare.

## 2. Decisioni da prendere

Rispondere con il numero; "ok" accetta la scelta consigliata. Le risposte vanno poi in `decisioni.md`.

| N. | Domanda | Scelte | Consigliata | Stato |
|---|---|---|---|---|
| D1 | Quanto cambiare l'aspetto? | a) **Rifinitura**: stessa struttura, più carattere dato dal calendario e dalle regole del circolo; b) nuovo stile completo (`/impeccable shape`, poi un nuovo sistema grafico); c) solo correzioni (pacchetti A e B) | a) Per un sito "di lavoro" il familiare è un pregio; i problemi trovati sono di uso più che di stile | Decisa (vedi sotto) |
| D2 | Quali pacchetti (sezione 3) in questo lavoro? | a) A, B, D, E ora e C in un lavoro a parte; b) tutti insieme; c) solo A e B | a) C cambia testi e comportamenti, non solo l'aspetto: meglio separarlo | Decisa (vedi sotto) |
| D3 | Come chiamare l'admin nei testi per i tesserati ("rivolgiti all'admin", "dall'admin")? | a) "il gestore"; b) "il bar"; c) lasciare "l'admin" | a) È chiaro per tutti e vale anche se l'account lo usa il bar | Decisa (vedi sotto) |
| D4 | Carattere tipografico | a) restano i font di sistema (decisione del piano 8); b) un font con licenza libera salvato nel progetto, non scaricato da internet (cambia la decisione del piano 8) | a) Nessun file nuovo da gestire; il carattere si dà con dimensioni e pesi | Decisa (vedi sotto) |
| D5 | Barra in alto su due righe (scelta presa da Claude da solo nel piano 8) | a) confermarla, con le modifiche del pacchetto E; b) rivederla | a) | Decisa (vedi sotto) |
| D6 | La cartella `.claude/` compare sempre in `git status` | a) aggiungere `.claude/` a `.gitignore`; b) lasciare così | a) Così `settings.local.json` non può finire in Git per errore | Decisa (vedi sotto) |
| D7 | File di Impeccable in Git | a) mettere in Git `PRODUCT.md`; non salvare i resoconti in `.impeccable/critique/` e tenere questo file come resoconto; b) salvare anche i resoconti | a) Il programma di Impeccable si collega al suo sito e non è stato verificato se il salvataggio invii il testo dei resoconti fuori dal PC | Decisa (vedi sotto) |
| D8 | Alla fine del lavoro | a) `/impeccable document` per scrivere `DESIGN.md` (colori, pulsanti, regole del sito); b) niente | a) I prossimi lavori restano coerenti | Decisa (vedi sotto) |

### Risposte dell'utente (12/12/2026)

Registrate anche in `decisioni.md`.

| N. | Risposta | Cosa vuol dire per il lavoro |
|---|---|---|
| D1 | b) "il funzionamento rimane lo stesso, il design e tutto il resto possiamo cambiarlo" | Nuovo stile completo, scelto dall'utente tra le proposte di Impeccable; regole e funzioni invariate |
| D2 | delegata a Claude ("decidi te", requisiti invariati) | A, B, D, E ora, su tutte le pagine; C fuori, perché cambia testi e comportamenti |
| D3 | c) "admin" | I testi continuano a dire "l'admin" |
| D4 | delegata a Claude | Ammesso un font con licenza libera salvato nel progetto (al massimo due famiglie); lo decide la direzione scelta |
| D5 | "puoi cambiarla come vuoi", requisiti invariati | Barra rifatta nel nuovo stile, con le stesse pagine raggiungibili |
| D6 | delegata a Claude | `.claude/` e `.impeccable/` in `.gitignore` |
| D7 | a) ok | In Git `PRODUCT.md` (e alla fine `DESIGN.md`), niente resoconti in `.impeccable/` |
| D8 | a) ok | `DESIGN.md` alla fine del lavoro |

## 3. Pacchetti di lavoro proposti

Un commit per pacchetto, test prima del codice, traduzioni inglesi, prova nel browser alla fine. Nessuna regola nuova: dove un punto cambia un comportamento lo si dice.

| Pacchetto | Contenuto | Punti |
|---|---|---|
| **A. Accessibilità** (CSS e template) | Fuoco visibile nella barra e nei campi; bordi dei campi più scuri; "Vai al contenuto"; fuoco che resta dopo il cambio di giorno; "Prenota" letto con campo e ora; nome del sito nei titoli; dimensione del testo che rispetta il browser; etichette dei due menu | F6, F7, U1–U7 |
| **B. Calendario leggibile** | Campo data che cambia giorno solo con "Vai", con le date possibili limitate; ore passate di oggi raccolte in una riga; intestazione fissa con durata e prezzo; prenotazione come un blocco unico; colori degli stati più distinti; cella intera cliccabile e testo più grande; ore intere marcate; "Oggi" e "(oggi)"; navigazione dei giorni ferma; legenda chiara; colori del calendario nelle variabili | F1–F3, F5, F8–F14, F38–F40, U9, U10 |
| **C. Regole spiegate al momento giusto** (testi e comportamenti) | Nel riepilogo, fino a quando si cancella gratis e quante prenotazioni attive restano; "Attive: 1 su 3" e riga del debito; avviso al posto dei "Prenota" per chi non può prenotare; "Conferma" nascosto dopo gli errori senza rimedio; pagina vuota con link al calendario; aiuto nel login; parola al posto di "admin"; lingue scritte nella propria lingua; "Sei uscito" | F4, F17–F22, F28–F32, F35, F37 |
| **D. "Le mie prenotazioni" ordinate** | Stato scritto una volta sola e senza contraddizioni; prezzo attenuato sulle cancellate; "Cancella" con lo stesso aspetto; colonne allineate; nome della colonna delle azioni | F23–F26, U8 |
| **E. Barra in alto** | Nome del sito che porta al calendario; "Cambia password" solo in "Il mio account"; numero delle notifiche in evidenza; scheda giusta evidenziata anche nel riepilogo e nella cancellazione | F16, F33, F34, F36 |
| **Fuori da questo lavoro** (salvo richiesta) | Prenotazioni passate a pagine; scorciatoie "Mattina · Pomeriggio · Sera"; cancellare dal calendario; layout per telefoni (RNF-01); tema scuro | F15, F27, F41 |

## 4. Tutte le criticità

Colonne: **P** priorità; **Visto** = "browser" se osservato nelle pagine, "codice" se ricavato dai file; **Pac.** pacchetto della sezione 3.

### 4.1 Calendario (`bookings/templates/bookings/_calendar.html`, `bookings/calendar.py`, `static/css/site.css`)

| ID | P | Visto | Problema | Correzione proposta | Pac. |
|---|---|---|---|---|---|
| F1 | P1 | browser | Oggi il calendario parte sempre dalle 8:00: alle 18 le prime 41 righe sono celle grigie vuote e il primo "Prenota" (18:15) è circa 1.400 punti più in basso. Sembra vuoto o rotto | Raccogliere le ore passate in una riga ("08:00–18:00 · passato") oppure portare la pagina all'ora attuale con una linea "adesso" | B |
| F2 | P1 | browser | Il campo "Vai al giorno" ricarica il calendario a ogni tasto (`hx-trigger="change, submit"`): scrivendo "20" si è arrivati al 02/12, corretto in 12/12; l'indirizzo diceva una data e la pagina un'altra | Cambiare giorno solo con "Vai" (invio del modulo); non sostituire il campo mentre si scrive | B |
| F3 | P1 | browser | Date fuori dai 14 giorni corrette senza dirlo: 15/01/2027 mostra il 26/12, una data passata mostra oggi. Il campo data non ha limiti `min`/`max` | Limiti sul campo; quando la data è stata corretta, un avviso ("Si può prenotare fino a sabato 26/12/2026: ti mostro quel giorno") | B |
| F4 | P1 | codice | Chi è bloccato, ha la tessera scaduta o ha già 3 prenotazioni attive vede comunque tutti i "Prenota" e lo scopre solo premendo "Conferma" | Un avviso sopra il calendario e niente link "Prenota" (stesse condizioni che il server controlla già). **Cambia un comportamento** | C |
| F5 | P1 | browser | Durata e prezzo non compaiono nel calendario: "Prenota" sul calcio alle 18:15 prenota 18:15–19:45 a € 60,00, ma si scopre solo nel riepilogo | Intestazione del campo come "Calcio · 1 h 30 · € 60,00" | B |
| F6 | P1 | browser | Fino a 283 link chiamati tutti "Prenota", senza campo né ora per il lettore di schermo; nessun "Vai al contenuto"; tabella senza titolo (`caption`) né indicazione delle intestazioni (`scope`) | Testo nascosto con campo e ora ("Prenota Calcio 10:00–11:30"), titolo della tabella con la data, `scope` sulle intestazioni | A |
| F8 | P2 | browser | I quadratini della legenda (14 px, bordo, angoli arrotondati, bianco per "Libero") sembrano caselle da spuntare | Campioni rettangolari uguali alle celle vere | B |
| F9 | P2 | browser | Celle libere dove uno slot non può iniziare (calcio dopo le 21:30, tutti dopo le 22:00, buchi troppo corti) uguali a "Libero" ma senza link e senza spiegazione | Aspetto "non prenotabile" distinto, con spiegazione al passaggio del mouse o nella legenda | B |
| F10 | P2 | browser | L'intestazione con i nomi dei campi non resta in alto su una tabella alta circa 2.000 punti: verso sera non si sa più quale colonna è quale campo | Intestazione fissa scorrendo (`position: sticky`) | B |
| F11 | P2 | browser (misure) | Colori degli stati quasi uguali: occupato contro tuo 1,04 a 1, occupato contro passato 1,09, tutti tra 1,14 e 1,32 contro il bianco. Le righe dopo la prima di una prenotazione e le celle passate non hanno testo: lo stato si capisce solo dal colore | Riempimenti più decisi, bordo a sinistra per "tua" e "occupato", un segno o un testo per ogni stato | B |
| F12 | P2 | codice | Una prenotazione di 90 minuti è disegnata come 6 celle separate con il testo solo nella prima: non si legge come un blocco | Cella unica alta quanto la prenotazione (`rowspan`) con l'orario "10:00–11:30" | B |
| F13 | P2 | browser | La data al centro si sposta di circa 110 punti perché "Giorno prima" manca oggi e "Giorno dopo" manca l'ultimo giorno | Tenere sempre il posto dei due link, disattivati quando non servono | B |
| F14 | P2 | browser | Nessun pulsante "Oggi", nessun "(oggi)/(domani)", nessuna indicazione dei giorni prenotabili | Pulsante "Oggi", "(oggi)" accanto alla data, riga "Prenotabile fino a sabato 26/12/2026" | B |
| F15 | P3 | codice | "La tua prenotazione" nel calendario è solo testo: non porta alla cancellazione | Link a "Le mie prenotazioni" o alla cancellazione | Fuori |
| F38 | P3 | browser | "Sabato 12/12/2026" senza riferimento a oggi (parte di F14) | "(oggi)", "(domani)" | B |
| F39 | P2 | browser (misure) | Testo del calendario 13,2 punti; si clicca solo sulla parola "Prenota" (45×18 punti), non sulla cella. Passa la regola minima solo grazie alla distanza tra le righe | Link che riempie la cella, testo almeno 0,95 em | B |
| F40 | P3 | browser | 60 righe tutte uguali: le ore intere non si distinguono, trovare le 19:00 costa fatica | Ore intere in grassetto e linea più marcata | B |
| F41 | P2 | browser | "Il tennis è libero giovedì sera?" richiede 5 "Giorno dopo" (o il campo data difettoso) e uno scorrimento lungo | Scorciatoie "Mattina · Pomeriggio · Sera" | Fuori |

### 4.2 Riepilogo della prenotazione (`bookings/templates/bookings/confirm.html`)

| ID | P | Visto | Problema | Correzione proposta | Pac. |
|---|---|---|---|---|---|
| F17 | P1 | browser | Al momento di confermare non si dice cosa succede dopo: cancellazione gratis fino a 2 ore prima, quante prenotazioni attive restano, cosa costa non presentarsi | Una o due righe sotto il prezzo: "Puoi cancellare gratis fino alle 08:00 di domenica 13/12" e "Sarà la tua 1ª prenotazione attiva su 3" | C |
| F18 | P2 | browser | Riepilogo e pulsante in due riquadri di larghezza diversa; "Conferma" isolato; "Torna al calendario" staccato sotto | Un solo riquadro: riepilogo, poi "Conferma prenotazione" e "Torna al calendario" affiancati | C |
| F19 | P3 | browser | La durata non è scritta: va calcolata da inizio e fine | "10:00–11:30 (1 h 30 min)" | C |
| F20 | P2 | codice | Dopo un errore che non si risolve riprovando (slot occupato, limite raggiunto, tessera scaduta, account bloccato) "Conferma" resta attivo e manca un link alla soluzione | Nascondere "Conferma" in quei casi; link adatto ("Vedi le tue prenotazioni", "Scegli un altro orario") | C |

### 4.3 Le mie prenotazioni (`my_bookings.html`, `_booking_table.html`, `_cancellation.html`)

| ID | P | Visto | Problema | Correzione proposta | Pac. |
|---|---|---|---|---|---|
| F21 | P2 | browser | "Nessuna prenotazione." sotto "Prossime" non porta da nessuna parte | "Non hai prenotazioni in programma." con il link "Prenota dal calendario" | C |
| F22 | P2 | browser | Nessun contatore del limite RF-09: per sapere se si può prenotare ancora bisogna contare le righe | "Prenotazioni attive: 1 su 3" sotto il titolo | C |
| F23 | P2 | browser | Stato e dettaglio si ripetono e si contraddicono: "Cancellata dall'admin" seguito da "… · dall'admin · «Non avvisato»"; una riga "Cancellata" seguita da "… · dall'admin" | Stato scritto una sola volta, poi quando e perché; etichetta coerente con chi ha cancellato | D |
| F24 | P2 | browser | Le prenotazioni cancellate o annullate mostrano il prezzo pieno come quelle pagate: sembra un debito | Prezzo attenuato o "— (nessun costo)" | D |
| F25 | P2 | browser | "Cancella" è un link verde quando si può e un pulsante grigio disattivato quando è tardi: stessa azione, due aspetti | Lo stesso aspetto di pulsante nei due casi | D |
| F26 | P3 | browser | Le tabelle "Prossime" e "Passate" hanno colonne di larghezza diversa e non sono allineate | Larghezze delle colonne uguali nelle due tabelle | D |
| F27 | P3 | codice | "Passate" non ha un limite: cresce fino alla pulizia dei dati (RNF-06) | Le ultime 20 con "Mostra tutte" | Fuori |
| F28 | P3 | browser | Le righe "No-show" e "Non pagata" non dicono quanto si deve né come saldare; debito e strike sono solo in "Il mio account" | Riga "Debito aperto: € 20,00 — si salda in contanti in sede" con link al proprio account | C |

### 4.4 Login (`accounts/templates/accounts/login.html`, `accounts/forms.py`)

| ID | P | Visto | Problema | Correzione proposta | Pac. |
|---|---|---|---|---|---|
| F29 | P2 | browser | Nessun aiuto: non dice dove si trova il codice tessera né cosa fare se si dimentica la password (RF-33: la nuova password la dà l'admin) | Sotto il campo: "È il codice stampato sulla tua tessera"; sotto il pulsante: "Password dimenticata? Chiedi al gestore: ti darà una password temporanea" (parola da D3) | C |
| F30 | P2 | browser | La scelta della lingua è tutta in italiano ("Lingua", "Cambia lingua", "Inglese"): chi parla inglese non la riconosce | Ogni lingua nel proprio nome ("Italiano", "English"), etichetta "Lingua / Language" | C |
| F31 | P3 | browser | "Codice tessera:" e "Password:" finiscono con i due punti (predefinito di Django), nel resto del sito no | Togliere i due punti dalle etichette (`label_suffix=""`) | C |
| F32 | P3 | browser | Nessuna riga che dica a cosa serve il sito: solo "Accedi" e il modulo | Una riga vera: "Prenota i 5 campi del circolo: calcio, tennis, pallacanestro, bocce." | C |
| F35 | P3 | browser | Dopo "Esci" la pagina di login non conferma l'uscita | Messaggio "Sei uscito." | C |

### 4.5 Barra in alto e parti comuni (`templates/base.html`, `site.css`)

| ID | P | Visto | Problema | Correzione proposta | Pac. |
|---|---|---|---|---|---|
| F7 | P1 | browser (misure) | Fuoco invisibile nella barra: bordo verde #1d6f42 sullo stesso verde (1 a 1) su "Notifiche", "Il mio account", "Cambia password", "Esci"; nella fascia scura 1,39 a 1 | Fuoco bianco dentro la barra | A |
| F16 | P2 | browser | Nel riepilogo della prenotazione e nella cancellazione nessuna scheda del menu è evidenziata | "Calendario" evidenziata nel riepilogo, "Le mie prenotazioni" nella cancellazione | E |
| F33 | P3 | browser | "Prenotazione campi" in alto non è un link alla pagina iniziale, contrariamente all'abitudine | Farne un link al calendario | E |
| F34 | P3 | browser | "Cambia password" è nella barra anche se si usa di rado ed è già in "Il mio account": 7 voci in alto | Toglierlo dalla barra | E |
| F36 | P3 | browser | Il numero delle notifiche non lette "(4)" passa inosservato | Numero in un piccolo riquadro in evidenza | E |
| F37 | P2 | codice e browser | I testi per i tesserati dicono "contatta l'admin", "dall'admin": una persona anziana non sa chi sia. "No-show" e "strike" non sono spiegati | Parola scelta in D3; spiegare "no-show" ("non presentato") e "strike" dove compaiono | C |

### 4.6 Criticità tecniche dell'audit (misure nel browser e codice)

| ID | P | Visto | Problema | Correzione proposta | Pac. |
|---|---|---|---|---|---|
| U1 | P1 | browser (misure) | Fuoco dei campi del login quasi invisibile: contorno #e5f2ea sul bianco (1,15 a 1); resta solo il bordo che diventa verde | Contorno di fuoco ben visibile (per esempio verde pieno) | A |
| U2 | P1 | browser (misure) | Bordo dei campi a riposo #b6c0c9 sul bianco: 1,85 a 1, sotto il minimo di 3 a 1 per i bordi dei controlli | Bordo più scuro | A |
| U3 | P2 | browser | Dopo il cambio di giorno con l'HTMX il fuoco della tastiera torna all'inizio della pagina; nessun annuncio per il lettore di schermo; il titolo della scheda non cambia | Riportare il fuoco sulla data mostrata, annunciarla, aggiornare il titolo | A |
| U4 | P2 | browser | Nessun link "Vai al contenuto" in nessuna pagina: con la tastiera bisogna passare dalla barra ogni volta | Link nascosto che compare con il Tab, in `base.html` | A |
| U5 | P3 | browser | I titoli delle schede ("Calendario", "Le mie prenotazioni") non hanno il nome del sito; quello del calendario non ha la data | "Calendario – sabato 12/12/2026 · Prenotazione campi" | A |
| U6 | P2 | browser (misure) | Testo fissato a 15 px: ignora la dimensione dei caratteri scelta nelle impostazioni del browser (lo zoom invece funziona). Conta per gli utenti anziani | Dimensioni in `rem`, partendo da quella del browser | A |
| U7 | P3 | browser | Due menu (`nav`) senza nome nel calendario (barra e giorni): il lettore di schermo li legge uguali | Un nome a ciascuno ("Pagine", "Giorni") | A |
| U8 | P3 | browser | In "Le mie prenotazioni" la colonna delle azioni ha l'intestazione vuota | Intestazione "Azioni", nascosta alla vista se serve | D |
| U9 | P3 | codice | Circa 15 colori scritti direttamente nel CSS (calendario, messaggi, tabelle) invece che nelle variabili in cima al file | Spostarli nelle variabili | B |
| U10 | P3 | browser | `/?date=2026-12-13` porta a `/calendar/` e perde la data | Conservare la data nel reindirizzamento | B |

Totale: 41 punti dalla critique (F1–F41) e 10 dall'audit (U1–U10). Per priorità: P0 nessuno; P1: 10 (F1–F7, F17, U1, U2; F4 visto solo nel codice); il resto P2 e P3.

## 5. Domande aperte per il futuro (dalla critique)

Non sono decisioni di questo lavoro, ma spunti da tenere a mente:
1. Il calendario deve proprio mostrare 15 minuti per riga? Il tesserato pensa "giovedì sera, tennis, un'ora": si potrebbero mostrare i tratti liberi ("libero 15:00–18:30") e scegliere l'ora dopo.
2. Ha senso mostrare oggi le ore già passate?
3. Il messaggio di conferma potrebbe ripetere "puoi cancellare fino a…", così la prenotazione finisce con una rassicurazione.
4. Per la fiducia di un tesserato anziano conta più un recapito del circolo (telefono del bar) che la grafica? Nessun recapito è stato fornito: non va inventato.
