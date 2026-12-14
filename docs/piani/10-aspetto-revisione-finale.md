# Revisione finale 10 – Aspetto: risultati e correzioni da decidere

13/12/2026 · branch `feature/aspetto` · passo 6 del piano `10-aspetto.md` · **decisioni prese il 14/12/2026**: D1 a, D2–D16 a (applicate su `feature/aspetto-rifiniture`), D17–D26 non fatte (`decisioni.md`)

Revisione fatta dopo i passi 0–5 del nuovo aspetto ("Cartelli dei campi"). Serve a decidere l'ultimo giro di correzioni prima di scrivere `DESIGN.md`. Il punto di partenza è `10-aspetto-revisione.md` (12/12/2026).

Glossario minimo:
- **Revisione finale**: controllo di un sotto-agente di Impeccable (`impeccable-finish-reviewer`) che confronta il sito con la direzione scelta, la bozza approvata e le regole minime di Impeccable (`craft-floor.md`); chiude con una parola: *ship* (si può consegnare), *fix* (correggere), *rebuild* (rifare), *recapture* (rifare le foto).
- **Critique**: giudizio di design con i 10 criteri di usabilità di Nielsen, da 0 a 4 ciascuno (totale su 40).
- **Audit**: misure tecniche (accessibilità, prestazioni, colori in variabili, coerenza del codice), da 0 a 4 ciascuna.
- **Fuoco**: il bordo che mostra dove si è quando si usa la tastiera (Tab).
- **Testo ingrandito**: la dimensione del testo scelta nelle impostazioni del browser (125%, 150%, 200%).
- **Sticky**: un elemento che resta fermo in alto quando si scorre la pagina (i cartelli dei campi).

## 1. Come è stata fatta

- **Rilevatore di Impeccable (`detect`)** su 20 pagine salvate dal server di sviluppo con il CSS vero (tesserato e admin, solo letture), sui template e, nel browser, su login, calendario e "Le mie prenotazioni". Risultato: **nessun difetto vero**; solo la nota di consiglio sulle strisce (tratteggio di "Occupato" e transenne di "Bloccato"), che il contratto della direzione chiede apposta. Sui template, da soli, il rilevatore non legge il CSS: per questo le pagine salvate.
- **Foto** delle 20 pagine (più il riepilogo dell'admin) a pagina intera, 1536×826 punti, in `.impeccable/review/` (fuori da Git).
- **Revisione finale** con `impeccable-finish-reviewer`: 8 correzioni, poi due controlli delle foto rifatte (sezione 2).
- **Critique e audit** delle tre pagine della revisione di partenza (login, calendario, "Le mie prenotazioni", più uno sguardo al riepilogo), come tesserato `T001`, con due sotto-agenti uno dopo l'altro (stesso Chrome, stessa sessione di prova creata dal server, senza password): **A** giudizio di design; **B** rilevatore, misure nel browser e audit.
- **Limiti**: nessun modulo inviato (niente conferme, cancellazioni, cambio lingua, password sbagliate); calendario dell'admin visto solo nelle foto; nessun lettore di schermo vero; pagine in inglese non riguardate in questo giro. Resoconti non salvati in `.impeccable/critique/` (decisione D7).

## 2. Revisione finale: esito

Prima parola: **fix**. Correzioni applicate in un giro (più un secondo ritocco della 4), solo CSS e un attributo di un template, nessun testo cambiato; 440 test superati.

| N. | Problema | Correzione | Esito |
|---|---|---|---|
| 1 | La griglia del calendario finiva circa 210 punti prima della testata e della legenda | La tabella del calendario non ha più la larghezza massima delle altre tabelle: un solo bordo destro | Risolto |
| 2 | Nel dettaglio dell'admin le caselle "Addebita l'importo" e "Assegna uno strike" stavano sopra la loro etichetta | Casella ed etichetta sulla stessa riga, spiegazione sotto (solo CSS; vale anche per "Offerta" nel riepilogo dell'admin) | Risolto |
| 3 | Nel riepilogo del tesserato "Conferma" stava da solo dentro un riquadro vuoto | Il riquadro c'è solo quando ci sono campi (riepilogo dell'admin); test nuovo | Risolto |
| 4 | Una prenotazione ridotta a una riga (ore passate raccolte) aveva il testo attaccato ai bordi, poi l'orario spezzato a metà | Un po' di spazio sopra e sotto; nome e orario su due righe, l'orario mai spezzato | Risolto |
| 5 | Nella scheda del tesserato dell'admin la tabella "Prenotazioni" finiva prima delle due colonne sopra | Stessa larghezza (84rem) | Risolto |
| 6 | Il riquadro rosso d'errore era più largo del cartello della prenotazione | Sopra un cartello è largo quanto il cartello | Risolto |
| 7 | In "Il mio account" le righe "Strike attivi: 0" e "Nessun debito aperto." stanno fuori dai riquadri | Non applicata: metterle nel riquadro dei dati porterebbe dentro anche la tabella dei debiti (un riquadro dentro un riquadro); trasformarle in righe del riquadro cambierebbe i testi | **Da decidere (D1)** |
| 8 | Barra di scorrimento con i colori del browser | Colori del sito (grigio scuro su grigio chiaro) | Risolto (le foto non la mostrano: da vedere nel browser) |

