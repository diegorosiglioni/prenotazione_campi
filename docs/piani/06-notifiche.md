# Piano 6 – Notifiche e job giornaliero

09/12/2026 · approvato dall'utente con le proposte consigliate

Sesto dei 7 pezzi di `specifiche-tecniche.md` (sezione 7). Alla fine di questo pezzo:
- tesserato e admin hanno una pagina "Notifiche" con il contatore dei non letti nel menu;
- i servizi già scritti creano le notifiche della tabella "Notifiche interne" dei requisiti;
- il comando `send_card_reminders` crea gli avvisi di scadenza della tessera, senza doppioni.

Le notifiche esistono solo dentro il sito: niente email né SMS (fuori perimetro). Il servizio `scheduler` che lancia il comando ogni ora si scrive con il deploy, nel pezzo 7 (scelta 10).

## 1. Prerequisiti

- Branch `feature/notifiche`, creato da `develop` dopo il merge della PR #11.
- Database di sviluppo avviato (`docker compose up -d db`).
- Nessuna nuova dipendenza.

## 2. Requisiti coperti

| Requisito | Cosa si realizza qui |
| --- | --- |
| Notifiche interne (tabella dei requisiti) | Le 10 notifiche, create dai servizi nel momento indicato |
| RF-14, RF-28, RF-40 | Notifica al tesserato per ogni prenotazione annullata dal sistema (campo bloccato, account bloccato, account disattivato) |
| RF-17, RF-19 | Notifica al tesserato quando l'admin cancella una sua prenotazione |
| RF-27, RF-28, RF-29 | Avviso del primo strike; account bloccato (tesserato e admin); account sbloccato |
| RF-26, RF-39 | Debito aperto; strike rimosso dopo il saldo |
| RF-36 | Tessera in scadenza (10 giorni prima) e "La tessera scade oggi", con il comando giornaliero |
| RF-38 | Pagina delle notifiche: segna come letta, storico consultabile, contatore dei non letti |
| RNF-02 | Si salvano tipo e dati; il testo si genera nella lingua dell'utente quando legge |
| RNF-03 | Il comando usa la data italiana, anche a cavallo della mezzanotte e del cambio dell'ora |

## 3. Scelte prese

Approvate dall'utente il 09/12/2026 con la proposta consigliata di ciascuna. Le scelte 2, 3, 4, 6 e 9 riguardano il significato dei requisiti; le altre sono scelte tecniche o di pagina.

1. **Quali notifiche, da quale servizio.** Una per ogni riga della tabella dei requisiti, niente di più:

   | Tipo (`kind`) | A chi | Dove nasce | Quando |
   | --- | --- | --- | --- |
   | `booking_created` | tesserato | `create_booking` | Solo quando prenota l'admin; il testo dice se è offerta |
   | `booking_cancelled` | tesserato | `cancel_booking` | Solo quando cancella l'admin (`cancelled` o `admin_cancelled`); con il motivo dell'admin, se c'è |
   | `booking_system_cancelled` | tesserato | `cancel_by_system` | Per ogni prenotazione annullata, con il motivo di sistema tradotto |
   | `first_strike` | tesserato | dopo ogni nuovo strike | Scelta 2 |
   | `account_blocked` | tesserato | blocco al secondo strike | Solo quando l'account passa a bloccato (RF-28) |
   | `member_blocked` | admin | blocco al secondo strike | Come sopra |
   | `account_unblocked` | tesserato | `unblock_member` | Solo se l'account era bloccato |
   | `debt_opened` | tesserato | esiti e cancellazione dell'admin | Scelta 6 |
   | `strike_removed` | tesserato | `register_settlement` | Scelta 7 |
   | `card_expiring`, `card_expires_today` | tesserato | comando `send_card_reminders` | Scelta 9 |

   Non generano notifiche: le azioni del tesserato su sé stesso (prenotare, cancellare), la rimozione manuale di uno strike, la correzione dell'esito che toglie uno strike, il saldo senza strike, le prenotazioni finite senza esito (decisione del 2026-10-20).

