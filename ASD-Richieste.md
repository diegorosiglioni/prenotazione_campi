# Requisiti — ASD Palle Girate

## 1. Contesto e obiettivi

L'ASD Palle Girate è un'associazione sportiva dilettantistica che gestisce un impianto con più campi. Oggi le prenotazioni avvengono per telefono, con carta e penna, o tramite il bar del paese. Il bar e l'ASD non sono sempre aperti e la comunicazione tra i canali è incoerente: si sono già verificate doppie prenotazioni dello stesso campo.

Il sistema deve centralizzare disponibilità e prenotazioni. I soci consultano da smartphone i campi occupati e prenotano da soli. Gli amministratori gestiscono le operazioni da uno schermo grande e continuano ad assistere chi prenota di persona. In inverno i campi sono quasi vuoti; in estate l'attività è intensa.

### 1.1 Obiettivi principali

- Rendere consultabile la disponibilità dei campi online e da smartphone.
- Consentire ai soci con tessera valida di prenotare autonomamente.
- Eliminare le doppie prenotazioni e gli errori di comunicazione.
- Permettere agli amministratori di gestire prenotazioni, tessere, pagamenti, debiti e penalità.
- Permettere a chi controlla l'ingresso di registrare presenze e assenze.
- Offrire una bacheca pubblica consultabile anche da chi non può prenotare.
- Offrire un cruscotto con i principali indicatori dell'attività.
- Rendere il servizio disponibile in italiano, inglese, francese e tedesco.

## 2. Perimetro del sistema

### 2.1 Incluso

- Bacheca pubblica della disponibilità.
- Creazione, consultazione e cancellazione delle prenotazioni.
- Controlli sulla validità della tessera e sui limiti di prenotazione.
- Registrazione dei soci e associazione tra socio, account e tessera.
- Gestione amministrativa di tessere, prenotazioni, pagamenti, debiti, rimborsi e penalità.
- Controllo dell'ingresso: presenze e mancate presentazioni.
- Notifiche via email ai soci.
- Cruscotto dell'amministratore.
- Gestione della privacy dei soci.
- Interfaccia multilingua.

### 2.2 Escluso

- Pagamenti online: i pagamenti avvengono in contanti.
- Assicurazione inclusa nella tessera e altri processi associativi che non riguardano prenotazioni e bacheca.
- Registro delle attività degli amministratori (audit log).
- Ruolo di super amministratore.
- App native per Android e iOS: il servizio è un sito web responsive.
- Sconti compensativi.
- Spostamento automatico delle prenotazioni cancellate.

## 3. Impianti, orari e tariffe

### 3.1 Impianti

| Impianto | Quantità | Durata di una prenotazione | Tariffa per prenotazione |
|---|---:|---:|---:|
| Calcio | 1 | 90 minuti | 60 € |
| Tennis | 2 | 60 minuti | 18 € |
| Pallacanestro | 1 | 60 minuti | 25 € |
| Bocce | 1 | 60 minuti | 10 € |

La tariffa vale per l'intera prenotazione standard, non per ora.

### 3.2 Orari

