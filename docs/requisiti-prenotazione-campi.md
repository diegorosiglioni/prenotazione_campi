# Requisiti – Prenotazione campi ASD Palle Girate

13/10/2026 · @diegogotty · revisione del 20/10/2026 · **riscritto il 14/12/2026** da `ASD-Richieste.md` (confronto e decisioni in `piani/11-allineamento-requisiti.md`)

## Panoramica

L'ASD Palle Girate è un'associazione sportiva dilettantistica con un impianto di 5 campi. Oggi si prenota per telefono, con carta e penna o al bar del paese. Il bar e l'ASD non sono sempre aperti e i canali non si parlano: capitano doppie prenotazioni dello stesso campo.

**Obiettivo.** Un sito unico per disponibilità e prenotazioni. I soci guardano da smartphone i campi occupati e prenotano da soli. Gli amministratori lavorano da uno schermo grande presso l'impianto e continuano ad aiutare chi prenota di persona. Chi sta all'ingresso segna chi arriva e chi non si presenta.

**Obiettivi principali**

- Disponibilità dei campi consultabile online e da smartphone.
- Prenotazione autonoma per i soci con tessera valida.
- Nessuna doppia prenotazione e nessun errore di comunicazione.
- Gestione da parte degli amministratori di prenotazioni, tessere, pagamenti, debiti e penalità.
- Registrazione di presenze e assenze da parte del controllo ingresso.
- Bacheca pubblica consultabile anche da chi non può prenotare.
- Cruscotto con i principali indicatori dell'attività.
- Servizio in italiano, inglese, francese e tedesco.

**Volumi attesi.** In inverno i campi sono quasi vuoti; in estate l'attività è intensa, con circa 20 persone attive insieme sul sito (REQ-NFR-02).

**Incluso**

- Bacheca pubblica della disponibilità.
- Creazione, consultazione e cancellazione delle prenotazioni.
- Controlli sulla validità della tessera e sui limiti di prenotazione.
- Registrazione dei soci e collegamento tra socio, account e tessera.
- Gestione amministrativa di tessere, prenotazioni, pagamenti, debiti, rimborsi e penalità.
- Controllo dell'ingresso: presenze e mancate presentazioni.
- Notifiche via email ai soci.
- Cruscotto dell'amministratore.
- Privacy dei soci.
- Interfaccia in più lingue.

**Fuori perimetro**

- Pagamenti online: si paga in contanti.
- Assicurazione inclusa nella tessera e altri processi dell'associazione che non riguardano prenotazioni e bacheca.
- Registro delle attività degli amministratori (registro azioni).
- Ruolo di super amministratore.
- App native per Android e iOS: il servizio è un sito web responsive.
- Sconti compensativi.
- Spostamento automatico delle prenotazioni cancellate.
- Messa online su un server con un dominio: in questa fase il sistema funziona su un solo computer (REQ-NFR-04).

**Convenzione sugli ID.** Ogni requisito ha l'ID di `ASD-Richieste.md` (REQ-…). Gli ID vecchi (RF per i funzionali, RNF per i non funzionali) sono ritirati e non vengono mai dati ad altro; la tabella in fondo dice dove è finito ciascuno. Le decisioni prese sono registrate in `decisioni.md`; quelle che precisano un requisito sono citate accanto con il loro numero (D… di `piani/11-allineamento-requisiti.md`).

## Glossario

| Termine | Significato |
| --- | --- |
| Visitatore | Chi apre il sito senza accedere: vede solo la bacheca |
| Socio | Persona iscritta all'ASD, con tessera e account. Prima si chiamava "tesserato" |
| Amministratore (admin) | Chi gestisce il sito presso l'impianto. Ci possono essere più account, tutti uguali |
| Controllo ingresso | Chi sta all'ingresso e segna presenze e mancate presentazioni |
| Tessera valida | Tessera già iniziata e non ancora scaduta (REQ-MEM-06) |
| Quota | I 5 € pagati in contanti per emettere o rinnovare la tessera |
| Sessione (di gioco) | L'intervallo prenotato: 90 minuti per il calcio, 60 per gli altri campi. Prima si chiamava "slot" |
| Sessione (di accesso) | Il tempo in cui si resta collegati dopo l'accesso (REQ-ACC-05) |
| Prenotazione attiva | Prenotazione confermata non ancora iniziata (REQ-BOOK-05) |
| Prenotazione riservata all'ASD | Prenotazione fatta dall'admin a nome dell'ASD, con o senza socio beneficiario (REQ-BOOK-09) |
| Beneficiario | Socio a cui l'admin assegna una prenotazione riservata all'ASD (REQ-BOOK-10) |
| Partita giocata | Prenotazione confermata già iniziata, non segnata "non presente" |
| Cancellazione tardiva | Cancellazione del socio a meno di 2 ore dall'inizio: il prezzo resta dovuto (REQ-CAN-03) |
| Non presente (no-show) | Il socio non si è presentato all'ora di inizio (REQ-GATE-03, 04) |
| Debito | Importo dovuto e non ancora pagato né condonato |
| Condono | Rinuncia dell'admin a un debito, con un motivo (REQ-PAY-07) |
| Rimborso da fare | Contanti da restituire per una prenotazione pagata e cancellata senza addebito (REQ-REF-01) |
| Penalità | Sanzione per un no-show o per un debito non pagato in tempo. Prima si chiamava "strike" |
| Revoca | Perdita del diritto di prenotare alla 2ª penalità. Prima si chiamava "blocco dell'account" |
| Riabilitazione | Restituzione del diritto di prenotare da parte dell'admin. Prima si chiamava "sblocco" |
| Codice di primo accesso | Codice monouso mandato per email per scegliere la password (REQ-ACC-02) |
| Archiviazione | Cancellazione dei dati di contatto e di accesso di un socio inattivo; nome, cognome e tessera restano sulle scritture contabili (REQ-PRIV-03) |
| Anonimizzazione | Cancellazione definitiva dei dati che identificano il socio (REQ-PRIV-04) |
| Bacheca | La griglia pubblica della disponibilità dei campi |
| Giornata | La griglia di tutti i campi di un giorno per l'admin, con pannello laterale (REQ-DAY-01) |
| Cruscotto | La pagina dell'admin con gli indicatori dell'attività (sezione "Cruscotto") |