Ultima parola del revisore: **fix**, solo per la 7. Se la pagina va bene così, la revisione si chiude con *ship* (consegnabile) per i punti controllati.

## 3. Punteggi: prima e dopo

**Critique: 28 su 40, "buono"** (partenza: 23, "accettabile").

| # | Criterio | Prima | Dopo | Cosa manca per il punto in più |
|---|---|---|---|---|
| 1 | Si capisce cosa succede | 2 | 3 | Prenotazione in corso che sparisce (F5), durata non vista al passaggio del mouse (F4), nessun segno mentre il giorno si carica (F17) |
| 2 | Parole del mondo reale | 3 | 3 | Due stati di cancellazione quasi uguali (F6), "Non prenotabile" senza motivo (F3), "No-show" in inglese (F22) |
| 3 | Libertà di tornare indietro | 3 | 3 | F12, F8 |
| 4 | Coerenza | 2 | 3 | "Vai" pieno (F15), bordi destri della barra (F16), giorni disattivati (F18) |
| 5 | Prevenire gli errori | 2 | 3 | F4, F20, F12 |
| 6 | Riconoscere invece di ricordare | 2 | 3 | Muro di "Prenota" (F1), riga difficile da seguire (F7), date senza giorno (F10) |
| 7 | Efficienza | 2 | 2 | Un Tab per ogni cella libera (F2), la sera sempre in fondo (F8) |
| 8 | Essenzialità | 3 | 3 | F1, F9, F11, F21 |
| 9 | Uscire dagli errori | 3 | 3 | Login senza aiuto (F14), F5 |
| 10 | Aiuto | 1 | 2 | F14, F3 (il resto è il pacchetto C) |

**Audit tecnico: 12 su 16** (partenza: 11 su 16; i telefoni non si contano, RNF-01).

| Aspetto | Prima | Dopo | Nota |
|---|---|---|---|
| Accessibilità | 2 | 3 | Contrasti e fuoco a posto ovunque (testo almeno 4,8 a 1, bordi dei campi almeno 5,4); restano il fuoco coperto dai cartelli fermi (B1) e il testo ingrandito al 200% (B2, B3) |
| Prestazioni | 4 | 3 | Pagine leggere, ma ora 5 file di caratteri (circa 300 KB, solo 2 caricati in anticipo) e l'HTMX su ogni pagina (B10, B11) |
| Colori in variabili | 2 | 3 | Tutti i colori nelle variabili tranne 5 `#fff`; larghezze 72rem e 84rem ripetute (B12) |
| Coerenza del codice | 3 | 3 | Sistema unico e riconoscibile; colonne in `rem` fisse che si stringono troppo col testo grande |

**Giudizio generale.** Aspetto fatto per questo circolo, non intercambiabile: i cinque cartelli con durata e prezzo, fermi in alto, e gli stati leggibili anche senza colore (tratteggio, blu pieno, transenne con la targhetta bianca, sempre con il testo). Momento migliore: il calendario. Momenti più deboli: il login (un modulo nudo) e la fine della prenotazione (messaggio generico, riga nuova non evidenziata).