- **REQ-TIME-01** — Le prenotazioni sono possibili tutti i giorni, festivi inclusi.
- **REQ-TIME-02** — L'impianto è aperto dalle **08:00 alle 23:00**.
- **REQ-TIME-03** — Gli orari di inizio sono a intervalli di **15 minuti**.
- **REQ-TIME-04** — Ogni prenotazione deve terminare entro le 23:00. Ultimo inizio: 21:30 per il calcio, 22:00 per gli altri campi.
- **REQ-TIME-05** — Il sistema impedisce prenotazioni sovrapposte sullo stesso campo. Il vincolo è garantito a livello di dati, anche con richieste simultanee.
- **REQ-TIME-06** — Due prenotazioni consecutive sullo stesso campo (una finisce quando l'altra inizia) sono ammesse.
- **REQ-TIME-07** — Tutti gli orari sono nel fuso di Roma. Il cambio dell'ora legale non deve alterare le regole.

## 4. Utenti e ruoli

| Ruolo | Cosa può fare |
|---|---|
| Visitatore | Consulta la bacheca pubblica senza registrarsi. Non prenota. |
| Socio | Prenota, cancella le proprie prenotazioni, consulta il proprio stato, esporta i propri dati. |
| Amministratore | Gestisce soci, tessere, prenotazioni, pagamenti, debiti, rimborsi, penalità, email e cruscotto. Può fare tutto ciò che fa il controllo ingresso. |
| Controllo ingresso | Vede l'elenco delle prenotazioni del giorno e segna presenze e mancate presentazioni. |

- **REQ-ROLE-01** — Tutti gli amministratori hanno gli stessi permessi e risultano come «admin». Non si registra quale persona ha compiuto un'azione.
- **REQ-ROLE-02** — Possono esistere più account amministratore e più account di controllo ingresso.
- **REQ-ROLE-03** — Il ruolo è sempre determinato dall'account autenticato, mai da dati inviati nella richiesta.
- **REQ-ROLE-04** — Ogni ruolo vede solo le funzioni e i dati che gli spettano. Dopo l'accesso ciascuno arriva alla pagina del proprio ruolo.
- **REQ-ROLE-05** — Un socio vede solo i propri dati e le proprie prenotazioni; le prenotazioni di altri soci non risultano esistenti.

## 5. Soci, tessere e account

### 5.1 Dati del socio

- **REQ-MEM-01** — Dati obbligatori: nome, cognome, email, numero di tessera.
- **REQ-MEM-02** — Dato facoltativo: telefono (da 6 a 15 cifre, con eventuale `+` iniziale e separatori comuni). Lo vede e lo modifica solo l'amministratore.
- **REQ-MEM-03** — Non si raccolgono altri dati (età, indirizzo, codice fiscale).
- **REQ-MEM-04** — Email e numero di tessera sono unici. L'email è salvata senza spazi e in minuscolo; nomi vuoti o di soli spazi e email non valide sono rifiutati.
- **REQ-MEM-14** — L'amministratore cerca un socio per numero di tessera o lo sceglie dall'elenco completo, ordinato per cognome. Può filtrare i soci con debiti e quelli con la tessera in scadenza.
- **REQ-MEM-15** — Per ogni socio l'amministratore vede: dati, validità della tessera, stato di revoca, penalità (anche annullate), debiti aperti, rimborsi da fare.
- **REQ-MEM-16** — Dalla scheda del socio l'amministratore può: creare un nuovo socio, rinnovare la tessera, inviare un nuovo codice di primo accesso, modificare il telefono, registrare pagamenti e rimborsi, condonare debiti, annullare penalità, inviare sollecito di pagamento e promemoria di scadenza, riabilitare il socio, cancellarne le prenotazioni future, esportarne i dati, cancellarne i dati personali.

### 5.2 Tessera

- **REQ-MEM-05** — La tessera è obbligatoria per prenotare.
- **REQ-MEM-06** — La tessera è annuale. È valida dalle 00:00 del giorno di emissione o di rinnovo fino alle 23:59 del giorno prima dell'anniversario (ora di Roma). Una tessera emessa il 29 febbraio scade il 28 febbraio.
- **REQ-MEM-07** — Il costo di emissione e di rinnovo è di **5 €**, pagato in contanti di persona. Il sistema registra la quota come pagata.
- **REQ-MEM-08** — Il rinnovo è registrato dall'amministratore. La nuova validità parte dal giorno del rinnovo; i giorni residui della tessera precedente si perdono.
- **REQ-MEM-09** — È ammesso un solo rinnovo al giorno per socio (una sola quota).
- **REQ-MEM-10** — Una tessera non ancora iniziata non permette di prenotare.
- **REQ-MEM-11** — Una tessera scaduta permette di consultare la bacheca ma non di prenotare. Il sistema mostra il messaggio **«Tessera scaduta»**.
- **REQ-MEM-12** — Un socio non può prenotare una sessione che ricade oltre la scadenza della sua tessera.
- **REQ-MEM-13** — L'amministratore vede l'elenco dei soci con la tessera in scadenza nei **prossimi 7 giorni** e invia a ciascuno un promemoria via email. Non esiste un invio automatico.

### 5.3 Account e accesso

- **REQ-ACC-01** — Alla creazione del socio l'amministratore crea insieme socio, tessera e account.
- **REQ-ACC-02** — La password non è mai assegnata dall'amministratore. Il socio riceve per email un link di primo accesso con un codice monouso e sceglie da sé la password.
- **REQ-ACC-03** — Il codice monouso non è mai mostrato a schermo all'amministratore. Un nuovo codice invalida i precedenti. Se il socio non ha ancora un account, la richiesta di un nuovo codice lo crea.
- **REQ-ACC-04** — Accesso con email e password; uscita con logout.
- **REQ-ACC-05** — Il codice monouso vale 72 ore; la password ha almeno 10 caratteri; la sessione dura 12 ore.
- **REQ-ACC-06** — Dopo **5 tentativi sbagliati in 15 minuti** per la stessa email, l'accesso è bloccato temporaneamente.
- **REQ-ACC-07** — Gli account di amministratore e di controllo ingresso sono creati da un amministratore tecnico con un comando, non dal sito.
- **REQ-ACC-08** — L'accesso fallisce sempre con lo stesso messaggio, sia per email sconosciuta sia per password errata.
- **REQ-ACC-09** — Sessioni e codici monouso scaduti sono eliminati periodicamente.

## 6. Bacheca pubblica

- **REQ-UI-01** — La bacheca è visibile a tutti, senza accesso.
- **REQ-UI-02** — Per ogni campo e orario mostra solo lo stato: **libero**, **prenotato** o **non disponibile**. Non mostra mai chi ha prenotato.
- **REQ-UI-03** — Gli orari già passati sono «non disponibili», liberi o prenotati che fossero.
- **REQ-UI-04** — Si può consultare qualunque data; oltre i 14 giorni gli orari sono «non disponibili».
- **REQ-UI-05** — Un orario è «prenotato» se una prenotazione che iniziasse lì si sovrapporrebbe a una prenotazione esistente.
- **REQ-UI-06** — Il socio che ha effettuato l'accesso vede evidenziate le proprie prenotazioni.
- **REQ-UI-07** — In cima a ogni colonna c'è la foto del campo, così si riconosce subito. Su schermo stretto si mostra un campo alla volta, scelto da una schermata con le foto dei campi.
- **REQ-UI-08** — All'apertura del sito compare una breve animazione con logo e nome dell'ASD (circa 1 secondo, una volta per sessione del browser). Si salta con un clic e non compare se il sistema chiede meno movimento.

## 7. Prenotazioni

### 7.1 Prenotazione del socio

- **REQ-BOOK-01** — Il socio sceglie campo, data e orario libero e conferma. La prenotazione non richiede approvazione.
- **REQ-BOOK-02** — Prima della conferma il sistema mostra campo, giorno, orario di inizio e di fine e prezzo.
- **REQ-BOOK-03** — Prima di confermare, il sistema verifica: tessera valida, diritto di prenotare non revocato, presa visione dell'informativa privacy, limiti rispettati, orario libero.
- **REQ-BOOK-04** — Anticipo massimo: **14 giorni** di calendario.
- **REQ-BOOK-05** — Ogni socio può avere al massimo **3 prenotazioni attive** in totale, su tutti i campi. È attiva una prenotazione confermata non ancora iniziata. Le prenotazioni iniziate, concluse o cancellate non contano.
- **REQ-BOOK-06** — Si possono prenotare entrambi i campi da tennis nello stesso orario; ogni campo conta come una prenotazione.
- **REQ-BOOK-07** — Due richieste simultanee dello stesso socio non possono superare il limite di 3.

### 7.2 Prenotazioni inserite dall'amministratore

- **REQ-BOOK-08** — L'amministratore può prenotare per conto di un socio. La prenotazione è intestata al socio e segue esattamente le sue regole (tessera, 3 attive, 14 giorni).
- **REQ-BOOK-09** — L'amministratore può riservare un campo a nome dell'ASD. Senza beneficiario valgono solo le regole di orario, di anticipo e di sovrapposizione; non c'è importo dovuto e l'elenco del giorno non mostra nomi.
- **REQ-BOOK-10** — L'amministratore può poi assegnare la prenotazione riservata a un socio beneficiario, senza cambiarne l'intestatario. Per il beneficiario contano limiti e tessera; importo e penalità sono a suo carico.
- **REQ-BOOK-11** — Il socio beneficiario non può cancellare da sé la prenotazione riservata dall'amministratore; la cancella solo l'amministratore.

### 7.3 Cancellazione da parte del socio

- **REQ-CAN-01** — Il socio cancella solo le proprie prenotazioni.
- **REQ-CAN-02** — La cancellazione è gratuita fino a **2 ore** prima dell'inizio (esattamente 2 ore prima è ancora gratuita). Il calcolo usa il tempo reale, anche al cambio d'ora.
- **REQ-CAN-03** — Oltre quel termine il prezzo del campo resta dovuto, ma l'orario torna libero e prenotabile.
- **REQ-CAN-04** — Prima di una cancellazione a pagamento il sito avvisa il socio dell'addebito.
- **REQ-CAN-05** — Il socio può indicare un motivo della cancellazione (al massimo 255 caratteri).

### 7.4 Cancellazione da parte dell'amministratore

- **REQ-ADM-01** — L'amministratore può cancellare qualunque prenotazione, anche all'ultimo momento, per esigenze straordinarie. Non comporta mai addebito.
- **REQ-ADM-02** — L'amministratore può indicare un motivo (al massimo 255 caratteri), visibile al socio.
- **REQ-ADM-03** — Il socio riceve un'email per ogni cancellazione dell'amministratore, con il motivo. Nessuna email se la prenotazione era riservata all'ASD senza beneficiario.
- **REQ-ADM-04** — Nessuno spostamento automatico: se vuole, il socio prenota di nuovo da solo.
- **REQ-ADM-05** — Nessuno sconto compensativo.

### 7.5 Regole comuni

- **REQ-BOOK-12** — Una prenotazione iniziata o conclusa non si può cancellare, nemmeno dall'amministratore.
- **REQ-BOOK-13** — Il socio vede nelle proprie prenotazioni, dalla più recente: campo, orario, importo, stato del pagamento, motivo e autore di ogni cancellazione.
- **REQ-BOOK-14** — Il prezzo è copiato nella prenotazione al momento della conferma: un cambio di tariffa non modifica le prenotazioni già fatte.
- **REQ-BOOK-15** — Stati di una prenotazione: confermata, cancellata (dal socio, dall'amministratore), non presente. Una prenotazione cancellata o non presente non occupa più il campo.

### 7.6 Giornata dell'amministratore

- **REQ-DAY-01** — L'amministratore vede la griglia di tutti i campi per un giorno, a righe di 15 minuti dalle 08:00 alle 23:00, dai 30 giorni precedenti ai 14 successivi.
- **REQ-DAY-02** — Per ogni prenotazione vede: socio e tessera, orario, prezzo, importo dovuto, pagato o no, condono, penalità, presenza, rimborso da fare.
- **REQ-DAY-03** — Da un orario libero prenota per un socio o riserva il campo per l'ASD.
- **REQ-DAY-04** — Da una prenotazione: assegna il beneficiario, cancella con motivo e conferma, segna pagata o non pagata, condona il debito, annulla la penalità, segna presente o non presente, annulla un non presente.
- **REQ-DAY-05** — Ogni azione mostra un esito chiaro; i pulsanti restano disattivati finché la riga non è aggiornata.

## 8. Controllo ingresso

- **REQ-GATE-01** — Chi controlla l'ingresso vede l'elenco delle prenotazioni di un giorno: campo, orario di inizio e fine, stato, nome, cognome, numero di tessera. Non vede email né telefono.
- **REQ-GATE-02** — Può segnare **«presente»** chi arriva, dal giorno della prenotazione e anche dopo l'ora di inizio. Il segno si può togliere se messo per errore. La presenza non incide su importi, pagamenti o penalità.
- **REQ-GATE-03** — Può segnare **«non presente»** dall'ora di inizio della prenotazione, con conferma. Non si può segnare su un socio già presente. Non c'è un limite di tempo per farlo.
- **REQ-GATE-04** — Nessuna tolleranza di ritardo: chi arriva dopo l'ora di inizio è considerato assente (esempio: partita alle 14:00, arrivo alle 14:10).
- **REQ-GATE-05** — Il campo di un socio assente non si libera automaticamente: la prenotazione occupa l'orario finché non è segnata «non presente».
- **REQ-GATE-06** — Un «non presente» sbagliato lo annulla **solo l'amministratore**. La prenotazione torna una partita giocata, il prezzo resta dovuto con le regole di pagamento, la penalità del no-show è tolta e il socio riceve un'email «Penalità annullata». Se il socio resta revocato, va riabilitato a mano.
- **REQ-GATE-07** — Una prenotazione riservata all'ASD senza beneficiario compare nell'elenco senza nomi; segnarla «non presente» non dà penalità.
- **REQ-GATE-08** — L'elenco è ordinato per ora e campo. Si consulta il giorno corrente e fino a 30 giorni prima. Anche l'amministratore accede a questa pagina.
- **REQ-GATE-09** — Segnare due volte «non presente» la stessa prenotazione non aggiunge né addebiti né penalità.

## 9. Pagamenti, debiti e penalità

### 9.1 Pagamenti

- **REQ-PAY-01** — Nessun pagamento online. Tutti i pagamenti sono in contanti.
- **REQ-PAY-02** — Per ogni prenotazione il sistema registra se l'importo è **pagato** o **non pagato**.
- **REQ-PAY-03** — Importo dovuto: il prezzo per una partita giocata; il prezzo per una cancellazione tardiva o un no-show; nulla per una cancellazione gratuita, per una prenotazione dell'ASD senza beneficiario o per un debito condonato.
- **REQ-PAY-04** — Ogni partita giocata risulta «non pagata» finché l'amministratore non la segna «pagata». Si può segnare «pagata» anche prima dell'inizio (pagamento anticipato).
- **REQ-PAY-05** — L'amministratore può riportare una prenotazione a «non pagata», salvo che la relativa penalità sia già stata annullata o che sia già stato registrato un rimborso.
- **REQ-PAY-06** — L'amministratore vede i debiti aperti di ogni socio, dal più vecchio, distinguendo partite, cancellazioni tardive e no-show.
- **REQ-PAY-07** — L'amministratore può condonare un debito in casi eccezionali, con un motivo. Il condono impedisce una penalità futura ma non annulla quella già data.

### 9.2 Rimborsi

- **REQ-REF-01** — Se una prenotazione già pagata viene cancellata senza addebito (dal socio in tempo o dall'amministratore), risulta **«da rimborsare»**.
- **REQ-REF-02** — L'amministratore vede i rimborsi da fare e registra il rimborso effettuato (contanti, di persona). Il pagamento originale resta registrato.

### 9.3 Penalità

- **REQ-PEN-01** — Danno una penalità: la mancata presentazione (no-show) e un debito non pagato **24 ore dopo la fine** della sessione.
- **REQ-PEN-02** — Ogni evento dà al massimo una penalità: il debito non pagato di un no-show non aggiunge una seconda penalità.
- **REQ-PEN-03** — **1ª penalità:** il socio riceve un avviso via email.
- **REQ-PEN-04** — **2ª penalità:** il socio perde il diritto di prenotare. Account, tessera e storico restano. Non ci sono eccezioni (nessun blocco al 3º caso).
- **REQ-PEN-05** — Le penalità non scadono.
- **REQ-PEN-06** — L'amministratore può riabilitare un socio revocato. La riabilitazione non azzera il conteggio: la penalità successiva lo revoca di nuovo.
- **REQ-PEN-07** — Una penalità si annulla **solo se il socio paga**. Quella nata da un debito si annulla da sola quando l'amministratore segna il debito «pagato»; quella da no-show la annulla l'amministratore a mano, dopo il pagamento.
- **REQ-PEN-08** — Se, dopo l'annullamento, il socio scende sotto la soglia di revoca, il diritto di prenotare torna da solo.
- **REQ-PEN-09** — Il no-show di un socio già revocato si registra comunque: si addebita, il conteggio sale, nessun nuovo avviso.
- **REQ-PEN-10** — Le prenotazioni future di un socio revocato le cancella l'amministratore con un'unica azione: nessun addebito, motivo «socio revocato», email al socio. La riabilitazione non le ripristina.
- **REQ-PEN-11** — Le penalità scadute sono applicate prima di ogni prenotazione, nelle consultazioni e periodicamente.

## 10. Notifiche email

- **REQ-NOT-01** — Le email sono solo in italiano.
- **REQ-NOT-02** — Email automatiche: link di primo accesso; avviso della 1ª penalità; cancellazione da parte dell'amministratore; penalità annullata dopo la correzione di un no-show.
- **REQ-NOT-03** — Email su comando dell'amministratore: promemoria di scadenza della tessera; sollecito di pagamento con l'elenco dei debiti aperti.
- **REQ-NOT-04** — L'esito di ogni email è conservato. L'amministratore vede le email inviate e non consegnate e può rimandare quelle non consegnate.
- **REQ-NOT-05** — Un problema del server di posta non deve far fallire l'operazione che ha generato l'email: l'email resta in coda e parte più tardi.
- **REQ-NOT-06** — Ogni email è consegnata almeno una volta; in casi rarissimi può arrivare un doppione, mai un'email persa.
- **REQ-NOT-07** — Ogni email è messa in coda insieme all'operazione che la genera: se l'operazione fallisce, nessuna email parte.
- **REQ-NOT-08** — Il codice monouso è tolto dalla copia salvata dell'email dopo l'invio.
- **REQ-NOT-09** — Il link di primo accesso porta alla pagina di primo accesso con il codice già compilato. Il codice non è mai inviato al server come parte dell'indirizzo.
- **REQ-NOT-10** — Indirizzo del mittente e indirizzo del sito usato nei link sono configurabili.
- **REQ-NOT-11** — Pagina «Email» dell'amministratore: elenco delle email con data, destinatario, oggetto, tipo, esito e numero di tentativi; filtro per esito; pulsante per rimandare le non consegnate.

## 11. Cruscotto dell'amministratore

- **REQ-DASH-01** — **Oggi:** prenotazioni, occupazione dei campi, presenti, non presenti.
- **REQ-DASH-02** — **Soldi del mese:** incassato netto, da incassare e numero di soci con debiti, rimborsi da fare.
- **REQ-DASH-03** — **Soci:** attivi, in scadenza nei 7 giorni, revocati, nuovi nel mese.
- **REQ-DASH-04** — **Andamento:** grafico delle prenotazioni al giorno negli ultimi 30 giorni; grafico dell'occupazione per sport nel mese (08:00–23:00).
- **REQ-DASH-05** — **Avvisi:** email non consegnate, percentuale di non presenti nel mese.
- **REQ-DASH-06** — Dagli indicatori si raggiungono direttamente l'elenco filtrato dei soci (con debiti, in scadenza) e delle email non consegnate.
- **REQ-DASH-07** — Il cruscotto è visibile solo all'amministratore e si può aggiornare. Sono valide le prenotazioni confermate o non presenti; l'occupazione conta l'unione degli intervalli prenotati di ogni campo.
- **REQ-DASH-08** — I grafici non richiedono librerie esterne, mostrano il valore al passaggio del puntatore o al tocco e hanno una descrizione testuale per l'accessibilità.

## 12. Privacy dei soci

- **REQ-PRIV-01** — Il sito pubblica un'informativa privacy, in tutte le lingue dell'interfaccia, raggiungibile da ogni pagina. Contiene: titolare (nome, indirizzo ed email dell'ASD), dati trattati, finalità, base giuridica, chi vede i dati, tempi di conservazione, diritti dell'interessato, uso della memoria del browser (nessun cookie di profilazione), data della versione.
- **REQ-PRIV-02** — Il socio conferma la presa visione al primo accesso e a ogni nuova versione dell'informativa. Senza conferma non può fare nuove prenotazioni.
- **REQ-PRIV-03** — Dopo **24 mesi** dall'ultima attività il socio è archiviato: si cancellano email, telefono, accesso ed email salvate; nome, cognome e tessera restano sulle scritture contabili. Non si archivia chi ha debiti, rimborsi da fare o prenotazioni future.
- **REQ-PRIV-04** — Dopo **10 anni** dall'ultima attività i dati del socio sono resi anonimi.
- **REQ-PRIV-05** — Il socio può scaricare i propri dati in un file JSON. Lo può fare anche l'amministratore per conto del socio. Il file contiene dati del socio, quote della tessera, prenotazioni con importi, pagamenti, condoni, penalità, presenze, cancellazioni ed elenco delle email inviate (senza il testo).
- **REQ-PRIV-06** — Su richiesta del socio, l'amministratore cancella i suoi dati personali, con conferma. Valgono le stesse condizioni dell'archiviazione: prima vanno chiusi debiti, rimborsi e prenotazioni future, e il messaggio dice cosa fare.
- **REQ-PRIV-07** — Su un socio archiviato o anonimizzato non sono più possibili azioni (rinnovo, prenotazione, email, riabilitazione, nuovo codice di accesso), tranne l'esportazione dei dati e le operazioni contabili sulle prenotazioni passate.
- **REQ-PRIV-08** — La conservazione è applicata periodicamente da un comando, senza intervento manuale.

## 13. Interfaccia

- **REQ-UI-09** — Sito web responsive, usabile dal browser dello smartphone (Android e iOS).
- **REQ-UI-10** — Le pagine dell'amministratore sono pensate per lo schermo grande presente presso l'impianto (almeno 1280 px di larghezza) e restano usabili su schermi più piccoli.
- **REQ-UI-11** — Lingue: **italiano, inglese, francese e tedesco**, con cambio di lingua immediato e scelta ricordata dal browser. Tutti i testi sono tradotti.
- **REQ-UI-12** — Le date mostrano sempre giorno, ora e minuti, nel fuso di Roma, qualunque sia il fuso del dispositivo.
- **REQ-UI-13** — Gli errori sono mostrati con frasi chiare, comprensibili anche da utenti poco esperti.
- **REQ-UI-14** — Pagine dell'amministratore: Cruscotto, Giornata (griglia dei campi con pannello laterale; anche i 30 giorni passati), Soci (ricerca e filtri «con debiti» e «in scadenza»), Email.
- **REQ-UI-15** — Pagine del socio: bacheca, accesso, primo accesso, conferma della prenotazione, «Le mie prenotazioni» (prenotazioni, tessera, penalità, debiti, esportazione dei dati), privacy.
- **REQ-UI-16** — Grafica: tema chiaro, verde come colore principale, giallo per il giorno scelto e per gli elementi evidenziati, grigio per gli orari non disponibili; schede con angoli arrotondati; foto dei campi; carattere di sistema, nessun carattere scaricato. Nel piè di pagina, sempre in fondo alla pagina: link alla privacy e «© anno ASD Pallegirate», con l'anno corrente.
- **REQ-UI-17** — Intestazione con il logo dell'ASD, il menu e la scelta della lingua. La voce «Bacheca» è la prima per tutti; le altre dipendono dal ruolo. La pagina corrente è evidenziata.
- **REQ-UI-18** — La bacheca ha una barra dei giorni con frecce; il giorno scelto è evidenziato in giallo. Gli orari liberi hanno il pulsante «Prenota»; chi non ha effettuato l'accesso viene portato alla pagina di accesso.
- **REQ-UI-19** — Prima di ogni azione irreversibile (cancellazione, non presente, cancellazione dei dati, rinnovo con quota) il sito chiede conferma.

## 14. Requisiti non funzionali e vincoli

- **REQ-NFR-01 — coerenza dei dati:** nessuna doppia assegnazione di un campo, nessun superamento dei limiti e nessuna doppia penalità, anche con richieste simultanee.
- **REQ-NFR-02 — carico:** il sistema regge l'uso estivo, con circa 20 persone attive insieme. Obiettivo: nessun errore del server e 95% delle risposte sotto 1 secondo.
- **REQ-NFR-03 — sicurezza:** accesso al sito in HTTPS; password salvate solo in forma cifrata; token salvati solo come impronta; nessun segreto nel codice; limite ai tentativi di accesso; input non validi rifiutati senza errori del server; un'operazione fallita non lascia modifiche a metà e non viene mai segnalata come riuscita; documentazione tecnica dell'API non esposta; servizi interni non raggiungibili dall'esterno.
- **REQ-NFR-04 — funzionamento locale:** in questa fase il sistema funziona su un solo computer, senza hosting e senza servizi esterni a pagamento. Tutti i servizi ascoltano solo sull'indirizzo locale. Le email sono simulate da un server di posta locale e non arrivano ai destinatari reali.
- **REQ-NFR-05 — copie di sicurezza:** una copia giornaliera del database, con una procedura di ripristino.
- **REQ-NFR-06 — operazioni periodiche:** penalità scadute, invio delle email in coda, pulizia di sessioni e codici scaduti e conservazione dei dati sono eseguiti automaticamente a intervalli regolari. Se un'esecuzione salta, viene recuperata al riavvio.
- **REQ-NFR-07 — dati di prova:** un comando crea dati di prova per le dimostrazioni (soci in vari stati, amministratore, controllo ingresso, prenotazioni, debiti, rimborsi), in un database separato da quello dei dati veri.
- **REQ-NFR-08 — configurazione:** parametri e credenziali in un file di configurazione locale, escluso dal codice; un esempio senza segreti accompagna il codice.
- **REQ-NFR-09 — documentazione:** istruzioni per installare e avviare il sistema su un computer nuovo, per fermarlo, per fare e ripristinare le copie e per eseguire i test.

### 14.1 Vincoli tecnici

- Backend in Python con FastAPI.
- Database PostgreSQL 18 con migrazioni Alembic.
- Frontend Angular.
- Tutto il sistema in container Docker, avviabile con un solo comando.
- Sviluppo test-driven; i test girano su PostgreSQL reale.
- Nessuna CI/CD remota.
- Codice in inglese, documentazione in italiano.

## 15. Regole di business riepilogative

1. La tessera è obbligatoria per prenotare; scaduta o non ancora iniziata permette solo la consultazione.
2. La tessera dura un anno dal giorno di emissione o di rinnovo e costa 5 €, in contanti.
3. Si prenota al massimo 14 giorni prima, con al massimo 3 prenotazioni attive per socio.
4. Durate: calcio 90 minuti; tennis, pallacanestro e bocce 60 minuti. Inizi ogni 15 minuti, fine entro le 23:00.
5. La tariffa vale per prenotazione: calcio 60 €, tennis 18 €, pallacanestro 25 €, bocce 10 €.
6. La cancellazione è gratuita fino a 2 ore prima; dopo, il prezzo resta dovuto ma il campo si libera.
7. Una prenotazione iniziata non si cancella più.
8. L'amministratore prenota per i soci con le loro stesse regole e cancella senza addebito, avvisando il socio.
9. Il no-show si segna dall'ora di inizio; il prezzo resta dovuto e il campo non si libera da solo.
10. Un debito non pagato 24 ore dopo la fine della sessione dà una penalità; ogni evento dà al massimo una penalità.
11. Alla 1ª penalità il socio è avvisato; alla 2ª perde il diritto di prenotare.
12. Una penalità si annulla solo se il socio paga.
13. I pagamenti sono in contanti; lo stato pagato/non pagato è registrato dall'amministratore.
14. Le notifiche sui pagamenti e sulle scadenze partono solo su comando dell'amministratore.

## 16. Criteri minimi di verifica

- Un visitatore vede la bacheca senza nomi ma non può prenotare.
- Un socio con tessera scaduta riceve il messaggio «Tessera scaduta»; con tessera non ancora iniziata non può prenotare.
- Un socio non prenota oltre i 14 giorni, oltre la scadenza della tessera né oltre 3 prenotazioni attive.
- Due richieste simultanee sullo stesso orario e campo: una sola riesce.
- Le durate, gli inizi ogni 15 minuti e la fine entro le 23:00 sono rispettati.
- Una cancellazione 2 ore prima è gratuita; una più tardiva libera il campo ma lascia il prezzo dovuto.
- Una prenotazione iniziata non si cancella.
- L'amministratore prenota per un socio con le sue regole, riserva un campo per l'ASD e lo assegna a un beneficiario.
- Il controllo ingresso segna presente e non presente; l'amministratore annulla un non presente sbagliato.
- Un debito non pagato dopo 24 ore dà una penalità; alla seconda penalità il socio non prenota più; pagando, la penalità si annulla e il diritto torna.
- L'amministratore registra pagamenti, condoni e rimborsi e invia promemoria e solleciti; le email non consegnate si possono rimandare.
- Il socio conferma l'informativa privacy, scarica i propri dati e può chiederne la cancellazione.
- Il sito funziona da smartphone e sullo schermo grande, in italiano, inglese, francese e tedesco.