## Campi, orari e tariffe

Ci sono 5 campi. La tariffa vale per l'intera prenotazione, non per ora.

| Campo | Quantità | Durata di una prenotazione | Tariffa per prenotazione |
| --- | --- | --- | --- |
| Calcio | 1 | 90 min | €60 |
| Tennis | 2 | 60 min | €18 |
| Pallacanestro | 1 | 60 min | €25 |
| Bocce | 1 | 60 min | €10 |

I due campi da tennis sono distinti: si prenota il campo 1 o il campo 2. Le tariffe non si cambiano dal sito: nessuna pagina dell'admin le modifica; un cambio è un intervento tecnico (D16).

**REQ-TIME-01.** Si prenota tutti i giorni, festivi inclusi.

**REQ-TIME-02.** L'impianto è aperto dalle 08:00 alle 23:00.

**REQ-TIME-03.** Gli orari di inizio sono a passi di 15 minuti (08:00, 08:15, 08:30…).

**REQ-TIME-04.** Ogni prenotazione finisce entro le 23:00. Ultimo inizio: 21:30 per il calcio, 22:00 per gli altri campi.

**REQ-TIME-05. Nessuna sovrapposizione.** Il sistema impedisce prenotazioni sovrapposte, anche solo in parte, sullo stesso campo. Il vincolo è garantito nel database, anche con richieste simultanee.