## 4. Decisioni da prendere

Rispondere con il numero e la lettera; "ok" accetta tutte le scelte consigliate. Le risposte vanno poi in `decisioni.md`.

### 4.1 Correzioni di aspetto e accessibilità (nessuna regola cambiata)

| N. | Problema (ID) | Scelte | Consigliata |
|---|---|---|---|
| D1 | "Il mio account": righe di strike e debito fuori dai riquadri (revisione, 7) | a) lasciare così; b) un secondo riquadro sotto i dati con strike, debito e tabella dei debiti | a) Il testo sul fondo è normale; i riquadri restano per dati e moduli |
| D2 | Tornando indietro con Tab nel calendario, la cella col fuoco finisce sotto i cartelli fermi e non si vede (B1, P1) | a) correggere (la pagina scorre lasciando spazio ai cartelli); b) lasciare | a) |
| D3 | Con il testo al 200% la tabella delle prenotazioni si rompe: la colonna "Stato" sparisce (B2, P1) | a) correggere (larghezze minime delle colonne); b) lasciare | a) |
| D4 | Con il testo al 125–150% "PALLACANESTRO" esce dal suo cartello e viene tagliato (B3) | a) correggere (il nome si rimpicciolisce o va a capo quando non sta); b) lasciare | a) |
| D5 | Le ore passate di oggi raccolgono anche il quarto d'ora in corso: una prenotazione che finisce nei prossimi 15 minuti sparisce dal calendario, anche la tua (F5; `bookings/calendar.py:96`) | a) raccogliere solo i quarti d'ora finiti: la riga in corso resta, con le celle "Passato", e "Passato" torna nella legenda del tesserato (cambia la scelta 5 del passo 3); b) lasciare | a) |
| D6 | "Giorno prima" e "Oggi" disattivati non vengono letti come disattivati dai lettori di schermo (F18, B5) | a) correggere (`role="link"`); b) lasciare | a) |
| D7 | Le due tabelle di "Le mie prenotazioni" non hanno un nome per i lettori di schermo (B6) | a) nome preso dai titoli "Prossime" e "Passate"; b) lasciare | a) |
| D8 | Il "Cancella" disattivato non è collegato al suo motivo ("Mancano meno di 2 ore…") (B7) | a) collegarlo (`aria-describedby`); b) lasciare | a) |
| D9 | "Libero" e "Non prenotabile" hanno quasi lo stesso colore, anche nella legenda (B9, F20) | a) "Non prenotabile" con un tratteggio leggero a puntini; b) lasciare (le celle hanno comunque il testo) | a) |
| D10 | Nessun segno mentre il calendario carica un altro giorno (F17) | a) griglia attenuata durante il caricamento (solo CSS); b) lasciare | a) |
| D11 | Avviso "Si può prenotare fino a…" e riga "Prenotabile fino a…" dicono la stessa cosa uno sopra l'altro (F21) | a) senza la riga quando c'è l'avviso; b) lasciare | a) |
| D12 | Riga difficile da seguire fino alla colonna delle Bocce (F7) | a) al passaggio del mouse si evidenzia l'ora della riga; b) lasciare | a) |
| D13 | La barra in alto si sposta di circa 15 punti tra pagine con e senza barra di scorrimento (F16) | a) spazio della barra di scorrimento sempre riservato; b) lasciare | a) |
| D14 | Nel riepilogo e nella cancellazione il nome del campo è sia nel cartello sia nella riga "Campo" (revisione; F12) | a) riga "Campo" nascosta alla vista, ma letta dai lettori di schermo (il cartello è nascosto a loro); b) lasciare | a) |
| D15 | Codice: 5 colori `#fff` fuori dalle variabili, larghezze ripetute (B12) | a) metterli nelle variabili; b) lasciare | a) |
| D16 | Caratteri: 5 file, solo 2 caricati in anticipo; HTMX caricato su ogni pagina (B10, B11) | a) caricare in anticipo anche il SemiBold delle celle e l'HTMX solo nel calendario; b) lasciare | a) Nessuna dipendenza nuova; ridurre i file dei caratteri richiederebbe un programma in più |

