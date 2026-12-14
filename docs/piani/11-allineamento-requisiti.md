# 11 – Allineamento dei requisiti ad `ASD-Richieste.md`

14/12/2026 · branch `feature/requisiti-asd` · decisioni D1–D28 **prese** (risposta dell'utente: "tutte come consigliato"), registrate in `decisioni.md`; documenti riscritti (sezione 7)

`ASD-Richieste.md` (radice del progetto) è la versione corretta e definitiva dei requisiti. Questo file confronta i requisiti attuali (`docs/requisiti-prenotazione-campi.md`, ID RF/RNF) con quelli nuovi (ID REQ-…), stima cosa cambia per il codice già scritto ed elenca le decisioni da prendere prima di riscrivere i documenti. **In questo lavoro non si modifica il codice.**

Glossario minimo:
- **Uguale**: stessa regola, al massimo con parole diverse.
- **Cambiato**: lo stesso argomento, con una regola diversa.
- **Nuovo**: il nuovo file chiede una cosa che oggi non c'è.
- **Rimosso**: un requisito attuale che il nuovo file non contiene, o che esclude.
- **Stima per il codice**: solo un'idea di quanto lavoro serve, ipotizzando di **tenere Django** (decisione D1). Se si riscrive in FastAPI + Angular, tutto il codice va rifatto comunque. Le stime non sono state provate.
- **Penalità** (nuovo nome dello *strike*), **revoca** (nuovo nome del *blocco dell'account*), **socio** (nuovo nome del *tesserato*), **controllo ingresso** (nuovo ruolo: chi sta all'ingresso e segna chi arriva).

## 1. In breve

- **Numeri**: 151 requisiti nuovi (REQ-…) contro 63 attuali (54 RF e 9 RNF).
- **Restano quasi uguali**: campi, durate, prezzi, orari e passo di 15 minuti; nessuna sovrapposizione sullo stesso campo anche con richieste simultanee; finestra di 14 giorni; massimo 3 prenotazioni attive; cancellazione gratuita fino a 2 ore prima; ora di Roma; rimborsi; pagamenti solo in contanti; nessun pagamento online.
- **Cambiano a fondo**:
  - ruoli: 4 invece di 2 (visitatore, socio, più amministratori, controllo ingresso); bacheca pubblica senza accesso;
  - accesso: con **email e password** invece del codice tessera; la password la sceglie il socio da un link mandato per email; password di almeno 10 caratteri; sessione di 12 ore;
  - tessera: annuale con quota di 5 € e rinnovo registrato dall'admin, non più una data di scadenza scritta a mano;
  - stati della prenotazione: confermata, cancellata, non presente; "pagato / non pagato" diventa un'informazione a parte; spariscono Offerta, Non pagata, Annullata dal sistema e la lista "da chiudere";
  - cancellazioni: il socio può cancellare anche nelle ultime 2 ore (paga il prezzo, il campo si libera); l'admin non addebita mai e non cancella più una prenotazione iniziata;
  - penalità: una partita non pagata dà la penalità **da sola**, 24 ore dopo la fine; alla 2ª il socio è revocato ma le sue prenotazioni non vengono annullate in automatico; il diritto torna **da solo** se le penalità scendono sotto 2; la riabilitazione non azzera il conteggio;
  - notifiche: **email** (solo in italiano, con coda e nuovi tentativi) invece delle notifiche dentro il sito;
  - interfaccia: sito **responsive** per smartphone, 4 lingue (italiano, inglese, francese, tedesco), foto dei campi, animazione iniziale, **carattere di sistema**, verde e giallo;
  - privacy: conferma dell'informativa, esportazione dei dati in JSON, cancellazione su richiesta, archiviazione dopo 24 mesi e anonimato dopo 10 anni.
- **Del tutto nuovi**: controllo ingresso (presenze), prenotazioni riservate all'ASD con beneficiario, condono dei debiti, cruscotto con grafici, pagina "Email", copie di sicurezza giornaliere, dati di prova.
- **Esclusi dal nuovo file ma già realizzati**: registro azioni dell'admin (RNF-07), blocchi dei campi (RF-14), disattivazione degli account (RF-40), prezzi modificabili dall'admin (RF-05), notifiche interne (RF-38), riepilogo incassi giornaliero (RF-56), CI su GitHub.
- **Stack**: il nuovo file chiede FastAPI + Angular + Alembic; il progetto è in Django (D1).

Stima complessiva, tenendo Django: restano utili la base del progetto, i campi, il vincolo di non sovrapposizione nel database, la gestione del tempo (`common.now()`), il calendario come punto di partenza, la parte di Docker; vanno rifatti in buona parte account e login, stati ed esiti delle prenotazioni, pagamenti, penalità, notifiche, pannello admin, privacy e tutto l'aspetto (responsive e nuove regole grafiche). A occhio, **più di metà del codice di dominio e quasi tutti i template** cambiano.

## 2. Confronto per argomento

### 2.1 Campi e orari

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| Tabella campi, RF-03 (durata fissa, un solo slot) | Tabella 3.1, REQ-TIME-01 (tutti i giorni) | Uguale | Nessuna |
| RF-04 (inizi ogni 15 minuti, fine entro le 23:00, ultimi inizi 21:30 e 22:00) | REQ-TIME-02, 03, 04 | Uguale | Nessuna |
| RF-07 (nessuna sovrapposizione, anche simultanea), RNF-04 | REQ-TIME-05, REQ-NFR-01 | Uguale | Nessuna: vincolo di esclusione già nel database |
| — (implicito: intervallo `[inizio, fine)`) | REQ-TIME-06 (due prenotazioni consecutive ammesse) | Nuovo come regola scritta, già rispettato | Nessuna (vincolo `tstzrange '[)'` in `bookings/models.py`); un test con l'ID nuovo |
| RNF-03 (Europe/Rome, ora legale) | REQ-TIME-07 | Uguale | Nessuna |
| RF-05 (l'admin modifica i prezzi per tipo di campo; prezzo copiato sulla prenotazione) | REQ-BOOK-14 (prezzo copiato; un cambio di tariffa non tocca le prenotazioni fatte) | Cambiato: resta la copia del prezzo, **sparisce la pagina dei prezzi dell'admin** (non è tra le funzioni né tra le pagine dell'admin) | Piccola: togliere la pagina "Prezzi" (D16) |
| RF-06 (due campi da tennis distinti) | Tabella 3.1, REQ-BOOK-06 | Uguale | Nessuna |
| RF-14 (blocco del campo per manutenzione, annulla le prenotazioni) | — (al suo posto: prenotazione riservata all'ASD, REQ-BOOK-09) | Rimosso | Media: togliere blocchi, vincolo nel database, pagina, annullamenti del sistema (D17) |

### 2.2 Ruoli

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| RF-01 (solo tesserato e un unico admin) | Tabella 4, REQ-ROLE-02 (più amministratori e più account di controllo ingresso) | Cambiato | Media: nuovo ruolo, permessi per ruolo, `create_admin` che oggi rifiuta un secondo admin |
| RNF-07 (l'admin condiviso non distingue la persona) | REQ-ROLE-01 (tutti gli admin uguali, risultano «admin», non si registra chi ha agito) | Cambiato (più admin, nessun registro) | Vedi RNF-07 in 2.11 |
| — | Visitatore (tabella 4): vede la bacheca senza accesso | Nuovo | Media: calendario pubblico senza login |
| — | Controllo ingresso (tabella 4, sezione 8) | Nuovo | Grande: vedi 2.7 |
| — (oggi il ruolo viene dall'utente in sessione) | REQ-ROLE-03 (ruolo solo dall'account autenticato) | Nuovo come regola scritta, già rispettato | Nessuna; test con l'ID nuovo |
| Decisione 2026-10-28 "Pagine del pezzo 2" (pagina dopo il login) | REQ-ROLE-04 (ognuno vede solo il suo; dopo l'accesso arriva alla pagina del suo ruolo) | Cambiato (3 ruoli) | Piccola (D25) |
| RF-02 (il tesserato non vede chi ha prenotato) | REQ-ROLE-05 (le prenotazioni degli altri "non risultano esistenti"), REQ-UI-02 | Cambiato poco: per una prenotazione altrui la risposta deve essere "non trovata" (404), non "vietato" | Piccola: controllare le risposte 403/404 |

### 2.3 Tessera e account

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| RF-30 (obbligatori nome, cognome, codice tessera, scadenza; email e telefono facoltativi) | REQ-MEM-01, 02, 03, 04 (obbligatori nome, cognome, **email**, numero di tessera; telefono facoltativo, visto solo dall'admin; email unica in minuscolo) | Cambiato | Media: modello utente, moduli, migrazione dei dati |
| RF-31 (login con codice tessera; formato del codice; admin con codice riservato) | REQ-ACC-04 (login con **email** e password) | Cambiato | Grande: login, tentativi, `accounts.User`, test |
| RF-32 (password temporanea data dall'admin) | REQ-ACC-01, 02, 03 (l'admin crea socio, tessera e account insieme; link di primo accesso con codice monouso via email; il codice non si vede mai a schermo) | Cambiato | Grande: codici monouso, pagina di primo accesso, email |
| RF-33 (password dimenticata: l'admin ne assegna una nuova) | REQ-MEM-16 (l'admin invia un nuovo codice di primo accesso) | Cambiato | Compreso nella riga sopra |
| RF-55 (il tesserato cambia password e lingua) | — (nessuna pagina per cambiare password; lingua ricordata dal browser, REQ-UI-11) | Cambiato | Piccola: togliere "Cambia password" e la lingua salvata sull'utente (D13) |
| RNF-05 (password ≥ 8; sessione di 30 minuti di inattività; 5 errori bloccano il codice 15 minuti) | REQ-ACC-05 (codice monouso 72 ore; password ≥ 10; sessione 12 ore), REQ-ACC-06 (5 errori in 15 minuti per la stessa email: blocco temporaneo) | Cambiato | Piccola: impostazioni e test (D12) |
| Decisione 2026-10-28 "Messaggi del login" | REQ-ACC-08 (stesso messaggio per email sconosciuta e password sbagliata) | Uguale | Nessuna (cambia solo email al posto del codice) |
| `create_admin` (un solo admin) | REQ-ACC-07 (admin e controllo ingresso creati con un comando dall'amministratore tecnico) | Cambiato | Piccola: comando per entrambi i ruoli, più account |
| `purge_old_data` (sessioni scadute) | REQ-ACC-09 (sessioni e codici monouso scaduti eliminati periodicamente) | Cambiato poco (anche i codici) | Piccola |
| RF-34 (tessera scaduta: accede ma non prenota; niente slot oltre la scadenza) | REQ-MEM-05, 11, 12 (messaggio «Tessera scaduta») | Uguale | Piccola: testo del messaggio |
| — | REQ-MEM-10 (tessera non ancora iniziata: non si prenota) | Nuovo | Piccola: data di inizio della tessera (D15) |
| RF-35 (l'admin aggiorna a mano la data di scadenza) | REQ-MEM-06, 07, 08, 09 (tessera annuale dalle 00:00 del giorno di emissione o rinnovo alle 23:59 del giorno prima dell'anniversario; 29/2 → 28/2; quota di 5 € registrata come pagata; un rinnovo al giorno; i giorni residui si perdono) | Cambiato | Media: nuova entità "quota della tessera", calcolo della validità, rinnovo con conferma |
| RF-36 (avviso interno 10 giorni prima e il giorno stesso, automatico) | REQ-MEM-13 (elenco delle tessere in scadenza nei 7 giorni; l'admin manda il promemoria via email a mano; nessun invio automatico) | Cambiato | Media: togliere `send_card_reminders`, aggiungere elenco e invio |
| Decisione 2026-10-28 (elenco utenti senza ricerca, per cognome) | REQ-MEM-14 (ricerca per numero di tessera, elenco per cognome, filtri "con debiti" e "in scadenza") | Cambiato | Piccola |
| Pagina del tesserato dell'admin (pezzi 2 e 5) | REQ-MEM-15, 16 (scheda del socio con dati, tessera, revoca, penalità anche annullate, debiti, rimborsi; tutte le azioni del socio) | Cambiato | Media: pagina da rifare con le nuove azioni |
| RF-40 (disattivazione dell'account, annulla le prenotazioni) | — (al suo posto: revoca, REQ-PEN-04; cancellazione dei dati, REQ-PRIV-06) | Rimosso | Media: togliere disattivazione e riattivazione (D17) |

### 2.4 Prenotazione

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| RF-11 (calendario per il tesserato), RF-42 (riepilogo) | REQ-BOOK-01, 02 (scelta, riepilogo con campo, giorno, inizio, fine e prezzo; nessuna approvazione) | Uguale | Nessuna |
| RF-10 (account attivo e non bloccato, tessera valida, slot non oltre la scadenza) | REQ-BOOK-03 (tessera valida, diritto non revocato, **informativa privacy confermata**, limiti, orario libero) | Cambiato (si aggiunge la privacy) | Piccola: nuovo controllo nel servizio |
| RF-08 (14 giorni di calendario, ultimo giorno incluso, inizio dopo l'ora attuale) | REQ-BOOK-04 | Uguale | Nessuna |
| RF-09 (max 3 attive; attiva = Prenotata, Pagata o Offerta **non ancora finita**; l'admin può superare il limite) | REQ-BOOK-05 (max 3; attiva = confermata **non ancora iniziata**), REQ-BOOK-07 (anche con richieste simultanee) | Cambiato: una prenotazione smette di contare all'**inizio**, non alla fine; l'admin non supera più il limite | Piccola: conteggio e test |
| RF-44 (una persona, un campo alla volta, anche su campi diversi) | REQ-BOOK-06 (si possono prenotare **entrambi** i campi da tennis nello stesso orario) | **Rimosso**: il nuovo file lo smentisce | Piccola: togliere il secondo vincolo di esclusione (`member`) e l'errore; test |
| RF-41 (ogni prenotazione intestata a un tesserato; l'admin non può esserne intestatario) | REQ-BOOK-08 (l'admin prenota per conto di un socio, intestata al socio), REQ-BOOK-09 (riserva a nome dell'ASD, senza beneficiario) | Cambiato | Media: intestatario "ASD", campo beneficiario, vincoli |
| Funzioni admin, punto 2 (l'admin prenota senza limiti di finestra, numero, blocco e scadenza) | REQ-BOOK-08 (stesse regole del socio: tessera, 3 attive, 14 giorni) | Cambiato | Piccola: il servizio applica le regole del socio |
| — | REQ-BOOK-09, 10, 11 (riserva dell'ASD; beneficiario assegnato dopo, con i suoi limiti e a suo carico; il beneficiario non la cancella) | Nuovo | Media (D26) |
| RF-12, RF-46 (le mie prenotazioni, debito, strike, scadenza) | REQ-BOOK-13 (dalla più recente: campo, orario, importo, stato del pagamento, motivo e autore delle cancellazioni), REQ-UI-15 | Cambiato poco | Piccola: ordine e colonne |
| RF-05, seconda parte (prezzo salvato alla creazione) | REQ-BOOK-14 | Uguale | Nessuna |
| RF-21 (8 stati: Prenotata, Pagata, Offerta, Cancellata, Cancellata dall'admin, Annullata dal sistema, No-show, Non pagata) | REQ-BOOK-15 (confermata, cancellata dal socio o dall'admin, non presente), REQ-PAY-02 (pagato / non pagato a parte) | Cambiato | Grande: stati, vincoli, servizi, template, test |
| RF-23 (prenotazione offerta) | — | Rimosso (al suo posto: riserva dell'ASD senza beneficiario e condono) | Piccola, dentro la riga sopra |
| RF-43 (messaggi di errore per ogni regola) | REQ-UI-13 (frasi chiare), REQ-MEM-11 («Tessera scaduta») | Uguale | Piccola: rivedere i testi |
| RF-45 (nessuna modifica: si cancella e si rifà) | — (il nuovo file non lo dice; nessuna funzione di modifica) | Non citato | Nessuna (D18) |
| RF-47 (orari validi anche per l'admin) | REQ-BOOK-08, 09 | Uguale | Nessuna |
| Funzioni admin, punto 1 (calendario completo, qualsiasi giorno) | REQ-DAY-01 (griglia di un giorno, da 30 giorni prima a 14 dopo), REQ-DAY-02, 03, 04 (pannello laterale con dati e azioni), REQ-DAY-05 (esito chiaro, pulsanti disattivati finché la riga non è aggiornata) | Cambiato | Grande: nuova pagina "Giornata" con aggiornamento parziale (HTMX) |

### 2.5 Cancellazioni

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| RF-15 (gratuita con 2 ore o più; rimborso se pagata) | REQ-CAN-01, 02 (2 ore esatte ancora gratuite; tempo reale anche al cambio d'ora) | Uguale | Nessuna |
| RF-16 (nelle ultime 2 ore il tesserato **non può** cancellare) | REQ-CAN-03, 04 (può cancellare: il prezzo resta dovuto, il campo si libera; avviso prima dell'addebito) | Cambiato | Media: nuovo caso nel servizio, avviso nella pagina di conferma |
| RF-18 (il tesserato cancella senza motivo; admin a testo libero; motivi di sistema) | REQ-CAN-05 (motivo del socio, max 255), REQ-ADM-02 (motivo dell'admin, max 255, visibile al socio) | Cambiato (decisione 2026-12-09: max 200) | Piccola |
| RF-17 (l'admin nelle ultime 2 ore sceglie addebito e strike) | REQ-ADM-01 (l'admin cancella in ogni momento prima dell'inizio, **mai** con addebito) | Cambiato | Media: togliere scelte di addebito e strike, stato `admin_cancelled` con addebito |
| RF-19 (l'admin cancella fino alla **fine** dello slot) | REQ-BOOK-12 (iniziata o conclusa: non si cancella, nemmeno dall'admin) | Cambiato | Piccola |
| Notifica interna "prenotazione cancellata dall'admin" | REQ-ADM-03 (email con il motivo; nessuna email per l'ASD senza beneficiario) | Cambiato | Vedi 2.8 |
| Fuori perimetro (nessuno spostamento, nessuno sconto) | REQ-ADM-04, 05 | Uguale | Nessuna |
| RF-20 (storico con data, autore, motivo) | REQ-BOOK-13 | Uguale | Nessuna |
| RF-48 (rimborso per pagate cancellate senza addebito, anche annullate dal sistema) | REQ-REF-01, 02 (rimborso per pagate cancellate senza addebito, dal socio in tempo o dall'admin) | Cambiato poco (niente annullamenti del sistema) | Piccola |
| RF-14, RF-28, RF-40 (annullamenti automatici del sistema) | REQ-PEN-10 (le future di un revocato le cancella l'admin con un'unica azione, motivo «socio revocato», email) | Cambiato | Media: togliere `cancel_by_system()`, nuova azione dell'admin |

### 2.6 Pagamenti e penalità

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| Fuori perimetro (nessun pagamento online) | REQ-PAY-01 | Uguale | Nessuna |
| RF-22, RF-49 (pagata in qualsiasi momento) | REQ-PAY-02, 04 (pagato / non pagato; ogni partita giocata è "non pagata" finché l'admin non la segna; anche in anticipo) | Cambiato: non serve più un esito per ogni prenotazione | Grande: insieme agli stati (2.4) |
| RF-25 (l'admin segna "non pagata" a mano: debito + strike) | REQ-PAY-03 (importo dovuto per partita giocata, cancellazione tardiva, no-show), REQ-PEN-01 (penalità **automatica** se il debito non è pagato 24 ore dopo la fine) | Cambiato | Grande: calcolo dei debiti, penalità a tempo (D11, D27) |
| Funzioni admin, punto 4 (lista "da chiudere") | — (le prenotazioni passate sono partite giocate) | Rimosso | Piccola: togliere la lista e il contatore |
| RF-50 (correzione di qualsiasi esito) | REQ-PAY-05 (riportare a "non pagata", salvo penalità annullata o rimborso registrato), REQ-GATE-06 (annullare un "non presente") | Cambiato | Media |
| RF-26, RF-53 (debito visibile, in evidenza all'admin; non impedisce di prenotare) | REQ-PAY-06 (debiti aperti dal più vecchio, per tipo), REQ-DAY-02 | Cambiato poco | Piccola |
| RF-54 (saldo per intero, per prenotazione) | REQ-PAY-02 (pagato / non pagato per prenotazione) | Uguale nella sostanza | Piccola: "saldo" e "pagamento" diventano la stessa azione |
| — | REQ-PAY-07 (condono con motivo; evita la penalità futura, non annulla quella data) | Nuovo | Media |
| RF-48 (rimborsi) | REQ-REF-01, 02 | Uguale | Nessuna |
| RF-24 (l'admin segna il no-show: debito + strike) | REQ-PEN-01, REQ-GATE-03 (lo segna il controllo ingresso) | Cambiato (chi lo segna) | Vedi 2.7 |
| RF-17 (strike a scelta nella cancellazione dell'admin) | — (l'admin non addebita mai) | Rimosso | Compreso in 2.5 |
| — | REQ-PEN-02 (al massimo una penalità per evento), REQ-NFR-01 (nessuna doppia penalità anche simultanea) | Nuovo come regola scritta | Piccola: vincolo unico nel database |
| RF-27 (primo strike: avviso interno) | REQ-PEN-03 (avviso via **email**) | Cambiato | Vedi 2.8 |
| RF-28 (secondo strike: blocco e annullamento automatico delle prenotazioni future) | REQ-PEN-04 (revoca del diritto di prenotare; account, tessera e storico restano; nessun annullamento automatico), REQ-PEN-10 | Cambiato | Media |
| RF-29 (sblocco solo manuale; azzera gli strike; strike senza scadenza) | REQ-PEN-05 (non scadono), REQ-PEN-06 (riabilitazione: **non** azzera il conteggio), REQ-PEN-08 (il diritto torna **da solo** sotto la soglia) | Cambiato (opposto alla decisione 2026-10-20 "Sblocco") | Media: `sanctions.py` (D9) |
| RF-39 (il saldo rimuove lo strike collegato) | REQ-PEN-07 (si annulla solo se il socio paga: da sola per il debito, a mano dall'admin per il no-show) | Cambiato | Piccola |
| RF-52 (l'admin rimuove a mano qualsiasi strike) | REQ-PEN-07, REQ-MEM-16 ("annullare penalità", ma solo dopo il pagamento) | Cambiato | Piccola |
| RF-28, ultima frase (strike su un bloccato: nessuna nuova notifica) | REQ-PEN-09 | Uguale | Nessuna |
| RF-51 (pagata o offerta non usata: nessun debito, nessuno strike) | REQ-PEN-01 (il no-show dà sempre la penalità) | Cambiato (D10) | Piccola |
| — | REQ-PEN-11 (penalità scadute applicate prima di ogni prenotazione, nelle consultazioni e periodicamente) | Nuovo | Media: controllo "pigro" più comando periodico |
| RF-56 (riepilogo incassi del giorno) | REQ-DASH-02 (soldi del mese nel cruscotto) | Cambiato | Vedi 2.10 |

### 2.7 Controllo ingresso e giornata dell'admin

Argomento aggiunto all'elenco richiesto, perché nel nuovo file ha una sezione intera.

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| — | REQ-GATE-01 (elenco del giorno con campo, orario, stato, nome, cognome, tessera; niente email né telefono) | Nuovo | Media: nuova pagina e ruolo |
| — | REQ-GATE-02, 03, 04 (presente dal giorno stesso, anche dopo l'inizio, si può togliere; non presente dall'inizio, con conferma, non su chi è presente; nessuna tolleranza di ritardo) | Nuovo | Media: campo "presenza" e azioni (D28) |
| — | REQ-GATE-05 (il campo di un assente non si libera da solo) | Nuovo come regola scritta | Nessuna in più |
| RF-50 (correzione dell'esito) | REQ-GATE-06 (solo l'admin annulla un "non presente": torna partita giocata, prezzo dovuto, penalità tolta, email «Penalità annullata»; se resta revocato va riabilitato a mano) | Cambiato | Media |
| — | REQ-GATE-07, 08, 09 (riserva dell'ASD senza nomi e senza penalità; ordine per ora e campo; oggi e fino a 30 giorni prima; anche l'admin; doppio "non presente" senza effetti) | Nuovo | Piccola, dentro le righe sopra |

### 2.8 Notifiche

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| Fuori perimetro: notifiche via email o SMS | Sezione 10: email | Cambiato | Grande |
| Notifiche interne (tabella degli eventi, contatore dei non letti), RF-38 | — | **Rimosso** | Grande: togliere l'app `notifications` così com'è (pagina, contatore, testi tradotti) |
| RNF-02 (notifica nella lingua di chi legge) | REQ-NOT-01 (email solo in italiano) | Cambiato | Piccola |
| Eventi: prenotazione creata dall'admin, cancellazione o annullamento, primo strike, blocco (al tesserato e all'admin), sblocco, tessera in scadenza e scaduta, debito aperto, strike rimosso | REQ-NOT-02 (automatiche: primo accesso, 1ª penalità, cancellazione dell'admin, penalità annullata dopo correzione del no-show), REQ-NOT-03 (a mano: promemoria di scadenza, sollecito di pagamento) | Cambiato | Media |
| — | REQ-NOT-04, 05, 06, 07, 11 (esito conservato; coda; almeno una consegna; coda nella stessa transazione; pagina "Email" con filtro e "rimanda") | Nuovo | Grande: coda delle email ("outbox"), invio periodico, pagina |
| — | REQ-NOT-08, 09 (codice tolto dalla copia salvata; codice nel link ma mai inviato al server come parte dell'indirizzo) | Nuovo | Media: il codice va nella parte dopo `#` del link e lo legge un piccolo JavaScript |
| — | REQ-NOT-10 (mittente e indirizzo del sito configurabili) | Nuovo | Piccola |

### 2.9 Bacheca e interfaccia

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| RF-11 (calendario solo per il tesserato, da oggi a 14 giorni) | REQ-UI-01, 04 (bacheca pubblica; qualsiasi data, oltre 14 giorni "non disponibile") | Cambiato | Media |
| Calendario: libero, occupato, bloccato | REQ-UI-02, 03, 05 (libero, prenotato, non disponibile; il passato è non disponibile; "prenotato" se una prenotazione lì si sovrapporrebbe) | Cambiato poco | Piccola |
| Lavoro 10 (le prenotazioni del tesserato in blu) | REQ-UI-06 (le proprie evidenziate) | Uguale | Nessuna |
| — | REQ-UI-07 (foto del campo in cima a ogni colonna; su schermo stretto un campo alla volta, scelto da una schermata con le foto) | Nuovo | Media (D6) |
| — | REQ-UI-08 (animazione iniziale con logo e nome, circa 1 secondo, una volta per sessione del browser, si salta, rispetta "meno movimento") | Nuovo | Piccola (D6) |
| RNF-01 (solo desktop, responsive fuori perimetro) | REQ-UI-09, 10 (responsive per smartphone; pagine admin per schermi da 1280 px, usabili anche più piccoli) | Cambiato | Grande: tutti i template e il CSS |
| RNF-02 (italiano e inglese; lingua salvata sull'utente) | REQ-UI-11 (italiano, inglese, **francese, tedesco**; cambio immediato; scelta ricordata dal browser) | Cambiato | Media: due traduzioni nuove, lingua nel cookie invece che sull'utente |
| RNF-10 (gg/mm/aaaa, 24 ore) | REQ-UI-12 (giorno, ora e minuti nel fuso di Roma, qualunque sia il fuso del dispositivo) | Uguale nella sostanza | Nessuna (le date le scrive il server) |
| RF-43 | REQ-UI-13 | Uguale | Nessuna |
| Funzioni admin, punti 1–11 (calendario, utenti, da chiudere, debiti, incassi, prezzi e blocchi, notifiche) | REQ-UI-14 (Cruscotto, Giornata, Soci, Email) | Cambiato | Grande |
| Pagine del tesserato (calendario, le mie prenotazioni, il mio account, password, notifiche) | REQ-UI-15 (bacheca, accesso, primo accesso, conferma, "Le mie prenotazioni" con tessera, penalità, debiti ed esportazione, privacy) | Cambiato | Media |
| Lavoro 10 "Cartelli dei campi" (Barlow salvato nel progetto, colore per campo, blu per il tesserato) | REQ-UI-16 (tema chiaro, **verde** principale, **giallo** per il giorno scelto e gli evidenziati, grigio per il non disponibile, schede arrotondate, foto, **carattere di sistema, nessun font scaricato**; piè di pagina con privacy e «© anno ASD Pallegirate») | **Cambiato, in contrasto con il lavoro 10** | Grande (D5, D7) |
| Barra in alto del lavoro 10 | REQ-UI-17 (logo, menu, scelta della lingua; «Bacheca» prima voce per tutti; pagina corrente evidenziata) | Cambiato | Piccola |
| Navigazione dei giorni del calendario | REQ-UI-18 (barra dei giorni con frecce; giorno scelto in giallo; «Prenota» sugli orari liberi; chi non è entrato va alla pagina di accesso) | Cambiato poco | Piccola |
| Decisione 2026-12-09 (nessuna finestra di conferma per esiti e scelte) | REQ-UI-19 (conferma prima di ogni azione irreversibile: cancellazione, non presente, cancellazione dei dati, rinnovo con quota) | Cambiato | Piccola: pagine o passaggi di conferma |

### 2.10 Cruscotto

Argomento aggiunto all'elenco richiesto: oggi "report e statistiche" sono fuori perimetro.

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| Fuori perimetro (report e statistiche), RF-56 (solo incassi del giorno) | REQ-DASH-01…05 (oggi; soldi del mese; soci; andamento con due grafici; avvisi) | Nuovo | Grande: calcoli (occupazione come unione degli intervalli) e pagina |
| — | REQ-DASH-06, 07 (link agli elenchi filtrati; solo admin; si aggiorna; quali prenotazioni contano) | Nuovo | Piccola |
| — | REQ-DASH-08 (grafici senza librerie esterne, valore al passaggio o al tocco, descrizione testuale) | Nuovo | Media: grafici in SVG scritti a mano (D23) |

### 2.11 Privacy

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| RNF-06, piano 9 (informativa su `/privacy/` con titolare e contatto) | REQ-PRIV-01 (in tutte le lingue, da ogni pagina; titolare con nome, **indirizzo** ed email; uso della memoria del browser; data della versione) | Cambiato | Piccola: testo, versione, traduzioni |
| — | REQ-PRIV-02 (conferma della presa visione al primo accesso e a ogni nuova versione; senza, niente nuove prenotazioni) | Nuovo | Media |
| Piano 9 (24 mesi dopo la scadenza della tessera: anonimo; prenotazioni, pagamenti, strike e registro cancellati dopo 24 mesi) | REQ-PRIV-03 (24 mesi dall'**ultima attività**: archiviato, si tolgono email, telefono, accesso ed email salvate; nome, cognome e tessera restano sulle scritture contabili), REQ-PRIV-04 (anonimo dopo **10 anni**) | Cambiato | Media: `accounts/privacy.py`, `purge_old_data` (D19) |
| — | REQ-PRIV-05 (esportazione dei propri dati in JSON, anche dall'admin) | Nuovo | Media |
| — | REQ-PRIV-06 (cancellazione dei dati su richiesta, con le condizioni dell'archiviazione) | Nuovo | Piccola, riusa l'archiviazione |
| — | REQ-PRIV-07 (su un archiviato o anonimo nessuna azione, salvo esportazione e operazioni contabili passate) | Nuovo | Piccola |
| `purge_old_data` ogni ora | REQ-PRIV-08 | Uguale | Nessuna |

### 2.12 Requisiti non funzionali

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| RNF-04 (concorrenza) | REQ-NFR-01 (anche nessuna doppia penalità) | Cambiato poco | Piccola (vedi REQ-PEN-02) |
| RNF-09 (circa 20 prenotazioni al giorno) | REQ-NFR-02 (circa 20 **persone attive insieme**; nessun errore del server; 95% delle risposte sotto 1 secondo) | Cambiato | Media: prova di carico da preparare |
| RNF-05 (hash, HTTPS, tentativi, password, sessione) | REQ-NFR-03 (in più: token solo come impronta, nessun segreto nel codice, input non validi senza errori del server, nessuna modifica a metà, documentazione dell'API non esposta, servizi interni non raggiungibili) | Cambiato | Piccola (molte cose già fatte) |
| Pezzo 7: deploy su un server con dominio (`compose.prod.yaml`, Caddy, `docs/deploy.md`) | REQ-NFR-04 (in questa fase un solo computer, senza hosting; tutto ascolta solo sull'indirizzo locale; email simulate da un server di posta locale) | Cambiato | Media (D20) |
| Decisione 2026-10-20 "Backup del database: escluso per ora" | REQ-NFR-05 (copia giornaliera e procedura di ripristino) | Cambiato | Media: servizio di copia e guida |
| Servizio `scheduler` ogni ora (promemoria, pulizia) | REQ-NFR-06 (penalità scadute, invio delle email, pulizia, conservazione; recupero di un'esecuzione saltata al riavvio) | Cambiato | Piccola |
| — | REQ-NFR-07 (comando per i dati di prova, in un database separato) | Nuovo | Media |
| `.env` e `.env.example` | REQ-NFR-08 | Uguale | Nessuna |
| `README.md`, `docs/deploy.md`, `docs/handoff.md` | REQ-NFR-09 (installare, avviare, fermare, copie e ripristino, test) | Cambiato poco | Piccola: documentazione |
| RNF-07 (registro delle azioni dell'admin) | Escluso (sezione 2.2: «Registro delle attività degli amministratori (audit log)») | **Rimosso** | Media: togliere l'app `audit` e le chiamate a `log_action()` (D8) |

### 2.13 Stack tecnico

| Attuale | Nuovo | Differenza | Stima per il codice |
| --- | --- | --- | --- |
| Django (decisione 2026-10-20) | Backend Python con **FastAPI** | Cambiato | Tutto il codice (D1) |
| PostgreSQL 18.6, migrazioni di Django | PostgreSQL 18, migrazioni **Alembic** | Cambiato (il database resta) | Con D1 |
| Template lato server, HTMX per il calendario | Frontend **Angular** | Cambiato | Con D1 |
| Docker Compose per sviluppo e produzione | Tutto in container Docker, avviabile con **un solo comando** | Cambiato poco (oggi il sito di sviluppo gira fuori da Docker) | Piccola |
| Test con il runner di Django su PostgreSQL vero | Sviluppo test-driven; test su PostgreSQL vero | Uguale nella sostanza | Nessuna |
| GitHub Actions su ogni PR e push (decisione 2026-10-20) | **Nessuna CI/CD remota** | Cambiato | Piccola: togliere `.github/workflows/tests.yml` (D21) |
| Codice in inglese, documenti in italiano | Uguale | Uguale | Nessuna |

## 3. Requisiti attuali senza corrispondente

Da segnare come rimossi nel nuovo documento (gli ID non si riassegnano): **RF-14** (blocco del campo), **RF-16** nella forma attuale (divieto di cancellare nelle ultime 2 ore), **RF-17** (addebito e strike a scelta dell'admin), **RF-23** (offerta), **RF-36** (avvisi automatici della tessera), **RF-38** (notifiche interne), **RF-40** (disattivazione), **RF-44** (una persona, un campo alla volta), **RF-45** (nessuna modifica, non citato), **RF-51** (pagata non usata), **RF-52** (rimozione libera dello strike), **RF-55** (cambio password e lingua), **RF-56** (riepilogo incassi del giorno), **RNF-07** (registro azioni), "lista da chiudere". Il destino di RF-05 (pagina dei prezzi) dipende da D16.

## 4. Decisioni già registrate che il nuovo file smentisce (proposta per D3)

Proposta: le righe di `docs/decisioni.md` **non si cancellano e non si riscrivono** (sono la storia del progetto); si aggiunge una sezione "Decisioni superate" con data originale, tema, motivo e cosa la sostituisce. Stato proposto per ciascuna:

| Data | Tema | Stato proposto | Perché |
| --- | --- | --- | --- |
| 2026-10-20 | Stack; Dipendenze; Versioni (pezzo 1); HTMX; Architettura; Admin di Django; Tentativi di login | Dipende da D1 | Superate se si riscrive |
| 2026-10-20 | Saldo parziale (RF-54); Finestra (RF-08); Prezzi per tipo di campo; Strike non si cancellano; Ora corrente; Nomi dei test (con D2); Lingue; Branch; Integrazione; Commit; Specifiche tecniche; Database di sviluppo | Restano | Non smentite |
| 2026-10-20 | Riepilogo incassi (RF-56) | Superata | Cruscotto, REQ-DASH-02 |
| 2026-10-20 | Codice tessera (RF-31); 2026-10-28 Codice tessera | In parte | Non serve più per il login; il formato del numero di tessera dipende da D14 |
| 2026-10-20 | Sblocco (RF-29) | Superata | REQ-PEN-06, 08 |
| 2026-10-20 | Admin e RF-44 | Superata | REQ-BOOK-06 |
| 2026-10-20 | Prenotazione attiva (RF-09) | Superata | REQ-BOOK-05 (fino all'inizio) |
| 2026-10-20 | Cancellazione dell'admin (RF-17, RF-19) | Superata | REQ-ADM-01, REQ-BOOK-12 |
| 2026-10-20 | Motivo (RF-18) | Superata | REQ-CAN-05, REQ-ADM-02, REQ-PEN-10 |
| 2026-10-20 | Rimborsi (RF-48) | In parte | Resta il rimborso; spariscono addebito dell'admin e annullamenti del sistema |
| 2026-10-20 | Disattivazione (RF-40); 2026-10-28 Riattivazione | Superate (con D17) | Non più nei requisiti |
| 2026-10-20 | Strike su account bloccato | In parte | Resta "nessun nuovo avviso" (REQ-PEN-09); la correzione può ridare il diritto (REQ-PEN-08) |
| 2026-10-20 | Blocco campo; 2026-10-28 Blocchi dei campi; 2026-12-11 Messaggio del blocco del campo | Superate (con D17) | Non più nei requisiti |
| 2026-10-20 | Sicurezza (RNF-05); 2026-10-28 Regole della password | Superate | REQ-ACC-05, 06 |
| 2026-10-20 | Formati (RNF-10), entrambe le righe | In parte | Formati uguali, da estendere a francese e tedesco |
| 2026-10-20 | Prenotazioni da chiudere | Superata | Nessuna lista "da chiudere" |
| 2026-10-20 | Notifiche (RNF-02); 2026-10-28 Pezzo 3: notifiche; 2026-12-09 Pezzo 4: notifiche, Pezzo 5: notifiche, Notifiche (tabella), Debito aperto e strike rimosso, Promemoria della tessera, Pagina delle notifiche | Superate | Email, sezione 10 |
| 2026-12-09 | Primo strike (RF-27) | In parte | La regola su quando parte l'avviso può restare (D9) |
| 2026-10-20 | Movimenti | Da rivedere | Pagamento, rimborso e condono restano; "addebito dell'admin" e "saldo" separato no |
| 2026-10-20 | Responsive (RNF-01); 2026-12-12 Prove con altri browser | Superate | REQ-UI-09 (smartphone Android e iOS) |
| 2026-10-20 | Job giornaliero; 2026-12-09 Job giornaliero | Superate | Nessun invio automatico dei promemoria; nuove operazioni periodiche (REQ-NFR-06) |
| 2026-10-20 | Backup del database | Superata | REQ-NFR-05 |
| 2026-10-20 | Traduzioni | In parte | Anche `locale/fr/` e `locale/de/` |
| 2026-10-20 | CI; GitHub (seconda parte resta: PR e merge dell'utente) | Superata la CI (con D21) | "Nessuna CI/CD remota" |
| 2026-10-28 | Pezzo 2: perimetro (registro azioni); Registro degli annullamenti; 2026-12-09 Registro delle cancellazioni; 2026-12-12 Registro azioni e conservazione | Superate (con D8) | Registro escluso |
| 2026-10-28 | Creazione dell'admin (RF-01) | Superata | REQ-ACC-07, REQ-ROLE-02 |
| 2026-10-28 | Messaggi del login | Resta (con l'email al posto del codice) | REQ-ACC-08 |
| 2026-10-28 | Password temporanea (RF-32, RF-33) | Superata | REQ-ACC-02, 03 |
| 2026-10-28 | Lingua (RNF-02, RF-55) | Superata | REQ-UI-11 (lingua ricordata dal browser) |
| 2026-10-28 | Pagine del pezzo 2; Le mie prenotazioni (RF-12); Pagine delle cancellazioni; Pagine del pezzo 5; Prenotazione a nome di un tesserato | Superate | Nuove pagine, REQ-UI-14, 15 |
| 2026-10-28 | Prezzi (RF-05), pagina dei prezzi | Dipende da D16 | |
| 2026-10-28 | Prenotazione offerta (RF-23); 2026-12-09 Offerta cancellata dall'admin | Superate | Stato "Offerta" rimosso |
| 2026-10-28 | Calendario (RF-11) | In parte | Righe da 15 minuti restano; bacheca pubblica, qualsiasi data, admin 30 giorni prima e 14 dopo |
| 2026-10-28 | Campo attivo (regola aggiunta) | Da decidere (D17) | Il nuovo file non ne parla |
| 2026-10-28 | Admin intestatario (`not_a_member`) | Superata | Riserva dell'ASD, REQ-BOOK-09 |
| 2026-12-09 | Confine delle 2 ore | In parte | Resta per il socio; per l'admin non serve più |
| 2026-12-09 | Errori delle cancellazioni; Coerenza dello storico | Da rivedere | Cambiano gli stati |
| 2026-12-09 | Motivo dell'admin (max 200) | Superata | 255 caratteri |
| 2026-12-09 | Correzione dopo un saldo; Pagata e cancellata dall'admin con addebito; Correzione dell'esito | Superate | Nuove regole di pagamento e penalità |
| 2026-12-09 | Configurazione di produzione | Da rivedere (D20) | Funzionamento solo locale |
| 2026-12-09 | Log degli errori; gunicorn; 2026-12-11 Hash delle password nei test; Date al limite | Restano se si tiene Django (D1) | |
| 2026-12-12 | Privacy (piano 9) | Superata | Nuovi tempi, REQ-PRIV-03, 04 |
| 2026-10-28, 2026-12-12 | Aspetto delle pagine; Abbellimento; Barra su due righe; Strumenti di design; `PRODUCT.md`; Aspetto D1–D8; Direzione "Cartelli dei campi"; Guida dello stile | Dipendono da D5 | REQ-UI-16 fissa colori e carattere |
| Piani 1–9 (perimetro e scelte dei piani) | Restano come storia | Descrivono come è stato fatto il lavoro passato |

## 5. Decisioni da prendere

Per ogni punto c'è un'opzione consigliata. Basta rispondere con il numero e la lettera (per esempio "D1 a, D2 a, il resto come consigliato").

**D1 – Stack.** Il nuovo file chiede FastAPI + Angular + Alembic; il progetto è in Django con template e HTMX.

> **Rivista il 14/12/2026:** l'utente aveva risposto "tutte come consigliato" (quindi a), poi ha chiarito che vuole tenere il progetto e aggiungere i nuovi requisiti: vale **b)**, tenere Django e scrivere lo scostamento (`decisioni.md`).
- **a) Riscrivere in FastAPI + Angular (consigliata)**, in un lavoro a parte dopo questo allineamento, tenendo il codice Django come riferimento finché il nuovo non lo copre. Motivo: il nuovo file è "definitivo" e lo stack è scritto come **vincolo**, non come preferenza; inoltre più di metà del codice di dominio e quasi tutti i template cambiano comunque (sezione 1), quindi il risparmio nel tenere Django è minore di quanto sembra. Restano utili requisiti, decisioni, regole dei servizi e soprattutto i test come elenco dei casi da riprovare.
- b) Tenere Django e scrivere nei requisiti lo scostamento con il motivo. Conviene solo se chi ha scritto `ASD-Richieste.md` (committente o docente) accetta lo scostamento: costa meno, ma va chiesto prima.
- c) Ibrido: Django come API (Django REST framework) e Angular davanti. Sconsigliata: rispetta solo metà del vincolo e aggiunge una libreria.

**D2 – ID dei requisiti.**
- **a) Usare i codici REQ-… del nuovo file come ID ufficiali (consigliata)**, con in fondo al documento una tabella di corrispondenza RF/RNF → REQ (e l'elenco degli RF/RNF rimossi). Non è una riassegnazione: i vecchi ID restano ritirati e non vengono mai dati ad altro, i REQ-… sono codici nuovi. In `CLAUDE.md` la regola diventa "i test citano l'ID REQ (es. `test_req_book_05_...`)"; i test esistenti si rinominano quando si tocca il loro codice.
- b) Tenere RF/RNF e aggiungere RF-57 e seguenti per le cose nuove. Sconsigliata: due numerazioni diverse rispetto al file definitivo.

**D3 – Decisioni superate.** Proposta nella sezione 4.
- **a) Approvare la tabella della sezione 4 (consigliata)**: le righe vecchie restano intatte, si aggiunge una sezione "Decisioni superate dal 14/12/2026" con il rimando a cosa le sostituisce; le voci "dipende da" si chiudono con le risposte a D1, D5, D8, D16, D17, D20, D21.
- b) Segnare "superata" direttamente in ogni riga vecchia.

**D4 – Branch.** Sono su `feature/aspetto` con modifiche non salvate (CSS, un template, un test, `CLAUDE.md`, `docs/handoff.md`, `docs/piani/10-aspetto.md`) e due file nuovi (`ASD-Richieste.md`, `docs/piani/10-aspetto-revisione-finale.md`), più questo file.
- **a) (consigliata)** Salvare il lavoro dell'aspetto in un commit su `feature/aspetto` (solo i file dell'aspetto, su tua richiesta), senza unirlo a `develop`; poi creare `feature/requisiti-asd` da `develop` e fare lì l'allineamento dei documenti, portando `ASD-Richieste.md` e questo file. Il lavoro 10 resta fermo in attesa di D1 e D5. Così i documenti nuovi non si mescolano con l'aspetto, che potrebbe non servire più.
- b) Continuare su `feature/aspetto`. Sconsigliata: un'unica PR mescolerebbe due lavori diversi.
- c) Mettere da parte le modifiche dell'aspetto con `git stash`. Sconsigliata: lavoro non salvato in un commit, facile da perdere.

**D5 – Aspetto (REQ-UI-16 contro il lavoro 10).** Il nuovo file fissa tema chiaro, verde principale, giallo per il giorno scelto, grigio per il non disponibile, schede arrotondate e **carattere di sistema senza font scaricati**; il lavoro 10 usa "Cartelli dei campi", Barlow, un colore per campo e il blu per il tesserato.
- **a) Seguire REQ-UI-16 e chiudere il lavoro 10 senza unirlo (consigliata)**: le decisioni D1–D26 della revisione finale e `DESIGN.md` non servono più. Se D1 = a, l'aspetto si rifà comunque in Angular.
- b) Tenere "Cartelli dei campi" e chiedere lo scostamento a chi ha scritto i requisiti.

**D6 – Foto dei campi e logo (REQ-UI-07, 08, 16, 17).** Il nuovo file chiede foto dei campi e il logo dell'ASD; `PRODUCT.md` (decisione 2026-12-12) dice "niente foto inventate".
- **a) Immagini segnaposto dichiarate come tali (consigliata)**, da sostituire con foto e logo veri forniti dall'ASD; la regola di `PRODUCT.md` si aggiorna di conseguenza.
- b) Aspettare il materiale dell'ASD prima di fare le pagine con le foto.

**D7 – Nome dell'ASD.** Il titolo dice «ASD Palle Girate», il piè di pagina (REQ-UI-16) «ASD Pallegirate».
- **a) «ASD Palle Girate» ovunque (consigliata)**: è la forma del titolo e del contesto; segnare la differenza come refuso da confermare.
- b) Usare esattamente le due forme del file.

**D8 – Registro azioni (RNF-07).** Il nuovo file lo esclude espressamente; oggi esiste l'app `audit` con `log_action()`, e `CLAUDE.md` ne fa una regola critica.
- **a) Togliere RNF-07 dai requisiti e, nel lavoro sul codice, l'app `audit` (consigliata)**; restano sulle prenotazioni autore e motivo di cancellazioni e condoni, che il nuovo file chiede.
- b) Tenerlo come registro tecnico interno. Sconsigliata: il file lo esclude e REQ-ROLE-01 dice che non si registra chi agisce.

**D9 – Regola della revoca.** Il file dice: revoca alla 2ª penalità (REQ-PEN-04); la riabilitazione non azzera il conteggio e la penalità successiva revoca di nuovo (REQ-PEN-06); il diritto torna da solo se si scende sotto la soglia (REQ-PEN-08). Non dice cosa succede a chi è stato riabilitato con 2 penalità ancora attive.
- **a) (consigliata)** "Revocato" è uno stato salvato: si accende quando una **nuova** penalità porta le penalità non annullate a 2 o più; si spegne con la riabilitazione dell'admin oppure da solo quando un annullamento le porta sotto 2. L'avviso della 1ª penalità parte quando una nuova penalità lascia esattamente 1 penalità non annullata (come la decisione attuale del 2026-12-09). Non esiste un'email per la revoca (non è in REQ-NOT-02).
- b) Revocato si calcola sempre dal numero di penalità (2 o più = revocato). Sconsigliata: renderebbe inutile la riabilitazione.

**D10 – No-show di una prenotazione già pagata in anticipo.** Oggi (RF-51) non dà né debito né strike. Il nuovo file dice che il no-show dà sempre la penalità (REQ-PEN-01) e che quella da no-show la annulla l'admin dopo il pagamento (REQ-PEN-07).
- **a) (consigliata)** Penalità data anche se è già pagata; nessun debito; l'admin può annullarla subito, perché il pagamento c'è già. RF-51 si toglie.
- b) Nessuna penalità se è già pagata (come oggi). Sarebbe una regola non scritta nel file.

**D11 – Quando una partita diventa debito e quando scade.** REQ-PAY-04 dice che ogni partita giocata è "non pagata" finché l'admin non la segna; REQ-PEN-01 dà la penalità se il debito non è pagato 24 ore dopo la fine.
- **a) (consigliata)** Una prenotazione confermata conta come debito aperto **dall'inizio** della sessione (da lì non si cancella più e il prezzo è certamente dovuto); la penalità parte se alle 24 ore dopo la **fine** della sessione non è pagata né condonata. Per la cancellazione tardiva del socio vale la fine dell'orario cancellato.
- b) Debito dalla fine della sessione.

**D12 – Accesso: dettagli non scritti.**
- **a) (consigliata)** Blocco di **15 minuti** dopo il 5º errore in 15 minuti, contato per email anche se sconosciuta (come oggi, ma per email); sessione di **12 ore dall'accesso**, a prescindere dall'attività; password: solo la lunghezza minima di 10 caratteri.
- b) Indicare tu altri valori (durata del blocco, sessione a inattività).

**D13 – Cambio password e password dimenticata.** Il nuovo file non ha una pagina per cambiare password né un recupero autonomo.
- **a) (consigliata)** Nessuna pagina "Cambia password"; per una nuova password l'admin invia un nuovo codice di primo accesso (REQ-MEM-16). Si toglie la pagina attuale.
- b) Tenere anche la pagina "Cambia password" per il socio. Sarebbe una funzione non prevista.

**D14 – Formato del numero di tessera.** Il nuovo file dice solo che è obbligatorio e unico.
- **a) Tenere il formato attuale (consigliata)**: lettere A–Z e cifre, da 1 a 20, salvato in maiuscolo, scritto dall'admin. Non è smentito e i dati esistenti lo rispettano.
- b) Nessun formato: testo libero unico.

**D15 – Data di inizio della tessera.** REQ-MEM-10 parla di tessera "non ancora iniziata", ma il rinnovo parte sempre dal giorno stesso (REQ-MEM-08).
- **a) (consigliata)** Alla creazione l'admin indica la data di emissione, oggi come proposta o una data futura; il rinnovo parte sempre dal giorno del rinnovo. Una tessera con emissione futura non permette di prenotare.
- b) Emissione sempre il giorno della creazione (allora REQ-MEM-10 non può mai capitare).

**D16 – Prezzi.** REQ-BOOK-14 ammette che la tariffa cambi, ma tra le funzioni e le pagine dell'admin non c'è la modifica dei prezzi.
- **a) (consigliata)** Nessuna pagina dei prezzi per l'admin; le tariffe sono quelle della tabella 3.1 e si cambiano solo con un intervento tecnico; resta la copia del prezzo sulla prenotazione. RF-05 si toglie.
- b) Tenere la pagina "Prezzi" dell'admin.

**D17 – Blocchi dei campi, disattivazione, campo attivo.** Il nuovo file non li contiene.
- **a) Togliere tutti e tre (consigliata)**: per la manutenzione l'admin riserva il campo a nome dell'ASD (REQ-BOOK-09); al posto della disattivazione ci sono revoca e cancellazione dei dati; gli account di admin e controllo ingresso si gestiscono con il comando (REQ-ACC-07).
- b) Tenerne qualcuno (indicare quale) come scostamento.

**D18 – Requisiti attuali non citati ma non smentiti.** RF-45 (nessuna modifica di una prenotazione) e la seconda parte di RF-26 (un debito non impedisce di prenotare).
- **a) (consigliata)** Non scriverli come requisiti: seguono già dal nuovo file (non c'è una funzione di modifica; i debiti non sono tra le verifiche di REQ-BOOK-03). Si citano solo nella tabella di corrispondenza come "non più un requisito a parte".
- b) Tenerli come requisiti espliciti, segnati come aggiunti.

**D19 – Privacy: "ultima attività".** REQ-PRIV-03 e 04 contano da "l'ultima attività" senza definirla.
- **a) (consigliata)** La data più recente tra: ultimo accesso, fine dell'ultima prenotazione (anche come beneficiario), ultimo rinnovo della tessera, ultimo pagamento, rimborso o condono.
- b) Solo l'ultimo accesso.

**D20 – Funzionamento solo locale (REQ-NFR-04).** Oggi c'è una guida per un server vero con dominio e Caddy.
- **a) (consigliata)** I requisiti descrivono solo la fase locale: tutto ascolta su `127.0.0.1`, HTTPS con il certificato locale di Caddy, email verso un server di posta locale (per esempio Mailpit, da concordare quando si arriva al codice). Il deploy su un server resta fuori da questa fase: `docs/deploy.md` si segna come "fase successiva".
- b) Tenere il deploy su server tra i requisiti.

**D21 – CI.** "Nessuna CI/CD remota" contro GitHub Actions attuale.
- **a) (consigliata)** Togliere `.github/workflows/tests.yml` (nel lavoro sul codice) e il badge dal `README.md`; i test si eseguono sul PC prima di ogni PR. GitHub resta per il codice e le PR.
- b) Tenere la CI come scostamento.