**REQ-TIME-06.** Due prenotazioni consecutive sullo stesso campo (una finisce quando l'altra inizia) sono ammesse.

**REQ-TIME-07.** Tutti gli orari sono nel fuso di Roma (Europe/Rome). Il cambio dell'ora legale non altera le regole.

## Utenti e ruoli

| Ruolo | Cosa può fare |
| --- | --- |
| Visitatore | Consulta la bacheca senza registrarsi. Non prenota |
| Socio | Prenota, cancella le proprie prenotazioni, consulta il proprio stato, esporta i propri dati |
| Amministratore | Gestisce soci, tessere, prenotazioni, pagamenti, debiti, rimborsi, penalità, email e cruscotto. Può fare tutto ciò che fa il controllo ingresso |
| Controllo ingresso | Vede l'elenco delle prenotazioni del giorno e segna presenze e mancate presentazioni |

**REQ-ROLE-01.** Tutti gli amministratori hanno gli stessi permessi e risultano come «admin». Non si registra quale persona ha compiuto un'azione.

**REQ-ROLE-02.** Possono esistere più account amministratore e più account di controllo ingresso.

**REQ-ROLE-03.** Il ruolo viene sempre dall'account che ha fatto l'accesso, mai da dati inviati nella richiesta.

**REQ-ROLE-04.** Ogni ruolo vede solo le funzioni e i dati che gli spettano. Dopo l'accesso ciascuno arriva alla pagina del proprio ruolo: socio sulla Bacheca, admin sul Cruscotto, controllo ingresso sull'elenco del giorno (D25).

**REQ-ROLE-05.** Un socio vede solo i propri dati e le proprie prenotazioni; le prenotazioni degli altri soci, per lui, non esistono (il sito risponde come per una pagina che non c'è).

## Soci, tessere e account

### Dati del socio

**REQ-MEM-01.** Dati obbligatori: nome, cognome, email, numero di tessera. Il numero di tessera lo scrive l'admin: lettere A–Z e cifre, da 1 a 20 caratteri, salvato in maiuscolo (D14).

**REQ-MEM-02.** Dato facoltativo: telefono, da 6 a 15 cifre, con un eventuale `+` iniziale e i separatori comuni. Lo vede e lo modifica solo l'admin.

**REQ-MEM-03.** Non si raccolgono altri dati (età, indirizzo, codice fiscale).

**REQ-MEM-04.** Email e numero di tessera sono unici. L'email si salva senza spazi e in minuscolo; si rifiutano nomi vuoti o di soli spazi e email non valide.

**REQ-MEM-14.** L'admin cerca un socio per numero di tessera o lo sceglie dall'elenco completo, ordinato per cognome. Può filtrare i soci con debiti e quelli con la tessera in scadenza.

**REQ-MEM-15.** Per ogni socio l'admin vede: dati, validità della tessera, revoca, penalità (anche annullate), debiti aperti, rimborsi da fare.

**REQ-MEM-16.** Dalla scheda del socio l'admin può: creare un nuovo socio, rinnovare la tessera, inviare un nuovo codice di primo accesso, modificare il telefono, registrare pagamenti e rimborsi, condonare debiti, annullare penalità, inviare il sollecito di pagamento e il promemoria di scadenza, riabilitare il socio, cancellarne le prenotazioni future, esportarne i dati, cancellarne i dati personali.

### Tessera

**REQ-MEM-05.** La tessera è obbligatoria per prenotare.

**REQ-MEM-06.** La tessera è annuale: vale dalle 00:00 del giorno di emissione o di rinnovo fino alle 23:59 del giorno prima dell'anniversario, ora di Roma. Una tessera emessa il 29 febbraio scade il 28 febbraio.

**REQ-MEM-07.** Emissione e rinnovo costano 5 €, pagati in contanti di persona. Il sistema registra la quota come pagata.

**REQ-MEM-08.** Il rinnovo lo registra l'admin. La nuova validità parte dal giorno del rinnovo; i giorni rimasti della tessera precedente si perdono.

**REQ-MEM-09.** Un solo rinnovo al giorno per socio (una sola quota).

**REQ-MEM-10.** Una tessera non ancora iniziata non permette di prenotare. Alla creazione del socio l'admin indica la data di emissione: oggi, come proposta, o una data futura (D15).

**REQ-MEM-11.** Con la tessera scaduta il socio consulta la bacheca ma non prenota; il sito mostra il messaggio **«Tessera scaduta»**.

**REQ-MEM-12.** Un socio non può prenotare una sessione che cade oltre la scadenza della sua tessera.

**REQ-MEM-13.** L'admin vede l'elenco dei soci con la tessera in scadenza nei prossimi 7 giorni e manda a ciascuno un promemoria via email. Non c'è un invio automatico.

### Account e accesso

**REQ-ACC-01.** Quando crea un socio, l'admin crea insieme socio, tessera e account.

**REQ-ACC-02.** L'admin non assegna mai la password. Il socio riceve per email un link di primo accesso con un codice monouso e sceglie da sé la password.

**REQ-ACC-03.** Il codice monouso non si vede mai sullo schermo dell'admin. Un codice nuovo rende non validi quelli precedenti. Se il socio non ha ancora un account, la richiesta di un nuovo codice lo crea. Per una password dimenticata l'admin manda un nuovo codice: non c'è una pagina per cambiare la password né un recupero autonomo (D13).

**REQ-ACC-04.** Si accede con email e password; si esce con "Esci".

**REQ-ACC-05.** Il codice monouso vale 72 ore. La password ha almeno 10 caratteri, senza altre regole. La sessione di accesso dura 12 ore dal momento dell'accesso, anche se si usa il sito (D12).

**REQ-ACC-06.** Dopo 5 tentativi sbagliati in 15 minuti per la stessa email (anche sconosciuta), l'accesso per quell'email è bloccato per 15 minuti (D12).

**REQ-ACC-07.** Gli account di amministratore e di controllo ingresso li crea l'amministratore tecnico con un comando, non dal sito.

**REQ-ACC-08.** Un accesso fallito dà sempre lo stesso messaggio, sia per un'email sconosciuta sia per una password sbagliata.

**REQ-ACC-09.** Sessioni di accesso e codici monouso scaduti si cancellano periodicamente.

## Bacheca pubblica

**REQ-UI-01.** La bacheca è visibile a tutti, senza accesso.

**REQ-UI-02.** Per ogni campo e orario mostra solo lo stato: **libero**, **prenotato** o **non disponibile**. Non mostra mai chi ha prenotato.

**REQ-UI-03.** Gli orari già passati sono «non disponibili», che fossero liberi o prenotati.

**REQ-UI-04.** Si può guardare qualsiasi data; oltre i 14 giorni gli orari sono «non disponibili».

**REQ-UI-05.** Un orario è «prenotato» se una prenotazione che iniziasse lì si sovrapporrebbe a una prenotazione esistente.

**REQ-UI-06.** Il socio che ha fatto l'accesso vede evidenziate le proprie prenotazioni.

**REQ-UI-07.** In cima a ogni colonna c'è la foto del campo, così si riconosce subito. Su schermo stretto si vede un campo alla volta, scelto da una schermata con le foto dei campi. Finché l'ASD non manda le foto vere si usano immagini provvisorie dichiarate come tali (D6).

**REQ-UI-08.** All'apertura del sito compare una breve animazione con logo e nome dell'ASD (circa 1 secondo, una volta per sessione del browser). Si salta con un clic e non compare se il sistema chiede meno movimento.

## Prenotazioni

### Prenotazione del socio

**REQ-BOOK-01.** Il socio sceglie campo, data e orario libero e conferma. La prenotazione non richiede approvazione.

**REQ-BOOK-02.** Prima della conferma il sito mostra campo, giorno, orario di inizio e di fine e prezzo.

**REQ-BOOK-03.** Prima di confermare il sistema verifica: tessera valida, diritto di prenotare non revocato, presa visione dell'informativa privacy, limiti rispettati, orario libero.

**REQ-BOOK-04.** Si prenota al massimo 14 giorni di calendario prima.

**REQ-BOOK-05.** Ogni socio ha al massimo **3 prenotazioni attive** in tutto, su tutti i campi. È attiva una prenotazione confermata non ancora iniziata: quelle iniziate, concluse o cancellate non contano.

**REQ-BOOK-06.** Si possono prenotare entrambi i campi da tennis nello stesso orario; ogni campo conta come una prenotazione.

**REQ-BOOK-07.** Due richieste simultanee dello stesso socio non possono superare il limite di 3.

### Prenotazioni inserite dall'admin

**REQ-BOOK-08.** L'admin può prenotare per conto di un socio. La prenotazione è intestata al socio e segue esattamente le sue regole (tessera, 3 attive, 14 giorni). Il socio la può cancellare come le altre sue (D26).

**REQ-BOOK-09.** L'admin può riservare un campo a nome dell'ASD. Senza beneficiario valgono solo le regole di orario, di anticipo e di sovrapposizione; non c'è importo dovuto e l'elenco del giorno non mostra nomi.

**REQ-BOOK-10.** L'admin può poi assegnare la prenotazione riservata a un socio beneficiario, senza cambiarne l'intestatario. Per il beneficiario contano limiti e tessera; importo e penalità sono a suo carico. Il beneficiario si assegna una sola volta e solo prima dell'inizio; per cambiarlo si cancella e si riserva di nuovo (D26).

**REQ-BOOK-11.** Il beneficiario non può cancellare da sé la prenotazione riservata dall'admin: la cancella solo l'admin.

### Cancellazione da parte del socio

**REQ-CAN-01.** Il socio cancella solo le proprie prenotazioni.

**REQ-CAN-02.** La cancellazione è gratuita fino a 2 ore prima dell'inizio; esattamente 2 ore prima è ancora gratuita. Il calcolo usa il tempo reale, anche al cambio dell'ora.

**REQ-CAN-03.** Dopo quel limite il prezzo del campo resta dovuto, ma l'orario torna libero e prenotabile.

**REQ-CAN-04.** Prima di una cancellazione a pagamento il sito avvisa il socio dell'addebito.

**REQ-CAN-05.** Il socio può indicare un motivo della cancellazione (al massimo 255 caratteri).

### Cancellazione da parte dell'admin

**REQ-ADM-01.** L'admin può cancellare qualsiasi prenotazione, anche all'ultimo momento, per esigenze straordinarie. Non comporta mai un addebito.

**REQ-ADM-02.** L'admin può indicare un motivo (al massimo 255 caratteri), visibile al socio.

**REQ-ADM-03.** Il socio riceve un'email per ogni cancellazione dell'admin, con il motivo. Nessuna email se la prenotazione era riservata all'ASD senza beneficiario.

**REQ-ADM-04.** Nessuno spostamento automatico: se vuole, il socio prenota di nuovo da solo.

**REQ-ADM-05.** Nessuno sconto compensativo.

### Regole comuni

**REQ-BOOK-12.** Una prenotazione iniziata o conclusa non si può cancellare, nemmeno dall'admin.

**REQ-BOOK-13.** Il socio vede le proprie prenotazioni, dalla più recente: campo, orario, importo, stato del pagamento, motivo e autore di ogni cancellazione.

**REQ-BOOK-14.** Il prezzo si copia nella prenotazione al momento della conferma: un cambio di tariffa non modifica le prenotazioni già fatte.

**REQ-BOOK-15.** Stati di una prenotazione: **confermata**, **cancellata** (dal socio o dall'admin), **non presente**. Una prenotazione cancellata o non presente non occupa più il campo. Il pagamento è un'informazione a parte (REQ-PAY-02).

### Giornata dell'admin

**REQ-DAY-01.** L'admin vede la griglia di tutti i campi per un giorno, a righe di 15 minuti dalle 08:00 alle 23:00, dai 30 giorni precedenti ai 14 successivi.

**REQ-DAY-02.** Per ogni prenotazione vede: socio e tessera, orario, prezzo, importo dovuto, pagato o no, condono, penalità, presenza, rimborso da fare.

**REQ-DAY-03.** Da un orario libero prenota per un socio o riserva il campo per l'ASD.

**REQ-DAY-04.** Da una prenotazione: assegna il beneficiario, cancella con motivo e conferma, segna pagata o non pagata, condona il debito, annulla la penalità, segna presente o non presente, annulla un non presente.

**REQ-DAY-05.** Ogni azione mostra un esito chiaro; i pulsanti restano disattivati finché la riga non è aggiornata.

## Controllo ingresso

**REQ-GATE-01.** Chi controlla l'ingresso vede l'elenco delle prenotazioni di un giorno: campo, orario di inizio e fine, stato, nome, cognome, numero di tessera. Non vede email né telefono.

**REQ-GATE-02.** Può segnare **«presente»** chi arriva, dal giorno della prenotazione e anche dopo l'ora di inizio, finché la prenotazione non è «non presente». Il segno si può togliere se messo per errore. La presenza non cambia importi, pagamenti o penalità.

**REQ-GATE-03.** Può segnare **«non presente»** dall'ora di inizio della prenotazione, con conferma. Non si può segnare su un socio già presente. Non c'è un limite di tempo per farlo.

**REQ-GATE-04.** Nessuna tolleranza di ritardo: chi arriva dopo l'ora di inizio è considerato assente (esempio: partita alle 14:00, arrivo alle 14:10). Il sistema non decide chi è in ritardo: lo decide chi sta all'ingresso (D28).

**REQ-GATE-05.** Il campo di un socio assente non si libera da solo: la prenotazione occupa l'orario finché non è segnata «non presente».

**REQ-GATE-06.** Un «non presente» sbagliato lo annulla **solo l'admin**. La prenotazione torna una partita giocata, il prezzo resta dovuto con le regole di pagamento, la penalità del no-show viene tolta e il socio riceve un'email «Penalità annullata». Se il socio resta revocato, va riabilitato a mano.

**REQ-GATE-07.** Una prenotazione riservata all'ASD senza beneficiario compare nell'elenco senza nomi; segnarla «non presente» non dà penalità.

**REQ-GATE-08.** L'elenco è ordinato per ora e campo. Si consulta il giorno corrente e fino a 30 giorni prima. Anche l'admin vede questa pagina.

**REQ-GATE-09.** Segnare due volte «non presente» la stessa prenotazione non aggiunge né addebiti né penalità.

## Pagamenti, debiti e penalità

Si paga in contanti di persona e l'admin registra il pagamento. Un debito non pagato in tempo e la mancata presentazione danno una penalità; alla seconda il socio perde il diritto di prenotare.

Cosa succede a una prenotazione (da "confermata"):

- il socio cancella con 2 ore o più di anticipo → **cancellata**, nessun importo, rimborso se era pagata;
- il socio cancella più tardi → **cancellata**, prezzo dovuto, campo libero;
- l'admin cancella prima dell'inizio → **cancellata**, nessun importo, rimborso se era pagata, email al socio;
- il socio gioca → resta **confermata**: partita giocata, prezzo dovuto finché l'admin non la segna pagata;
- il socio non si presenta → **non presente**: prezzo dovuto e penalità.

### Pagamenti

**REQ-PAY-01.** Nessun pagamento online. Tutti i pagamenti sono in contanti.

**REQ-PAY-02.** Per ogni prenotazione il sistema registra se l'importo è **pagato** o **non pagato**.

**REQ-PAY-03.** Importo dovuto: il prezzo per una partita giocata; il prezzo per una cancellazione tardiva o un no-show; niente per una cancellazione gratuita, per una prenotazione dell'ASD senza beneficiario o per un debito condonato.

**REQ-PAY-04.** Ogni partita giocata risulta «non pagata» finché l'admin non la segna «pagata». Si può segnare «pagata» anche prima dell'inizio (pagamento anticipato). Una prenotazione confermata diventa debito aperto all'inizio della sessione (D11).

**REQ-PAY-05.** L'admin può riportare una prenotazione a «non pagata», salvo che la sua penalità sia già stata annullata o che sia già stato registrato un rimborso.

**REQ-PAY-06.** L'admin vede i debiti aperti di ogni socio, dal più vecchio, distinguendo partite, cancellazioni tardive e no-show.

**REQ-PAY-07.** In casi eccezionali l'admin può condonare un debito, con un motivo. Il condono impedisce una penalità futura ma non annulla quella già data.

### Rimborsi

**REQ-REF-01.** Se una prenotazione già pagata viene cancellata senza addebito (dal socio in tempo o dall'admin), risulta **«da rimborsare»**.

**REQ-REF-02.** L'admin vede i rimborsi da fare e registra il rimborso fatto (contanti, di persona). Il pagamento originale resta registrato.

### Penalità

**REQ-PEN-01.** Danno una penalità: la mancata presentazione (no-show), anche se la prenotazione era già pagata (D10), e un debito non pagato né condonato **24 ore dopo la fine** della sessione. Per una cancellazione tardiva vale la fine della sessione cancellata (D11).

**REQ-PEN-02.** Ogni evento dà al massimo una penalità: il debito non pagato di un no-show non aggiunge una seconda penalità.

**REQ-PEN-03.** **1ª penalità:** il socio riceve un avviso via email. L'avviso parte quando una nuova penalità lascia il socio con esattamente 1 penalità non annullata (D9).

**REQ-PEN-04.** **2ª penalità:** il socio perde il diritto di prenotare (revoca). Account, tessera e storico restano. Non ci sono eccezioni (nessun blocco solo al 3º caso). La revoca si accende quando una nuova penalità porta le penalità non annullate a 2 o più (D9).

**REQ-PEN-05.** Le penalità non scadono.

**REQ-PEN-06.** L'admin può riabilitare un socio revocato. La riabilitazione non azzera il conteggio: la penalità successiva lo revoca di nuovo.

**REQ-PEN-07.** Una penalità si annulla **solo se il socio paga**. Quella nata da un debito si annulla da sola quando l'admin segna il debito «pagato»; quella da no-show la annulla l'admin a mano, dopo il pagamento (subito, se la prenotazione era già pagata: D10).

**REQ-PEN-08.** Se dopo un annullamento il socio scende sotto 2 penalità non annullate, il diritto di prenotare torna da solo (D9).

**REQ-PEN-09.** Il no-show di un socio già revocato si registra comunque: si addebita, il conteggio sale, nessun nuovo avviso.

**REQ-PEN-10.** Le prenotazioni future di un socio revocato le cancella l'admin con un'unica azione: nessun addebito, motivo «socio revocato», email al socio. La riabilitazione non le ripristina.

**REQ-PEN-11.** Le penalità scadute (debiti oltre le 24 ore) si applicano prima di ogni prenotazione, quando si consultano i dati e periodicamente.

## Notifiche email

Le notifiche sono solo email: non ci sono avvisi dentro il sito.

**REQ-NOT-01.** Le email sono solo in italiano.

**REQ-NOT-02.** Email automatiche: link di primo accesso; avviso della 1ª penalità; cancellazione da parte dell'admin; penalità annullata dopo la correzione di un no-show.

**REQ-NOT-03.** Email su comando dell'admin: promemoria di scadenza della tessera; sollecito di pagamento con l'elenco dei debiti aperti.

**REQ-NOT-04.** L'esito di ogni email è conservato. L'admin vede le email inviate e quelle non consegnate e può rimandare quelle non consegnate.

**REQ-NOT-05.** Un problema del server di posta non fa fallire l'operazione che ha generato l'email: l'email resta in coda e parte più tardi.

**REQ-NOT-06.** Ogni email è consegnata almeno una volta: in casi rarissimi può arrivare un doppione, mai un'email persa.

**REQ-NOT-07.** Ogni email entra in coda insieme all'operazione che la genera: se l'operazione fallisce, nessuna email parte.

**REQ-NOT-08.** Dopo l'invio il codice monouso viene tolto dalla copia salvata dell'email.

**REQ-NOT-09.** Il link di primo accesso porta alla pagina di primo accesso con il codice già scritto. Il codice non viene mai mandato al server come parte dell'indirizzo.

**REQ-NOT-10.** Indirizzo del mittente e indirizzo del sito usato nei link sono configurabili.

**REQ-NOT-11.** Pagina «Email» dell'admin: elenco delle email con data, destinatario, oggetto, tipo, esito e numero di tentativi; filtro per esito; pulsante per rimandare le non consegnate.

## Cruscotto dell'admin

**REQ-DASH-01.** **Oggi:** prenotazioni, occupazione dei campi, presenti, non presenti.

**REQ-DASH-02.** **Soldi del mese:** incassato netto, da incassare e numero di soci con debiti, rimborsi da fare. L'incassato netto è pagamenti delle prenotazioni più quote della tessera, meno rimborsi (D23).

**REQ-DASH-03.** **Soci:** attivi, in scadenza nei 7 giorni, revocati, nuovi nel mese.

**REQ-DASH-04.** **Andamento:** grafico delle prenotazioni al giorno negli ultimi 30 giorni; grafico dell'occupazione per sport nel mese (08:00–23:00).

**REQ-DASH-05.** **Avvisi:** email non consegnate, percentuale di non presenti nel mese.

**REQ-DASH-06.** Dagli indicatori si arriva direttamente all'elenco filtrato dei soci (con debiti, in scadenza) e a quello delle email non consegnate.

**REQ-DASH-07.** Il cruscotto lo vede solo l'admin e si può aggiornare. Contano le prenotazioni confermate o non presenti; l'occupazione conta l'unione degli intervalli prenotati di ogni campo.

**REQ-DASH-08.** I grafici non usano librerie esterne, mostrano il valore al passaggio del puntatore o al tocco e hanno una descrizione testuale per l'accessibilità.

## Privacy dei soci

**REQ-PRIV-01.** Il sito pubblica un'informativa privacy in tutte le lingue dell'interfaccia, raggiungibile da ogni pagina. Contiene: titolare (nome, indirizzo ed email dell'ASD), dati trattati, finalità, base giuridica, chi vede i dati, tempi di conservazione, diritti dell'interessato, uso della memoria del browser (nessun cookie di profilazione), data della versione.

**REQ-PRIV-02.** Il socio conferma di aver letto l'informativa al primo accesso e a ogni nuova versione. Senza conferma non può fare nuove prenotazioni.

**REQ-PRIV-03.** Dopo **24 mesi** dall'ultima attività il socio è archiviato: si cancellano email, telefono, accesso ed email salvate; nome, cognome e tessera restano sulle scritture contabili. Non si archivia chi ha debiti, rimborsi da fare o prenotazioni future. L'ultima attività è la data più recente tra: ultimo accesso, fine dell'ultima prenotazione (anche come beneficiario), ultimo rinnovo della tessera, ultimo pagamento, rimborso o condono (D19).

**REQ-PRIV-04.** Dopo **10 anni** dall'ultima attività i dati del socio sono resi anonimi.

**REQ-PRIV-05.** Il socio può scaricare i propri dati in un file JSON; lo può fare anche l'admin per conto del socio. Il file contiene dati del socio, quote della tessera, prenotazioni con importi, pagamenti, condoni, penalità, presenze, cancellazioni ed elenco delle email inviate (senza il testo).

**REQ-PRIV-06.** Su richiesta del socio l'admin cancella i suoi dati personali, con conferma. Valgono le stesse condizioni dell'archiviazione: prima vanno chiusi debiti, rimborsi e prenotazioni future, e il messaggio dice cosa fare.

**REQ-PRIV-07.** Su un socio archiviato o anonimo non sono più possibili azioni (rinnovo, prenotazione, email, riabilitazione, nuovo codice di accesso), tranne l'esportazione dei dati e le operazioni contabili sulle prenotazioni passate.

**REQ-PRIV-08.** La conservazione si applica periodicamente con un comando, senza intervento manuale.

## Interfaccia

**REQ-UI-09.** Sito web responsive, usabile dal browser dello smartphone (Android e iOS).

**REQ-UI-10.** Le pagine dell'admin sono pensate per lo schermo grande presso l'impianto (almeno 1280 px di larghezza) e restano usabili su schermi più piccoli.

**REQ-UI-11.** Lingue: **italiano, inglese, francese e tedesco**, con cambio di lingua immediato e scelta ricordata dal browser. Tutti i testi sono tradotti.

**REQ-UI-12.** Le date mostrano sempre giorno, ora e minuti, nel fuso di Roma, qualunque sia il fuso del dispositivo.

**REQ-UI-13.** Gli errori sono frasi chiare, comprensibili anche da chi è poco esperto.

**REQ-UI-14.** Pagine dell'admin: Cruscotto, Giornata (griglia dei campi con pannello laterale, anche per i 30 giorni passati), Soci (ricerca e filtri «con debiti» e «in scadenza»), Email.

**REQ-UI-15.** Pagine del socio: bacheca, accesso, primo accesso, conferma della prenotazione, «Le mie prenotazioni» (prenotazioni, tessera, penalità, debiti, esportazione dei dati), privacy.

**REQ-UI-16.** Grafica: tema chiaro, verde come colore principale, giallo per il giorno scelto e per gli elementi evidenziati, grigio per gli orari non disponibili; schede con angoli arrotondati; foto dei campi; carattere di sistema, nessun carattere scaricato. Nel piè di pagina, sempre in fondo alla pagina: link alla privacy e «© anno ASD Palle Girate», con l'anno corrente (in `ASD-Richieste.md` qui è scritto «Pallegirate»: si usa la forma del titolo, D7).

**REQ-UI-17.** Intestazione con il logo dell'ASD, il menu e la scelta della lingua. La voce «Bacheca» è la prima per tutti; le altre dipendono dal ruolo. La pagina corrente è evidenziata.

**REQ-UI-18.** La bacheca ha una barra dei giorni con frecce; il giorno scelto è evidenziato in giallo. Gli orari liberi hanno il pulsante «Prenota»; chi non ha fatto l'accesso viene portato alla pagina di accesso.

**REQ-UI-19.** Prima di ogni azione irreversibile (cancellazione, non presente, cancellazione dei dati, rinnovo con quota) il sito chiede conferma.

## Requisiti non funzionali

**REQ-NFR-01. Coerenza dei dati.** Nessuna doppia assegnazione di un campo, nessun superamento dei limiti e nessuna doppia penalità, anche con richieste simultanee.

**REQ-NFR-02. Carico.** Il sistema regge l'uso estivo, con circa 20 persone attive insieme. Obiettivo: nessun errore del server e 95% delle risposte sotto 1 secondo.

**REQ-NFR-03. Sicurezza.** Accesso al sito in HTTPS; password salvate solo in forma cifrata (hash); token salvati solo come impronta; nessun segreto nel codice; limite ai tentativi di accesso; input non validi rifiutati senza errori del server; un'operazione fallita non lascia modifiche a metà e non viene mai segnalata come riuscita; documentazione tecnica dell'API non esposta; servizi interni non raggiungibili dall'esterno.

**REQ-NFR-04. Funzionamento locale.** In questa fase il sistema funziona su un solo computer, senza hosting e senza servizi esterni a pagamento. Tutti i servizi ascoltano solo sull'indirizzo locale (`127.0.0.1`); l'HTTPS usa un certificato locale. Le email vanno a un server di posta locale e non arrivano ai destinatari veri (D20).

**REQ-NFR-05. Copie di sicurezza.** Una copia giornaliera del database, con una procedura di ripristino.

**REQ-NFR-06. Operazioni periodiche.** Penalità scadute, invio delle email in coda, pulizia di sessioni e codici scaduti e conservazione dei dati si eseguono da sole a intervalli regolari. Se un'esecuzione salta, viene recuperata al riavvio.

**REQ-NFR-07. Dati di prova.** Un comando crea dati di prova per le dimostrazioni (soci in vari stati, admin, controllo ingresso, prenotazioni, debiti, rimborsi) in un database separato da quello dei dati veri: è un secondo database nello stesso PostgreSQL, scelto dalla configurazione; il comando non parte sul database dei dati veri (D24).

**REQ-NFR-08. Configurazione.** Parametri e credenziali in un file di configurazione locale, fuori dal codice; un esempio senza segreti accompagna il codice.

**REQ-NFR-09. Documentazione.** Istruzioni per installare e avviare il sistema su un computer nuovo, per fermarlo, per fare e ripristinare le copie e per eseguire i test.

## Regole di business in breve

1. La tessera è obbligatoria per prenotare; scaduta o non ancora iniziata permette solo di consultare.
2. La tessera dura un anno dal giorno di emissione o di rinnovo e costa 5 €, in contanti.
3. Si prenota al massimo 14 giorni prima, con al massimo 3 prenotazioni attive per socio.
4. Durate: calcio 90 minuti; tennis, pallacanestro e bocce 60 minuti. Inizi ogni 15 minuti, fine entro le 23:00.
5. La tariffa vale per prenotazione: calcio 60 €, tennis 18 €, pallacanestro 25 €, bocce 10 €.
6. La cancellazione è gratuita fino a 2 ore prima; dopo, il prezzo resta dovuto ma il campo si libera.
7. Una prenotazione iniziata non si cancella più.
8. L'admin prenota per i soci con le loro stesse regole e cancella senza addebito, avvisando il socio.
9. Il no-show si segna dall'ora di inizio; il prezzo resta dovuto e il campo non si libera da solo.
10. Un debito non pagato 24 ore dopo la fine della sessione dà una penalità; ogni evento dà al massimo una penalità.
11. Alla 1ª penalità il socio è avvisato; alla 2ª perde il diritto di prenotare.
12. Una penalità si annulla solo se il socio paga.
13. I pagamenti sono in contanti; lo stato pagato / non pagato lo registra l'admin.
14. Le notifiche sui pagamenti e sulle scadenze partono solo su comando dell'admin.

## Criteri minimi di verifica

- Un visitatore vede la bacheca senza nomi ma non può prenotare.
- Un socio con la tessera scaduta riceve il messaggio «Tessera scaduta»; con la tessera non ancora iniziata non può prenotare.
- Un socio non prenota oltre i 14 giorni, oltre la scadenza della tessera né oltre 3 prenotazioni attive.
- Due richieste simultanee sullo stesso orario e campo: ne riesce una sola.
- Durate, inizi ogni 15 minuti e fine entro le 23:00 sono rispettati.
- Una cancellazione 2 ore prima è gratuita; una più tardiva libera il campo ma lascia il prezzo dovuto.
- Una prenotazione iniziata non si cancella.
- L'admin prenota per un socio con le sue regole, riserva un campo per l'ASD e lo assegna a un beneficiario.
- Il controllo ingresso segna presente e non presente; l'admin annulla un non presente sbagliato.
- Un debito non pagato dopo 24 ore dà una penalità; alla seconda penalità il socio non prenota più; pagando, la penalità si annulla e il diritto torna.
- L'admin registra pagamenti, condoni e rimborsi e manda promemoria e solleciti; le email non consegnate si possono rimandare.
- Il socio conferma l'informativa privacy, scarica i propri dati e può chiederne la cancellazione.
- Il sito funziona da smartphone e sullo schermo grande, in italiano, inglese, francese e tedesco.

## Modello dati concettuale

Bastano 10 entità. La prenotazione è il centro: lega campo, intestatario ed eventuale beneficiario e porta con sé prezzo, stato, pagamento e presenza.

| Entità | Dati principali | Note |
| --- | --- | --- |
| Account | email, impronta della password, ruolo, socio (solo per il ruolo socio), ultimo accesso | Ruolo: socio, admin o controllo ingresso. Admin e controllo ingresso nascono da un comando (REQ-ACC-07) |
| Socio | nome, cognome, email, numero di tessera, telefono (facoltativo), revocato (sì/no), riabilitato il, versione dell'informativa confermata e quando, archiviato il, anonimo dal | Email e numero di tessera unici (REQ-MEM-04) |
| Quota della tessera | socio, inizio della validità, fine della validità, importo (5 €), registrata il | La tessera valida è quella della quota più recente; un rinnovo al giorno (REQ-MEM-09) |
| Codice di primo accesso | account, impronta del codice, scade il (72 ore), usato il | Un codice nuovo rende non validi i precedenti (REQ-ACC-03) |
| Tipo di campo | nome, durata, tariffa | 4 righe: calcio, tennis, pallacanestro, bocce |
| Campo | nome, tipo, foto | 5 righe: calcio, tennis 1, tennis 2, pallacanestro, bocce |
| Prenotazione | campo, inizio, fine, intestatario (socio o ASD), beneficiario (solo riserve dell'ASD), prezzo applicato, stato, cancellata da e quando, motivo, prezzo dovuto (sì/no), pagata il, presente (sì/no), condono (motivo e data), rimborsata il | Stati in REQ-BOOK-15. Nessuna sovrapposizione sullo stesso campo, garantita nel database (REQ-TIME-05) |
| Penalità | socio, prenotazione, causa (no-show o debito non pagato), data, annullata il, causa dell'annullamento (pagamento, correzione del no-show) | Al massimo una per prenotazione (REQ-PEN-02); non si cancella, si segna come annullata |
| Email | destinatario, oggetto, tipo, testo (senza il codice dopo l'invio), stato (in coda, inviata, non consegnata), tentativi, data | Coda delle email (REQ-NOT-04…07) |
| Versione dell'informativa | numero, data | La conferma del socio è salvata sul socio (REQ-PRIV-02) |

Tentativi di accesso e sessioni di accesso sono dati tecnici: servono a REQ-ACC-05, 06 e 09 e si cancellano periodicamente.

## Stack e prossimi passi

Vincoli tecnici di `ASD-Richieste.md`:

- Backend in Python con FastAPI.
- Database PostgreSQL 18 con migrazioni Alembic.
- Frontend Angular.
- Tutto il sistema in container Docker, avviabile con un solo comando.
- Sviluppo guidato dai test; i test girano su PostgreSQL vero.
- Nessuna CI/CD remota.
- Codice in inglese, documentazione in italiano.

**Scostamento deciso (D1, `decisioni.md`).** Il progetto resta in **Django** con PostgreSQL 18, template lato server, HTMX solo dove serve un aggiornamento parziale della pagina, migrazioni di Django e Docker. Non si usano FastAPI, Angular e Alembic: il codice già scritto (9 pezzi, più di 400 test) si adatta ai requisiti di questo documento un pezzo alla volta, invece di riscriverlo. Gli altri vincoli valgono: tutto in container Docker, test su PostgreSQL vero, nessuna CI/CD remota, codice in inglese e documentazione in italiano. Lo scostamento va segnalato a chi ha scritto `ASD-Richieste.md`.

`specifiche-tecniche.md` descrive il codice Django com'era prima di questi requisiti: si aggiorna pezzo per pezzo, insieme al codice.

**Prossimi passi**

1. Piano dell'adattamento del codice Django ai requisiti REQ, diviso in pezzi, con un piano per ogni pezzo e i test che citano gli ID REQ.
2. Prima di aprire il sito ai soci: titolare, indirizzo ed email dell'ASD per l'informativa (REQ-PRIV-01), foto dei campi e logo veri (REQ-UI-07, D6).

## Corrispondenza con gli ID ritirati

Gli ID RF e RNF della versione del 20/10/2026 non si usano più e non vengono riassegnati. RF-13, RF-37 e RNF-08 erano già stati tolti prima.

| ID ritirato | Argomento | Dove è finito |
| --- | --- | --- |
| RF-01 | Due soli ruoli, un unico admin | Cambiato: REQ-ROLE-01, REQ-ROLE-02 |
| RF-02 | Il tesserato non vede chi ha prenotato | REQ-ROLE-05, REQ-UI-02 |
| RF-03 | Durata fissa, una prenotazione per slot | Tabella dei campi, REQ-TIME-04 |
| RF-04 | Passi di 15 minuti, fine entro le 23:00 | REQ-TIME-02, REQ-TIME-03, REQ-TIME-04 |
| RF-05 | Prezzi modificati dall'admin, copiati sulla prenotazione | REQ-BOOK-14; pagina dei prezzi tolta (D16) |
| RF-06 | Due campi da tennis distinti | Tabella dei campi, REQ-BOOK-06 |
| RF-07 | Nessuna sovrapposizione | REQ-TIME-05 |
| RF-08 | Finestra di 14 giorni | REQ-BOOK-04 |
| RF-09 | Massimo 3 prenotazioni attive | Cambiato: REQ-BOOK-05, REQ-BOOK-07 |
| RF-10 | Condizioni per prenotare | REQ-BOOK-03, REQ-MEM-05, REQ-MEM-10, REQ-MEM-11, REQ-MEM-12 |
| RF-11 | Calendario | Cambiato: REQ-UI-01…05 |
| RF-12 | Le mie prenotazioni | REQ-BOOK-13 |
| RF-14 | Blocco del campo | **Tolto** (D17): al suo posto la riserva dell'ASD, REQ-BOOK-09 |
| RF-15 | Cancellazione gratuita | REQ-CAN-02 |
| RF-16 | Ultime 2 ore: il tesserato non cancella | Cambiato: REQ-CAN-03, REQ-CAN-04 |
| RF-17 | Admin nelle ultime 2 ore: addebito e strike a scelta | **Tolto**: REQ-ADM-01 (mai addebito) |
| RF-18 | Motivo della cancellazione | Cambiato: REQ-CAN-05, REQ-ADM-02 |
| RF-19 | Cancellazione dell'admin | Cambiato: REQ-ADM-01, REQ-BOOK-12 |
| RF-20 | Storico delle cancellazioni | REQ-BOOK-13 |
| RF-21 | Stati della prenotazione | Cambiato: REQ-BOOK-15, REQ-PAY-02 |
| RF-22 | Pagamento | REQ-PAY-04 |
| RF-23 | Prenotazione offerta | **Tolto**: riserva dell'ASD (REQ-BOOK-09) e condono (REQ-PAY-07) |
| RF-24 | No-show | Cambiato: REQ-GATE-03, REQ-PEN-01 |
| RF-25 | Mancato pagamento segnato dall'admin | Cambiato: REQ-PAY-03, REQ-PEN-01 (automatico) |
| RF-26 | Debito | REQ-PAY-06; "un debito non impedisce di prenotare" non è più un requisito a parte: i debiti non sono tra le verifiche di REQ-BOOK-03 (D18) |
| RF-27 | Primo strike | Cambiato: REQ-PEN-03 |
| RF-28 | Secondo strike | Cambiato: REQ-PEN-04, REQ-PEN-09, REQ-PEN-10 |
| RF-29 | Sblocco | Cambiato: REQ-PEN-05, REQ-PEN-06, REQ-PEN-08 |
| RF-30 | Creazione account | Cambiato: REQ-MEM-01…04, REQ-ACC-01 |
| RF-31 | Login con codice tessera | Cambiato: REQ-ACC-04 (email) |
| RF-32 | Password temporanea | Cambiato: REQ-ACC-02, REQ-ACC-03 |
| RF-33 | Password dimenticata | Cambiato: REQ-ACC-03, REQ-MEM-16 |
| RF-34 | Scadenza tessera | REQ-MEM-11, REQ-MEM-12 |
| RF-35 | Rinnovo | Cambiato: REQ-MEM-06…09 |
| RF-36 | Avviso automatico di scadenza | Cambiato: REQ-MEM-13 (solo a mano) |
| RF-38 | Notifiche interne | **Tolto**: notifiche solo via email |
| RF-39 | Il saldo rimuove lo strike | Cambiato: REQ-PEN-07 |
| RF-40 | Disattivazione dell'account | **Tolto** (D17): revoca (REQ-PEN-04) e cancellazione dei dati (REQ-PRIV-06) |
| RF-41 | Prenotazione intestata | Cambiato: REQ-BOOK-08, REQ-BOOK-09 |
| RF-42 | Riepilogo prima della conferma | REQ-BOOK-02 |
| RF-43 | Messaggi di errore | REQ-UI-13 |
| RF-44 | Una persona, un campo alla volta | **Tolto**: REQ-BOOK-06 lo smentisce |
| RF-45 | Nessuna modifica | Non più un requisito a parte (D18): non esiste una funzione di modifica |
| RF-46 | Area personale | REQ-UI-15, REQ-BOOK-13 |
| RF-47 | Orari anche per l'admin | REQ-BOOK-08, REQ-BOOK-09 |
| RF-48 | Rimborso | REQ-REF-01, REQ-REF-02 |
| RF-49 | Quando si imposta l'esito | REQ-PAY-04, REQ-GATE-03 |
| RF-50 | Correzione dell'esito | Cambiato: REQ-PAY-05, REQ-GATE-06 |
| RF-51 | Pagata non usata: niente strike | **Tolto** (D10): REQ-PEN-01 |
| RF-52 | Rimozione manuale dello strike | Cambiato: REQ-PEN-07 |
| RF-53 | Debito in evidenza all'admin | REQ-DAY-02 |
| RF-54 | Saldo per prenotazione | REQ-PAY-02 |
| RF-55 | Il tesserato cambia password e lingua | **Tolto** (D13): REQ-ACC-03, REQ-UI-11 |
| RF-56 | Riepilogo incassi del giorno | Cambiato: REQ-DASH-02 |
| RNF-01 | Solo desktop | Cambiato: REQ-UI-09, REQ-UI-10 |
| RNF-02 | Italiano e inglese | Cambiato: REQ-UI-11, REQ-NOT-01 |
| RNF-03 | Fuso orario | REQ-TIME-07, REQ-UI-12 |
| RNF-04 | Concorrenza | REQ-TIME-05, REQ-BOOK-07, REQ-NFR-01 |
| RNF-05 | Sicurezza | Cambiato: REQ-ACC-05, REQ-ACC-06, REQ-NFR-03 |
| RNF-06 | Privacy | Cambiato: REQ-PRIV-01…08 |
| RNF-07 | Registro delle azioni dell'admin | **Tolto** (D8): escluso da `ASD-Richieste.md` |
| RNF-09 | Carico | Cambiato: REQ-NFR-02 |
| RNF-10 | Formati | REQ-UI-12 |
