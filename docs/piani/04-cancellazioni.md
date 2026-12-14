# Piano 4 – Cancellazioni

09/12/2026 · realizzato · scelte della sezione 3 prese da Claude con la proposta consigliata, su delega dell'utente ("prendi tu la proposta consigliata")

Quarto dei 7 pezzi di `specifiche-tecniche.md` (sezione 7). Alla fine di questo pezzo il tesserato cancella le proprie prenotazioni fino a 2 ore prima dell'inizio, l'admin cancella qualsiasi prenotazione Prenotata, Pagata o Offerta prima della fine dello slot, con un motivo facoltativo, e lo storico mostra chi ha cancellato, quando e perché.

Non ci sono ancora addebito e strike alla cancellazione dell'admin nelle ultime 2 ore, rimborsi (pezzo 5) e notifiche (pezzo 6).

## 1. Prerequisiti

- Branch `feature/cancellazioni`, creato da `develop` dopo il merge della PR #9.
- Database di sviluppo avviato (`docker compose up -d db`).
- Nessuna nuova dipendenza.

## 2. Requisiti coperti

| Requisito | Cosa si realizza qui | Cosa resta ai pezzi successivi |
| --- | --- | --- |
| RF-15 | Il tesserato cancella gratis se mancano 2 ore o più; stato `cancelled` | Rimborso di una prenotazione pagata: pezzo 5 (si ricava dai movimenti) |
| RF-16 | Nelle ultime 2 ore il pulsante è disattivato, con il motivo e l'invito a contattare l'admin; il servizio rifiuta con `too_late_to_cancel` | – |
| RF-17 | Dalle ultime 2 ore alla fine dello slot l'admin cancella con stato `admin_cancelled` | Scelte di addebito e strike: pezzo 5 (decisione del 2026-12-09) |
| RF-18 | Motivo dell'admin a testo libero, facoltativo, non tradotto; il tesserato cancella senza motivo | – |
| RF-19 | L'admin cancella Prenotata, Pagata e Offerta prima della fine dello slot; gli altri stati sono rifiutati; lo slot torna subito prenotabile | – |
| RF-20 | Storico con data, autore (tesserato, admin o sistema) e motivo, per il tesserato e per l'admin | – |
| RF-09 | Una prenotazione cancellata non conta più tra le attive | – |
| RNF-03 | Limite delle 2 ore calcolato con orari con fuso, anche nei giorni del cambio dell'ora | – |
| RNF-04 | Due cancellazioni simultanee della stessa prenotazione: ne passa una sola | – |
| RNF-07 | Ogni cancellazione dell'admin va nel registro azioni | – |

## 3. Scelte prese

Già decise dall'utente (2026-12-09): l'offerta cancellata nelle ultime 2 ore non ha addebito; addebito e strike alla cancellazione dell'admin passano al pezzo 5.

Le altre scelte sono state prese da Claude con la proposta consigliata, su delega dell'utente, e sono registrate in `decisioni.md`. Si possono rivedere prima del merge.