2. **Cosa vuol dire "primo strike"** (RF-27). Un tesserato può tornare a zero strike (saldo, sblocco, rimozione), quindi "primo" non è ovvio.
   - **A (consigliata).** L'avviso parte quando un nuovo strike lascia il tesserato con **esattamente 1 strike attivo** e l'account **non bloccato**. Testo: "Hai ricevuto uno strike (no-show, Tennis 1 del 10/12/2026 alle 18:00). Puoi continuare a prenotare, ma al secondo strike l'account viene bloccato." Su un account bloccato non parte, perché la frase "puoi continuare a prenotare" sarebbe falsa.
   - B. Un avviso per ogni strike che non blocca l'account, con il numero degli strike attivi.
   - C. Solo il primissimo strike nella vita dell'account.

   Una correzione tra No-show e Non pagata sostituisce lo strike ma non ne crea uno nuovo: nessun avviso.

3. **Un'azione, più notifiche.** Esempio: l'admin cancella nelle ultime 2 ore con addebito e strike, e il tesserato arriva al secondo strike. Nascono "prenotazione cancellata", "debito aperto", "account bloccato" e un "annullata dal sistema" per ogni prenotazione futura.
   - **A (consigliata).** Una notifica per ogni evento, come nella tabella dei requisiti: ognuna dice una cosa sola ed è facile da provare.
   - B. Una sola notifica riassuntiva per azione: meno righe, ma testi composti e molti più casi da tradurre e provare.

4. **Account disattivato** (RF-40). Il tesserato disattivato non può accedere, ma le sue prenotazioni annullate sono "annullate dal sistema".
   - **A (consigliata).** Le notifiche nascono lo stesso: la regola resta una sola, e se l'admin riattiva l'account (regola aggiunta del 2026-10-28) il tesserato trova scritto cosa è successo.
   - B. Nessuna notifica per gli account disattivati.

5. **Cosa si salva.** Tipo (`kind`) e dati (`params`, in JSON), mai il testo (RNF-02, decisione del 2026-10-20). Nei dati vanno i valori che servono al testo, copiati nel momento dell'evento: codice del campo, inizio (istante con fuso), importo, motivo di sistema (codice) o motivo dell'admin (testo), tipo di strike. Il testo si genera alla lettura con gettext, nella lingua dell'utente; date `gg/mm/aaaa` e ore a 24 ore in ora italiana (RNF-10). Una prenotazione non cambia mai campo né orario (RF-45), quindi la copia non va fuori sincrono. Il motivo dell'admin compare così com'è, non tradotto (RF-18). Un tipo sconosciuto (per esempio da una versione futura) mostra un testo generico invece di un errore.

6. **Quando nasce "debito aperto".** Quando un importo va a debito, cioè quando il debito della prenotazione diventa maggiore di zero:
   - esito No-show o Non pagata;
   - correzione da Pagata o Offerta verso No-show o Non pagata;
   - cancellazione dell'admin con addebito su una prenotazione non pagata.
   Non nasce per la correzione tra No-show e Non pagata (l'addebito resta lo stesso) né per la cancellazione con addebito di una prenotazione pagata (il pagamento copre l'importo, RF-17). Testo con campo, data, ora e importo, e "si salda in contanti in sede".

7. **"Strike rimosso dopo il saldo"** (RF-39). Solo se il saldo ha davvero tolto uno strike attivo (se l'admin l'aveva già tolto a mano, niente avviso). Se in quel momento l'account è bloccato, il testo aggiunge "L'account resta bloccato finché non lo sblocca l'admin."

8. **Avviso all'admin per l'account bloccato.** Va all'unico account admin (RF-01), anche quando è stato l'admin stesso a dare lo strike: l'account è condiviso tra gestore e bar, quindi l'avviso serve a chi apre il sito dopo. Nei dati nome, cognome e codice tessera del tesserato; la notifica ha il link alla pagina del tesserato. Le altre notifiche non hanno link (il tesserato non ha una pagina di dettaglio della prenotazione).