**D22 – Nomi nei documenti.** Il nuovo file dice socio, penalità, revoca, riabilitazione, amministratore, controllo ingresso, sessione.
- **a) Usare i nomi nuovi in tutti i documenti (consigliata)**; nel glossario una riga "prima si chiamava" (tesserato, strike, blocco, sblocco). Nell'interfaccia l'admin resta «admin» come dice REQ-ROLE-01.
- b) Tenere i nomi attuali nei documenti.

**D23 – Cruscotto: "incassato netto".** REQ-DASH-02 non dice se conta anche le quote della tessera (5 €).
- **a) (consigliata)** Sì: incassato netto del mese = pagamenti delle prenotazioni + quote della tessera − rimborsi, tutti in contanti.
- b) Solo prenotazioni meno rimborsi.

**D24 – Dati di prova in un database separato (REQ-NFR-07).** Il file non dice come separarli.
- **a) (consigliata)** Un secondo database nello stesso PostgreSQL (per esempio `prenotazioni_demo`), scelto da una variabile di configurazione; il comando dei dati di prova rifiuta di partire sul database dei dati veri.
- b) Un secondo contenitore PostgreSQL solo per le dimostrazioni.

**D25 – Pagina dopo l'accesso (REQ-ROLE-04).**
- **a) (consigliata)** Socio → Bacheca; admin → Cruscotto; controllo ingresso → elenco del giorno.
- b) Socio → "Le mie prenotazioni".