### 4.2 Proposte che cambiano testi o comportamento (fuori dal perimetro deciso, D1 del piano)

Consiglio di **non farle ora** e di tenerle per il pacchetto C o un lavoro successivo; le elenco perché la decisione è tua.

| N. | Proposta (ID) | Consigliata |
|---|---|---|
| D17 | Lingue nel login scritte nella loro lingua ("English" invece di "Inglese") (F19) | Sì, ora: è un dettaglio del login che non cambia regole (Django ha già i nomi) |
| D18 | Prezzo barrato: aggiungere per i lettori di schermo "(non dovuto)" (B8) | Sì, ora: un testo nascosto nuovo, tradotto |
| D19 | Tastiera nel calendario: frecce per muoversi tra le celle invece di un Tab per cella (F2, B4, P1 per la critique) | Rinviare: cambia il modo di usare la tastiera e merita un piano suo; il limite c'era già prima |
| D20 | Celle libere con l'ora invece di "Prenota" (F1) | No: "Prenota" dice a chi usa poco il computer che si può cliccare |
| D21 | Aprire i giorni futuri alla sera o dove si era rimasti (F8) | Rinviare (come F41, fuori perimetro) |
| D22 | Al passaggio del mouse evidenziare tutta la durata dello slot, non solo 15 minuti (F4) | Rinviare: serve JavaScript nuovo |
| D23 | Testi nuovi: motivo di "Non prenotabile" (F3), cancellazione "a pagamento" distinta (F6), aiuto per la password nel login (F14), messaggio dopo la conferma (F13), "Conferma la prenotazione" (F12), stato "in corso" (F5), "No-show" in italiano (F22, etichetta dei requisiti RF-21) | Pacchetto C |
| D24 | Ordine di "Prossime": attive prima, cancellate dopo (F11); giorno della settimana nelle date (F10) | Rinviare: cambia elenchi e larghezze delle colonne già decise al passo 4 |
| D25 | Più "mondo" su login e dettaglio dell'admin (un cartello sopra "Accedi", titoli delle sezioni come targhe scure) (revisione, facoltativi) | No: il login resta semplice; il dettaglio dell'admin è chiaro così |
| D26 | Barra "Vai" come pulsante secondario (F15); transenne meno forti (F9) | No: "Vai" è il pulsante del suo modulo (come "Mostra" negli incassi); le transenne le chiede la direzione scelta |