9. **Promemoria della tessera** (RF-36). Il comando gira ogni ora; se il server resta spento proprio il decimo giorno prima della scadenza, un controllo "solo il decimo giorno" perderebbe l'avviso.
   - **A (consigliata).** "Tessera in scadenza" parte alla prima esecuzione in cui mancano **da 10 a 1 giorni** alla scadenza; "La tessera scade oggi" il giorno della scadenza, e non dopo. Il testo dice la data ("La tua tessera scade il 30/11/2026. Rinnovala in sede per continuare a prenotare."), non "tra 10 giorni", così è vero anche se parte in ritardo. Se l'admin crea un account o aggiorna la scadenza a meno di 10 giorni, l'avviso arriva alla prima esecuzione.
   - B. Solo esattamente il decimo giorno prima e il giorno stesso, come dice alla lettera il requisito.

   In entrambi i casi: solo tesserati con account attivo (i bloccati sì, i disattivati no); niente doppioni grazie alla chiave `dedup_key` con la data di scadenza (`card_expiring:2026-11-30`, `card_expires_today:2026-11-30`), protetta da un vincolo del database; dopo un rinnovo la data cambia e i promemoria ripartono. "Oggi" è la data italiana (RNF-03).

10. **Esecuzione ogni ora.** In questo pezzo solo il comando `manage.py send_card_reminders`, che stampa quante notifiche ha creato. Il servizio `scheduler` di `compose.prod.yaml` si scrive nel pezzo 7, insieme al resto del deploy. In sviluppo il comando si lancia a mano.

11. **Pagina "Notifiche"** (RF-38), per tesserato e admin, all'indirizzo `/notifications/`.
    - Elenco dalla più recente, con data e ora; le non lette in evidenza.
    - Pulsante "Segna come letta" su ogni non letta e "Segna tutte come lette" in alto. Aprire la pagina non le segna da sola: il requisito dice che "si possono segnare".
    - Le lette restano nell'elenco (lo storico). Nessuna divisione in pagine: i volumi sono bassi (RNF-09).
    - Nel menu la voce "Notifiche", con il numero dei non letti tra parentesi quando ce ne sono. Il numero lo calcola un *context processor* (una piccola funzione che Django esegue per ogni pagina e che aggiunge un valore a tutti i template).
    - Ognuno vede e segna solo le proprie notifiche: quelle di un altro rispondono "non trovata" (404).

12. **Registro azioni.** Nessuna riga per le notifiche né per "segna come letta": non sono azioni dell'admin su prenotazioni, pagamenti, strike o utenti (RNF-07). L'azione che genera la notifica ha già la sua riga.

13. **Transazioni e ordine.** Ogni notifica si crea dentro la transazione del servizio che la causa: se l'azione fallisce, non resta nessuna notifica. La creazione passa da una sola funzione, `notifications.services.notify(user, kind, **params)`. Nessun nuovo blocco di righe: le notifiche non hanno regole di concorrenza, tranne i doppioni del comando, già impediti dal vincolo del database.

14. **Nessun nuovo codice d'errore.** Le notifiche non rifiutano niente.

## 4. Modello dati