1. **Un solo servizio.** `cancel_booking(actor, booking, reason="")` in `bookings/services/cancellation.py`, come dicono le specifiche: il ruolo di `actor` decide le regole. Il tesserato può cancellare solo le proprie prenotazioni e senza motivo; altrimenti "accesso negato" (`PermissionDenied`), come per la prenotazione (non sono errori che l'utente può fare dalle pagine).
2. **Confine delle 2 ore.** "Mancano 2 ore o più" (RF-15): con inizio alle 18:00 il tesserato cancella fino alle 16:00 comprese; dalle 16:00 e un secondo in poi no. Per l'admin lo stesso confine separa `cancelled` (prima) da `admin_cancelled` (dopo). "Fino alla fine dello slot" (RF-17): alla fine esatta lo slot è finito e non si cancella più (fine esclusa, come per i vincoli).
3. **Errori.** Due nuovi codici, già previsti dalle specifiche:
   - `too_late_to_cancel`: "Mancano meno di 2 ore all'inizio: non puoi più cancellare dal sito. Contatta l'admin." Vale anche per una prenotazione già iniziata o finita.
   - `invalid_transition`: "Questa operazione non è possibile nello stato attuale della prenotazione." Per una prenotazione già cancellata, annullata, no-show o non pagata, e per l'admin dopo la fine dello slot. Il pezzo 5 lo riusa per gli esiti.
4. **Motivo dell'admin.** Nuovo campo `Booking.admin_reason`, testo di al massimo 200 caratteri, facoltativo, salvato così com'è e mai tradotto. Vale sia per `cancelled` sia per `admin_cancelled`. **Regola aggiunta:** il limite di 200 caratteri.
5. **Conferma del tesserato.** "Cancella" apre una pagina di conferma con campo, data, orario, prezzo e il pulsante "Conferma cancellazione", come il riepilogo della prenotazione: la cancellazione non si annulla (RF-45). Niente finestre di conferma del browser.
6. **Pagina di dettaglio per l'admin.** Nuova pagina `/staff/bookings/<id>/` con tesserato (link alla sua pagina), campo, data, orario, prezzo, stato, chi l'ha creata e quando, e i dati della cancellazione se c'è. Se la prenotazione si può cancellare, mostra il modulo con il motivo e una nota che dice quale stato avrà (Cancellata o Cancellata dall'admin). Il pezzo 5 vi aggiunge esiti, addebito, strike e debito in evidenza (RF-53). Nel calendario dell'admin il nome sulla prenotazione diventa un link a questa pagina. Dopo la cancellazione si torna alla stessa pagina, che mostra la prenotazione cancellata.
7. **Storico dell'admin.** Le prenotazioni cancellate non occupano più il calendario, quindi l'admin non le ritroverebbe. Proposta: nella pagina di ogni tesserato (`Utenti` → nome) un elenco delle sue prenotazioni, future e passate, con stato e link al dettaglio.
8. **Storico del tesserato.** In "Le mie prenotazioni" ogni prenotazione cancellata o annullata dice quando e da chi: "da te", "dall'admin" o "dal sistema", con il motivo dell'admin (non tradotto) o quello del sistema (tradotto). Il motivo dell'admin lo vede anche il tesserato: RF-18 dice che non si traduce, quindi è pensato per essere letto da lui.
9. **Registro azioni.** Ogni cancellazione dell'admin scrive una riga `booking_cancelled` con i valori prima e dopo (stato, data di cancellazione, motivo). La cancellazione del tesserato non va nel registro: RNF-07 riguarda solo l'admin. La fotografia della prenotazione scritta nel registro (`booking_snapshot`) userà sempre l'ora italiana: una prenotazione riletta dal database ha gli orari in UTC, e senza questa correzione la nuova riga ripeterebbe l'osservazione 1 del pezzo 3. La stessa modifica corregge anche quell'osservazione.
10. **Coerenza nel database.** Due vincoli nuovi su `Booking`, perché lo storico non possa restare a metà (RF-20):
    - la data di cancellazione c'è se e solo se lo stato è Cancellata, Cancellata dall'admin o Annullata dal sistema;
    - il motivo di sistema c'è se e solo se lo stato è Annullata dal sistema.
    Le prenotazioni già nel database di sviluppo li rispettano. L'aiuto dei test `insert_booking` riempie da solo questi campi quando si inserisce una prenotazione cancellata.
11. **Blocchi delle righe.** Utente → prenotazione, come nelle specifiche. Non serve bloccare il campo: cancellare libera lo slot e non può creare sovrapposizioni.
12. **Notifiche.** Nessuna in questo pezzo (come nel pezzo 3): il pezzo 6 aggiunge in `cancel_booking` la notifica al tesserato quando cancella l'admin.

## 4. Modello dati

`bookings.Booking`, una migrazione:

| Modifica | Note |
| --- | --- |
| `admin_reason` | `CharField(max_length=200, blank=True)` (scelta 4) |
| Vincolo `booking_cancelled_at_matches_status` | `cancelled_at` presente ⇔ stato di cancellazione (scelta 10) |
| Vincolo `booking_system_reason_matches_status` | `system_reason` non vuoto ⇔ `system_cancelled` (scelta 10) |

Gli stati di cancellazione finiscono in una costante `CANCELLED_STATUSES`, accanto a quelle che già esistono.

## 5. Servizi e pagine

### Servizio

`cancel_booking(actor, booking, reason="")`, in una transazione:

1. Se `actor` è un tesserato: la prenotazione deve essere sua e `reason` vuoto, altrimenti `PermissionDenied`.
2. Blocca la riga del tesserato intestatario, poi quella della prenotazione (scelta 11), e rilegge lo stato.
3. Stato diverso da Prenotata, Pagata, Offerta → `invalid_transition`.
4. Tesserato: se mancano meno di 2 ore all'inizio → `too_late_to_cancel`; altrimenti `cancelled`.
5. Admin: slot finito → `invalid_transition`; mancano 2 ore o più → `cancelled`; altrimenti `admin_cancelled`. Salva il motivo e scrive `booking_cancelled` nel registro.
6. In ogni caso `cancelled_by` = chi agisce, `cancelled_at` = `now()`.

Funzioni di supporto, usate anche dalle pagine per mostrare o disattivare i pulsanti: `member_can_cancel(booking)` (stato attivo e 2 ore o più prima) e `admin_can_cancel(booking)` (stato attivo e slot non finito).

### Pagine

| Indirizzo | Chi | Contenuto |
| --- | --- | --- |
| `/bookings/` | tesserato | In più: colonna con "Cancella" (link alla conferma) o pulsante disattivato con la spiegazione delle 2 ore (RF-16); per le cancellate, data, autore e motivo (scelta 8) |
| `/bookings/<id>/cancel/` | tesserato | Conferma della cancellazione (scelta 5); solo per le proprie prenotazioni (altrimenti 404) |
| `/staff/bookings/<id>/` | admin | Dettaglio e cancellazione con motivo (scelta 6) |
| `/staff/users/<id>/` | admin | In più: elenco delle prenotazioni del tesserato (scelta 7) |
| `/calendar/` | admin | Il nome sulla prenotazione è un link al dettaglio |

## 6. Passi e comandi (PowerShell)

**Passo 1 – Modello.** Prima i test dei vincoli, visti fallire; poi campo, vincoli, migrazione, aiuto dei test.
```powershell
.\.venv\Scripts\python.exe manage.py makemigrations bookings
.\.venv\Scripts\python.exe manage.py test bookings --noinput
```

**Passo 2 – Servizio.** Prima i test delle regole, del cambio dell'ora e del registro; poi `cancel_booking` e i nuovi codici d'errore.

**Passo 3 – Concorrenza.** Test con due cancellazioni simultanee della stessa prenotazione; controprova togliendo per un momento il blocco della riga.

**Passo 4 – Pagine.** Prima i test delle pagine, poi view, template e link.

**Passo 5 – Traduzioni.** `makemessages`, traduzione a mano (riscrivendo le voci "fuzzy"), `compilemessages`.

**Passo 6 – Verifiche.** Test, `check`, `makemigrations --check --dry-run`, `migrate` sul database di sviluppo, prova nel browser con Claude in Chrome:
- il tesserato cancella una prenotazione lontana e la vede in "Passate"/"Prossime" come Cancellata "da te";
- una prenotazione a meno di 2 ore ha il pulsante disattivato con la spiegazione;
- l'admin apre una prenotazione dal calendario, la cancella con un motivo, e lo slot torna prenotabile;
- l'admin cancella una prenotazione che inizia entro 2 ore: stato Cancellata dall'admin;
- il tesserato vede autore e motivo dell'admin; l'admin vede lo storico nella pagina del tesserato; il registro azioni ha le righe.

**Passo 7 – Documenti.** `decisioni.md`, specifiche (tabella "Errori" e `Booking`), `CLAUDE.md`, `handoff.md`, questo piano (note ed esiti).

## 7. Test da scrivere prima del codice