**D26 – Riserva dell'ASD e beneficiario.** Il file non dice fino a quando si può assegnare il beneficiario, né se si può cambiare; e non dice se il socio può cancellare una prenotazione fatta dall'admin **per conto suo** (REQ-BOOK-08), diversa dalla riserva dell'ASD (REQ-BOOK-11).
- **a) (consigliata)** Il beneficiario si assegna una sola volta e solo prima dell'inizio (i limiti di REQ-BOOK-10 contano sulle prenotazioni non iniziate); per cambiarlo, si cancella e si riserva di nuovo. Una prenotazione fatta per conto del socio è sua a tutti gli effetti: la può cancellare con le regole normali.
- b) Beneficiario modificabile fino all'inizio.

**D27 – Penalità a tempo (REQ-PEN-11).** Nessuna scelta di regola: le penalità scadute si applicano al momento in cui servono (prima di prenotare, quando si apre una pagina) e con un comando periodico, come chiede il file. Lo segno perché cambia il servizio `scheduler`.

**D28 – Ritardo e presenza (REQ-GATE-02 e 04).** Il file dice che si può segnare "presente" anche dopo l'ora di inizio, ma anche che chi arriva dopo l'inizio è assente.
- **a) (consigliata)** Il sistema non decide chi è in ritardo: lo decide chi sta all'ingresso. "Presente" si può segnare per tutto il giorno, anche dopo l'inizio (per esempio se lo si registra in ritardo), finché la prenotazione non è "non presente"; un "non presente" lo annulla solo l'admin (REQ-GATE-06).
- b) Dopo l'ora di inizio solo "non presente".