Una migrazione in `notifications` (l'app esiste già, vuota):

| Modifica | Note |
| --- | --- |
| `Notification` | `user`, `kind` (i tipi della scelta 1), `params` (JSON, con il codificatore di Django per date e importi), `created_at` (`default=common.clock.now`), `read_at`, `dedup_key` (facoltativa) |
| Vincolo | (`user`, `dedup_key`) univoco quando `dedup_key` è presente |
| Indice | (`user`, `read_at`), per il contatore dei non letti |

## 5. Servizi e pagine

### Servizi

| File | Funzioni |
| --- | --- |
| `notifications/services.py` | `notify(user, kind, dedup_key=None, **params)`; `unread_count(user)`; `mark_read(user, notification)`, `mark_all_read(user)` |
| `notifications/texts.py` | `render(notification)`: il testo nella lingua attiva, dal tipo e dai dati |
| `notifications/reminders.py` | `send_card_reminders()`: crea gli avvisi della scelta 9 e restituisce quanti ne ha creati |
| `notifications/management/commands/send_card_reminders.py` | Il comando, che chiama la funzione qui sopra |

Punti dei servizi esistenti in cui si aggiunge la chiamata (elenco di `handoff.md`):

| Servizio | Notifiche |
| --- | --- |
| `bookings/services/booking.py`: `create_booking` (admin), `cancel_by_system` | `booking_created`; `booking_system_cancelled` per ogni prenotazione |
| `bookings/services/cancellation.py`: `cancel_booking` (admin) | `booking_cancelled`; `debt_opened` se c'è debito |
| `bookings/services/outcomes.py`: `set_outcome`, `correct_outcome` | `debt_opened` (scelta 6) |
| `bookings/services/sanctions.py`: `block_if_second_strike`, `unblock_member` | `first_strike` (scelta 2), `account_blocked` e `member_blocked`; `account_unblocked` |
| `bookings/services/payments.py`: `register_settlement` | `strike_removed` (scelta 7) |

`block_court` e `deactivate_member` passano già da `cancel_by_system`: non cambiano. Per l'avviso del primo strike, `block_if_second_strike` riceve lo strike appena creato (o nessuno, quando una correzione non ne crea), così sa se c'è un nuovo strike da segnalare.

### Pagine

| Indirizzo | Chi | Contenuto |
| --- | --- | --- |
| `/notifications/` | tesserato e admin | Elenco, "Segna come letta", "Segna tutte come lette" (scelta 11) |
| menu di `base.html` | tesserato e admin | "Notifiche (N)" |

## 6. Passi e comandi (PowerShell)

**Passo 1 – Modello e testi.** Prima i test (vincolo `dedup_key`, testi in italiano e inglese, tipo sconosciuto), **eseguiti e visti fallire**; poi modello, migrazione, `notify` e `render`.
```powershell
.\.venv\Scripts\python.exe manage.py makemigrations notifications
.\.venv\Scripts\python.exe manage.py test notifications --noinput
```

**Passo 2 – Notifiche nei servizi.** Prima i test di ogni evento della scelta 1 (compresi i casi in cui la notifica **non** deve nascere), visti fallire; poi le chiamate nei servizi.

**Passo 3 – Comando giornaliero.** Prima i test (finestra di 10 giorni, giorno della scadenza, niente doppioni alla seconda esecuzione, disattivati esclusi, data italiana a mezzanotte), visti fallire; poi `reminders.py` e il comando.

**Passo 4 – Pagine.** Prima i test delle pagine, visti fallire; poi view, URL, context processor, template e menu.

**Passo 5 – Traduzioni.** `makemessages`, traduzione a mano (riscrivendo le voci "fuzzy"), `compilemessages`.

**Passo 6 – Verifiche.** Test, `check`, `makemigrations --check --dry-run`, `migrate` sul database di sviluppo, prova nel browser con Claude in Chrome:
- l'admin prenota a nome di T002: T002 vede "Notifiche (1)" e il testo giusto; "Segna come letta" fa sparire il numero;
- l'admin cancella una prenotazione di T002 con un motivo: notifica con il motivo;
- No-show su una prenotazione già iniziata: "debito aperto" e "primo strike"; il secondo strike: "account bloccato" al tesserato, "annullata dal sistema" per le prenotazioni future, e l'avviso all'admin con il link al tesserato;
- saldo: "strike rimosso" con la frase sull'account bloccato; sblocco: "account sbloccato";
- blocco di un campo con una prenotazione sopra: "annullata dal sistema: campo bloccato";
- `send_card_reminders` lanciato a mano dopo aver messo una scadenza vicina a T001: un avviso; lanciato di nuovo: nessun doppione;
- le stesse notifiche in inglese, cambiando lingua; "Segna tutte come lette".

**Passo 7 – Documenti.** `decisioni.md` (scelte approvate), specifiche (sezione 2, `Notification`, e sezione 5, job), `CLAUDE.md`, `handoff.md`, questo piano (note ed esiti).

## 7. Test da scrivere prima del codice

| File | Test | Cosa verifica |
| --- | --- | --- |
| `notifications/tests/test_models.py` | `test_rf36_dedup_key_unique_per_user_in_db` | Due notifiche con la stessa chiave per lo stesso utente rifiutate; senza chiave ammesse; stessa chiave per utenti diversi ammessa |
| `notifications/tests/test_texts.py` | `test_rnf02_text_in_reader_language` | Stessa notifica in italiano e in inglese; data e ora italiane |
| | `test_rf18_admin_reason_not_translated_system_reason_translated` | Motivo dell'admin uguale nelle due lingue; motivo di sistema tradotto |
| | `test_rnf02_unknown_kind_shows_generic_text` | Nessun errore per un tipo sconosciuto |
| `notifications/tests/test_events.py` | `test_admin_booking_notifies_member` | `booking_created` (anche offerta); nessuna se prenota il tesserato |
| | `test_rf19_admin_cancellation_notifies_member` | `booking_cancelled` con motivo; nessuna se cancella il tesserato |
| | `test_rf14_court_block_notifies_each_member` | `booking_system_cancelled` con `court_blocked`, una per prenotazione annullata; nessuna per quelle già iniziate |
| | `test_rf40_deactivation_notifies_cancelled_bookings` | Scelta 4 |
| | `test_rf27_first_strike_warning` | Primo strike: avviso; strike con uno già attivo: niente "primo strike"; strike su account bloccato: niente avviso |
| | `test_rf27_correction_between_no_show_and_unpaid_no_new_warning` | Lo strike sostituito non genera avvisi |
| | `test_rf28_block_notifies_member_and_admin` | `account_blocked` e `member_blocked` una volta; terzo strike: nessun nuovo avviso di blocco; `booking_system_cancelled` con `account_blocked` |
| | `test_rf29_unblock_notifies_member` | `account_unblocked`; nessuna se non era bloccato |
| | `test_rf26_debt_opened_notifications` | No-show, Non pagata, correzione Pagata → No-show, cancellazione con addebito: avviso; Pagata cancellata con addebito e correzione No-show → Non pagata: nessun avviso |
| | `test_rf39_strike_removed_after_settlement` | Avviso con la frase sul blocco quando serve; nessun avviso se lo strike era già stato tolto |
| | `test_notifications_rolled_back_with_failed_action` | Un'azione rifiutata non lascia notifiche |
| `notifications/tests/test_reminders.py` | `test_rf36_card_expiring_within_ten_days` | Scelta 9: 11 giorni prima niente; 10 e 3 giorni prima un avviso |
| | `test_rf36_card_expires_today` | Il giorno della scadenza "scade oggi"; il giorno dopo niente |
| | `test_rf36_no_duplicates_on_rerun` | Seconda esecuzione: zero nuove notifiche |
| | `test_rf36_renewal_restarts_reminders` | Nuova data di scadenza: nuovi avvisi |
| | `test_rf36_only_active_members` | Disattivati e admin esclusi; bloccati inclusi |
| | `test_rnf03_reminders_use_italian_date` | Alle 23:30 UTC del giorno prima, in Italia è già il giorno della scadenza |
| | `test_rf36_command_reports_count` | Il comando stampa quante notifiche ha creato |
| `notifications/tests/test_pages.py` | `test_rf38_list_shows_own_notifications` | Solo le proprie, dalla più recente; non lette in evidenza |
| | `test_rf38_mark_read_and_mark_all_read` | Segna una, segna tutte; restano nell'elenco |
| | `test_rf38_cannot_mark_other_users_notification` | 404 |
| | `test_rf38_unread_counter_in_menu` | "Notifiche (2)" per il tesserato e per l'admin; senza numero a zero |
| | `test_rf38_page_requires_login` | Rimanda al login |
| | `test_rnf02_notifications_page_in_english` | Testi in inglese |

I test esistenti dei servizi non cambiano: le notifiche si provano nei file nuovi.

## 8. Verifiche da eseguire davvero

| Verifica | Comando | Risultato atteso |
| --- | --- | --- |
| Test rossi prima del codice | `manage.py test notifications --noinput` (a ogni passo, anche per le pagine) | Falliscono i test nuovi, per i motivi attesi |
| Test verdi | `manage.py test --noinput` | Tutti superati, con il numero dei test |
| Configurazione | `manage.py check` | "System check identified no issues" |
| Migrazioni | `makemigrations --check --dry-run` | "No changes detected" |
| Migrazioni sul database di sviluppo | `manage.py migrate` | Migrazione applicata senza errori |
| Comando | `manage.py send_card_reminders`, due volte | La seconda volta 0 notifiche |
| Traduzioni | `compilemessages` | Nessun errore; nessuna voce vuota o "fuzzy" |
| Prova nel browser | Passo 6 | Annotata come eseguita, con l'esito |
| CI | Esito sulla PR | Verde |

## 9. Fuori da questo pezzo

- Servizio `scheduler` in `compose.prod.yaml` e il resto del deploy: pezzo 7.
- Lista "da chiudere", "Debiti e rimborsi" di tutti i tesserati, incassi del giorno: pezzo 7.
- Email e SMS: fuori perimetro dei requisiti.
- Per quanto tempo si conservano le notifiche: fa parte della conservazione dei dati (RNF-06), ancora aperta.

## 10. Commit proposti

1. `docs(piani): aggiunge il piano di notifiche e job giornaliero`
2. `feat(notifiche): aggiunge il modello delle notifiche e i testi tradotti`
3. `feat(notifiche): crea le notifiche da prenotazioni, cancellazioni, esiti e strike`
4. `feat(notifiche): aggiunge il comando dei promemoria della tessera`
5. `feat(notifiche): aggiunge la pagina delle notifiche e il contatore nel menu`
6. `docs: aggiorna decisioni, specifiche e passaggio di consegne del pezzo 6`

## 11. Note dall'esecuzione

- **Funzioni in più rispetto al piano.** `notify_once()` (crea una notifica solo se la chiave `dedup_key` non c'è già, anche con due esecuzioni insieme) e `booking_params()` in `notifications/services.py`; `notify_if_debt_opened()` in `bookings/services/payments.py`, usata da esiti e cancellazioni. `notify()` accetta l'utente o il suo numero, così i servizi passano `booking.member_id`.
- **Primo strike.** `block_if_second_strike()` riceve lo strike appena creato (`new_strike`); per questo `_apply()` degli esiti e `cancel_booking()` restituiscono lo strike che creano. Nella correzione tra No-show e Non pagata non si passa niente: lo strike è solo sostituito.
- **Ordine delle notifiche.** Come le righe del registro: prima quella dell'azione (cancellazione, debito), poi primo strike o blocco, poi gli annullamenti del sistema.
- **File vuoti di Django.** `notifications/tests.py` (creato da `startapp`) è diventato la cartella `notifications/tests/`.
- **Test rossi.** Tutti e quattro i passi con i test eseguiti e visti fallire prima del codice: passo 1 `ImportError` (`Notification` mancante); passo 2: 20 test su 23 falliti perché le notifiche non nascevano (i 3 superati controllano che una notifica **non** nasca, o che sparisca con la transazione: passavano già, com'era da aspettarsi); passo 3 `ModuleNotFoundError` (`notifications.reminders`); passo 4: 9 errori `NoReverseMatch` e 1 fallimento (contatore nel menu). I test in inglese sono passati solo dopo la traduzione.
- **Traduzioni.** Fatte a ogni passo, così ogni commit ha i test verdi: 23 testi nuovi; 5 proposte "fuzzy" riscritte.
- **Merge della PR #12.** Il branch `docs/stato-pezzo-5`, ancora aperto, è stato unito in `feature/notifiche` con un merge normale, perché tocca gli stessi file (`CLAUDE.md`, `handoff.md`) di questo pezzo.
- **Dati di prova.** Per la prova nel browser: nuove password di prova per `DIEGO`, `T001` e `T002` (non salvate nel progetto); tre prenotazioni di T002 inserite con uno script (due già iniziate oggi alle 15:00 e alle 16:00, una per l'11/12); alla fine la scadenza della tessera di T001 è tornata al 31/12/2027 e il blocco di prova del campo Calcio è stato rimosso, con i servizi del sito (le due azioni sono nel registro).

## 12. Verifiche eseguite

09/12/2026, sul PC.

| Verifica | Esito |
| --- | --- |
| Test rossi prima del codice | Eseguita per tutti i passi (vedi sezione 11) |
| Test verdi | Eseguita: 333 test superati (336 secondi) |
| `manage.py check` | Eseguita: "System check identified no issues (0 silenced)." |
| `makemigrations --check --dry-run` | Eseguita: "No changes detected" |
| Migrazioni sul database di sviluppo | Eseguita: `notifications.0001_initial` applicata senza errori |
| Comando | Eseguita: "Promemoria della tessera creati: 1", poi "Promemoria della tessera creati: 0" |
| Traduzioni | Eseguita: `msgfmt --statistics` dice 252 testi tradotti, nessuno vuoto né "fuzzy"; `compilemessages` senza errori |
| Prova nel browser | Eseguita da Claude con Claude in Chrome (vedi sotto) |
| CI | Da vedere sulla PR |

### Prova nel browser (09/12/2026, verso le 17:05)

| Controllo | Esito |
| --- | --- |
| Prenotazione dell'admin | L'admin prenota Tennis 1 del 12/12 alle 09:00 per T002: T002 riceve "L'admin ha prenotato per te Tennis 1 il 12/12/2026 alle 09:00." |
| Cancellazione dell'admin | Con motivo "Prova notifiche": "L'admin ha cancellato la tua prenotazione di Tennis 1 del 12/12/2026 alle 09:00. Motivo: Prova notifiche" |
| No-show e secondo strike | No-show sulle 15:00 di T002: "Hai un debito di € 20,00…" e "Hai ricevuto uno strike (no-show, …)"; Non pagata sulle 16:00: debito di € 10,00, "Il tuo account è stato bloccato…", Pallacanestro dell'11/12 "annullata dal sistema. Motivo: account bloccato." |
| Avviso all'admin | Menu "Notifiche (1)": "L'account di Luca Prova (T002) è stato bloccato al secondo strike." con il link, che apre la pagina di T002 |
| Saldo e sblocco | Saldo delle 15:00: "…lo strike collegato è stato rimosso. L'account resta bloccato finché non lo sblocca l'admin."; sblocco: "Il tuo account è stato sbloccato…" |
| Blocco del campo | Calcio del 10/12 alle 18:00 offerto a T001, poi Calcio bloccato 17:00–20:00: T001 riceve "L'admin ti ha offerto Calcio…" e "…annullata dal sistema. Motivo: campo bloccato." |
| Promemoria della tessera | Scadenza di T001 portata al 15/12/2026; comando: T001 riceve "La tua tessera scade il 15/12/2026. Rinnovala in sede per continuare a prenotare." |
| Pagina e contatore | T002 "Notifiche (9)", dalla più recente, le non lette in grassetto; "Segna come letta" → "Letta" e "Notifiche (8)"; "Segna tutte come lette" → contatore sparito, le 9 notifiche restano nell'elenco |
| Inglese | T002 in inglese: tutte e 9 tradotte ("You owe € 20.00 for Tennis 1 on 09/12/2026 at 15:00…"), motivo dell'admin non tradotto; poi lingua rimessa in italiano |

Osservazione: dopo l'aggiornamento il browser usava ancora il vecchio `site.css` dalla sua memoria (cache), quindi le non lette non erano in grassetto finché la pagina non ha riletto il file. In produzione la questione si risolve con i nomi dei file statici che cambiano a ogni versione; da vedere con il deploy (pezzo 7).