| File | Test | Cosa verifica |
| --- | --- | --- |
| `bookings/tests/test_constraints.py` | `test_rf20_cancelled_status_requires_cancelled_at_in_db` | Stato cancellato senza data rifiutato; data con stato attivo rifiutata |
| | `test_rf18_system_reason_only_for_system_cancelled_in_db` | Motivo di sistema senza stato giusto, e viceversa, rifiutati |
| `bookings/tests/test_cancellation.py` | `test_rf15_member_cancels_two_hours_before` | Esattamente 2 ore prima: `cancelled`, autore e data salvati |
| | `test_rf15_member_cancels_paid_and_offered` | Anche Pagata e Offerta, 2 ore o più prima |
| | `test_rf16_member_refused_in_last_two_hours` | Un secondo dopo il confine, durante e dopo lo slot: `too_late_to_cancel` |
| | `test_rf15_member_cannot_cancel_others_or_with_reason` | `PermissionDenied` |
| | `test_rf19_cancelled_states_cannot_be_cancelled` | Cancellata, annullata, no-show, non pagata: `invalid_transition` (tesserato e admin) |
| | `test_rf19_admin_cancels_before_last_two_hours` | `cancelled`, con motivo |
| | `test_rf17_admin_cancels_in_last_two_hours_and_during_slot` | `admin_cancelled`, anche a slot iniziato |
| | `test_rf17_offered_in_last_two_hours_no_charge` | Offerta: `admin_cancelled`, nessun altro effetto (decisione del 2026-12-09) |
| | `test_rf19_admin_refused_after_slot_end` | Alla fine esatta: `invalid_transition` |
| | `test_rf18_admin_reason_optional_and_stored_as_is` | Motivo vuoto o con testo; nessun motivo di sistema |
| | `test_rf19_slot_bookable_again_after_cancellation` | Un altro tesserato prenota lo stesso slot |
| | `test_rf09_cancelled_booking_frees_active_count` | Con 3 attive, dopo una cancellazione se ne prenota un'altra |
| | `test_rnf07_admin_cancellation_logged` | Riga `booking_cancelled` con prima/dopo e ore italiane; nessuna riga per il tesserato |
| `bookings/tests/test_dst.py` | `test_rnf03_two_hour_limit_on_dst_change_days` | Slot delle 8:00 nell'ultima domenica di marzo e di ottobre: alle 6:00 si cancella, alle 6:01 no |
| `bookings/tests/test_concurrency.py` | `test_rnf04_two_cancellations_together_one_wins` | Tesserato e admin cancellano insieme: una sola riesce, l'altra `invalid_transition` |
| `bookings/tests/test_pages.py` | `test_rf15_member_cancels_from_my_bookings` | Link "Cancella", pagina di conferma, cancellazione, messaggio |
| | `test_rf16_cancel_button_disabled_with_explanation` | Pulsante disattivato e spiegazione, in italiano e inglese |
| | `test_rf15_member_cannot_open_others_cancel_page` | 404 per la prenotazione di un altro |
| | `test_rf20_member_history_shows_author_and_reason` | "da te", "dall'admin" con motivo, "dal sistema" con motivo tradotto |
| | `test_rf19_admin_cancels_from_detail_page` | Dettaglio, cancellazione con motivo, stato mostrato |
| | `test_rf19_detail_page_without_form_when_not_cancellable` | Nessun modulo per stati finali o slot finito |
| | `test_rf01_member_gets_403_on_booking_detail` | Accesso negato al dettaglio dell'admin |
| | `test_rf02_admin_calendar_links_to_detail` | Il nome nel calendario porta al dettaglio |
| `accounts/tests/test_admin_users.py` | `test_rf20_user_page_lists_member_bookings` | Elenco con le cancellate e link al dettaglio |

## 8. Verifiche da eseguire davvero

| Verifica | Comando | Risultato atteso |
| --- | --- | --- |
| Test rossi prima del codice | `manage.py test --noinput` (a ogni passo) | Falliscono i test nuovi, per i motivi attesi |
| Controprova di concorrenza | Test di concorrenza senza il blocco della riga | Il test fallisce almeno qualche volta |
| Test verdi | `manage.py test --noinput` | Tutti superati, con il numero dei test |
| Configurazione | `manage.py check` | "System check identified no issues" |
| Migrazioni | `makemigrations --check --dry-run` | "No changes detected" |
| Migrazioni sul database di sviluppo | `manage.py migrate` | Migrazione applicata senza errori dei vincoli |
| Traduzioni | `compilemessages` | Nessun errore; nessuna voce vuota o "fuzzy" |
| Prova nel browser | Passo 6 | Annotata come eseguita, con l'esito |
| CI | Esito sulla PR | Verde |

## 9. Fuori da questo pezzo

- Addebito e strike alla cancellazione dell'admin nelle ultime 2 ore, rimborsi (RF-17, RF-48): pezzo 5.
- Notifica al tesserato della cancellazione dell'admin: pezzo 6.
- Le osservazioni 2 e 3 della prova nel browser del pezzo 3 (piano 3, sezione 12). La 1 si risolve con la scelta 9.

## 10. Commit proposti

1. `docs(piani): aggiunge il piano delle cancellazioni`
2. `feat(prenotazioni): aggiunge motivo dell'admin e vincoli dello storico`
3. `feat(prenotazioni): aggiunge la cancellazione del tesserato e dell'admin`
4. `test(prenotazioni): aggiunge la prova di cancellazioni simultanee`
5. `feat(prenotazioni): aggiunge le pagine di cancellazione e lo storico`
6. `docs: aggiorna decisioni, specifiche e passaggio di consegne del pezzo 4`