## 6. Prossimi passi

1. Risposte dell'utente a D1–D28.
2. Plan: piano breve della riscrittura dei documenti (sezioni del nuovo `requisiti-prenotazione-campi.md`, righe di `decisioni.md`, `CLAUDE.md`, `handoff.md`), da approvare.
3. Execute: riscrittura dei soli documenti, sul branch scelto in D4.
4. Verifica: ogni REQ-… di `ASD-Richieste.md` presente nel nuovo documento (elenco dei mancanti vuoto), poi `git diff` dei documenti. Nessun commit senza richiesta.
5. Dopo: piano del lavoro sul codice (riscrittura o adattamento, secondo D1), un pezzo alla volta.

## 7. Esecuzione (14/12/2026)

Piano seguito, dopo il "procedi" dell'utente:

1. D4: commit `b850d56` su `feature/aspetto` con le sole modifiche dell'aspetto (440 test superati prima del commit), poi `feature/requisiti-asd` da `develop` aggiornato.
2. `requisiti-prenotazione-campi.md` riscritto con lo stile di prima (panoramica, glossario, tabelle, regole in breve, modello dati concettuale), gli ID REQ-…, le precisazioni delle decisioni D6–D28 accanto ai requisiti che toccano e la tabella di corrispondenza con gli ID ritirati.
3. `decisioni.md`: una riga per ogni decisione D1–D28, sezione "Decisioni superate dal 2026-12-14", ipotesi aperte aggiornate.
4. `CLAUDE.md` ("Stato attuale" e le regole toccate da D2 e D8) e `handoff.md`.
5. Verifica: ogni REQ-… di `ASD-Richieste.md` presente nel nuovo documento; `git diff` dei documenti all'utente. Nessun commit.