Note che non chiedono una decisione:
- I due punti dopo le etichette delle caselle ("Addebita l'importo:") li aggiunge Django a tutte le etichette del sito: restano, per coerenza.
- Il tennis nel database di sviluppo costa € 20,00 (prezzo messo dall'admin nelle prove), nel contratto della direzione € 18,00 (prezzo iniziale): `DESIGN.md` non scriverà prezzi.

## 5. Tutte le criticità

Colonne: **P** priorità (P1 difficoltà seria; P2 fastidio con un modo per aggirarlo; P3 rifinitura); **Da** = A (giudizio di design), B (misure e audit), R (revisione finale). Le voci della revisione finale già risolte sono nella sezione 2.

| ID | P | Da | Pagina | Problema | Correzione proposta | Decisione |
|---|---|---|---|---|---|---|
| F1 | P2 | A | Calendario | 250 celle "Prenota" uguali | Ora nella cella | D20 |
| F2 | P1 | A | Calendario | Un Tab per ogni cella libera | Frecce nella griglia | D19 |
| F3 | P2 | A | Calendario | "Non prenotabile" senza motivo | Testo del motivo | D23 |
| F4 | P2 | A | Calendario | Il passaggio del mouse mostra 15 minuti, si prenota 1 h o 1 h 30 | Evidenziare tutto lo slot | D22 |
| F5 | P2 | A | Calendario, Le mie prenotazioni | Prenotazione in corso raccolta tra le ore passate; "Mancano meno di 2 ore" su una già iniziata | Riga in corso visibile; testo "in corso" | D5, D23 |
| F6 | P2 | A | Le mie prenotazioni | "Cancellata · dall'admin" e "Cancellata dall'admin" quasi uguali, ma una può costare | Etichetta o importo diverso | D23 |
| F7 | P3 | A | Calendario | Riga difficile da seguire | Ora evidenziata al passaggio del mouse | D12 |
| F8 | P2 | A | Calendario | La sera sempre in fondo alla pagina | Apertura alla sera | D21 |
| F9 | P3 | A | Calendario | Transenne più forti della tua prenotazione | Strisce più strette | D26 |
| F10 | P3 | A | Le mie prenotazioni | Date senza giorno della settimana | Filtro `weekday_date` | D24 |
| F11 | P3 | A | Le mie prenotazioni | Cancellate mescolate alle attive in "Prossime" | Attive prima | D24 |
| F12 | P3 | A, R | Riepilogo | Campo ripetuto; "Conferma" generico | Riga "Campo" nascosta alla vista; testo del pulsante | D14, D23 |
| F13 | P3 | A | Dopo la conferma | Messaggio generico, riga nuova non evidenziata | Messaggio e riga evidenziata | D23 |
| F14 | P2 | A | Login | Nessun aiuto per la password | Una riga d'aiuto | D23 |
| F15 | P3 | A | Calendario | "Vai" pieno, più forte di "Giorno dopo" | Pulsante secondario | D26 |
| F16 | P3 | A | Tutte | Barra in alto che si sposta tra le pagine | Spazio della barra di scorrimento riservato | D13 |
| F17 | P3 | A | Calendario | Nessun segno durante il caricamento | Griglia attenuata | D10 |
| F18 | P3 | A, B | Calendario | Giorni disattivati non letti come tali | `role="link"` | D6 |
| F19 | P3 | A | Login | "Inglese" invece di "English" | Nomi nella propria lingua | D17 |
| F20 | P3 | A | Calendario | Celle alte: l'etichetta scorre sotto i cartelli; "Non prenotabile" simile a "Libero" | Tratteggio leggero | D9 |
| F21 | P3 | A | Calendario | Avviso e riga "Prenotabile fino a" ripetuti | Senza la riga con l'avviso | D11 |
| F22 | P3 | A | Le mie prenotazioni | "No-show" in inglese | Etichetta italiana | D23 |
| B1 | P1 | B | Calendario | Cella col fuoco coperta dai cartelli fermi (WCAG 2.4.11) | Spazio in alto quando la pagina scorre | D2 |
| B2 | P1 | B | Le mie prenotazioni | Al 200% la colonna "Stato" sparisce (WCAG 1.4.4) | Larghezze minime | D3 |
| B3 | P2 | B | Calendario | "PALLACANESTRO" tagliato dal 150% (WCAG 1.4.4) | Nome che si adatta | D4 |
| B4 | P2 | B | Calendario | Un Tab per ogni cella libera | Come F2 | D19 |
| B5 | P3 | B | Calendario | Come F18 (WCAG 4.1.2) | `role="link"` | D6 |
| B6 | P3 | B | Le mie prenotazioni | Tabelle senza nome | Nome dai titoli | D7 |
| B7 | P3 | B | Le mie prenotazioni | "Cancella" disattivato non collegato al motivo | `aria-describedby` | D8 |
| B8 | P3 | B | Le mie prenotazioni | Prezzo barrato muto per i lettori di schermo | "(non dovuto)" nascosto | D18 |
| B9 | P3 | B | Calendario | Campioni "Libero" e "Non prenotabile" quasi uguali (1,1 a 1) | Tratteggio leggero | D9 |
| B10 | P3 | B | Tutte | 5 caratteri, 2 caricati in anticipo | Anticipare il SemiBold | D16 |
| B11 | P3 | B | Tutte | HTMX su ogni pagina | Solo nel calendario | D16 |
| B12 | P3 | B | CSS | 5 `#fff` e larghezze ripetute | Variabili | D15 |
| R7 | — | R | Il mio account | Righe fuori dai riquadri | — | D1 |

**Cose che funzionano** (da non perdere): cartelli dei campi fermi in alto con durata e prezzo; stati leggibili senza colore; "Vai al contenuto", fuoco visibile ovunque, fuoco sulla data dopo il cambio di giorno, titolo della scheda aggiornato; contrasti da 4,8 a 17,8 a 1; nessun errore nella console; nessuno scorrimento laterale a 1536 punti.