## 11. Note dall'esecuzione

- **Motivo dell'admin.** Gli spazi all'inizio e alla fine si tolgono. Il modulo rifiuta più di 200 caratteri; se il servizio ricevesse comunque un testo più lungo, si ferma con un errore di programmazione (`ValueError`), non con un messaggio per l'utente.
- **Indirizzo di cancellazione aperto a mano nelle ultime 2 ore.** La pagina di conferma mostra "Questa prenotazione non si può cancellare dal sito." e nessun pulsante; se si invia comunque, compare il messaggio di `too_late_to_cancel`.
- **Annullamenti del sistema già nel database.** La riga del registro di un annullamento fatto prima di questo pezzo resta con l'ora in UTC (`...Z`): le righe non si modificano mai. Quelle nuove sono in ora italiana.
- **Modulo dell'admin inviato vuoto.** Il primo test della pagina di dettaglio ha trovato un errore: con un invio senza campi la cancellazione non partiva (`request.POST or None` considera "vuoto" un invio senza campi). Corretto: il motivo è facoltativo, quindi anche un invio vuoto cancella.
- **Test rossi delle pagine.** I test delle pagine sono stati scritti prima del codice, ma eseguiti per la prima volta dopo, perché in quel momento il database di prova era occupato dalla suite completa. Per i passi 1–3 i test sono stati visti fallire prima del codice.
- **Password di prova.** Per la prova nel browser sono state impostate nuove password di prova per `DIEGO`, `T001` e `T002` nel database di sviluppo; non sono scritte in nessun file del progetto.

## 12. Verifiche eseguite

09/12/2026, sul PC.

| Verifica | Esito |
| --- | --- |
| Test rossi prima del codice | Eseguita per i passi 1–3: passo 1 `AttributeError` (`CANCELLED_STATUSES` mancante); passo 2 `ModuleNotFoundError` (`bookings.services.cancellation`). Passo 4: vedi sezione 11 |
| Controprova di concorrenza | Eseguita: senza i blocchi delle righe il test fallisce 3 volte su 5 (`2 != 1`, due cancellazioni riuscite); con i blocchi passa 5 volte su 5 |
| Test verdi | Eseguita: 224 test superati (223 secondi) |
| `manage.py check` | Eseguita: "System check identified no issues (0 silenced)." |
| `makemigrations --check --dry-run` | Eseguita: "No changes detected" |
| Migrazioni sul database di sviluppo | Eseguita: `bookings.0002_admin_reason_and_history_constraints` applicata senza errori |
| Traduzioni | Eseguita: 23 testi nuovi tradotti, 12 proposte "fuzzy" riscritte; nessuna voce vuota né "fuzzy"; `compilemessages` senza errori |
| Prova nel browser | Eseguita da Claude con Claude in Chrome (vedi sotto) |
| CI | Vedi la PR |

### Prova nel browser (09/12/2026, verso le 14:25)

| Controllo | Esito |
| --- | --- |
| Il tesserato cancella | T001 apre "Cancella" su Calcio 10/12 18:00, vede il riepilogo, conferma: "Prenotazione cancellata.", stato Cancellata "da te" con data e ora |
| Ultime 2 ore | L'admin prenota Tennis 1 alle 16:00 di oggi per T001; T001 vede il pulsante disattivato e la spiegazione; aprendo a mano l'indirizzo, nessun pulsante di conferma |
| Admin nelle ultime 2 ore | Dal nome nel calendario al dettaglio; la nota annuncia "Cancellata dall'admin"; cancellata con motivo "Rete da sistemare" |
| Admin prima delle ultime 2 ore | L'offerta di Bocce 10/12 15:00, motivo "Torneo sociale": stato Cancellata |
| Slot di nuovo libero | Tennis 1 alle 16:00 torna "Prenota" nel calendario |
| Storico dell'admin | La pagina di T001 elenca le 3 prenotazioni cancellate con autore, motivo e link al dettaglio |
| Storico del tesserato | "da te", "dall'admin" con il motivo; in inglese "by you", "by the admin", stati tradotti, motivo dell'admin uguale |
| Registro azioni | 2 righe `booking_cancelled` (prima/dopo, ore italiane, motivo); nessuna riga per la cancellazione del tesserato |
