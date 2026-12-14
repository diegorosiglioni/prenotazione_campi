# 13-1 – Pulizia di ciò che è escluso dai requisiti

14/12/2026 · branch `feature/adattamento-1-pulizia` · piano **approvato** dall'utente il 14/12/2026 con le opzioni consigliate P1–P7 (registrate in `decisioni.md`) · **in esecuzione**: fatti i commit 1–7 (sezione 11), verifiche nella sezione 12; mancano la prova nel browser e il commit 8

Primo pezzo dell'adattamento di Django ai requisiti REQ (`piani/13-adattamento.md`, sezione 3, riga 1). Toglie dal codice le funzioni che i nuovi requisiti escludono, così i pezzi successivi non devono adattarle e i test che restano descrivono solo regole ancora valide. **Non aggiunge funzioni nuove.**

Alla fine di questo pezzo:
- non esiste più il registro delle azioni dell'admin (app `audit`);
- non esistono più i blocchi dei campi, il "campo attivo", la pagina dei prezzi e quella degli incassi del giorno;
- l'admin non può più disattivare o riattivare un account;
- al 2° strike l'account si blocca ma le prenotazioni future **restano** (nessun annullamento automatico);
- un socio può prenotare due campi nello stesso orario (per esempio i due campi da tennis).

Glossario minimo:
- **Annullamento del sistema**: oggi il sito cancella da solo le prenotazioni future quando l'admin blocca un campo, disattiva un account o quando arriva il 2° strike (funzione `cancel_by_system()`, stato "Annullata dal sistema").
- **Vincolo di esclusione**: regola scritta nel database PostgreSQL che rifiuta due righe con intervalli di tempo sovrapposti; oggi ce ne sono due, uno per campo e uno per persona.
- **Migrazione**: file di Django che cambia la struttura del database un passo alla volta.

## 1. Punto di partenza (verificato il 14/12/2026)

- Database di sviluppo in Docker "healthy".
- **La PR #20 (piano generale) era ancora aperta**, quindi `develop` non conteneva `piani/13-adattamento.md` né le decisioni A1–A12. Per aggiornare `decisioni.md`, `handoff.md` e `CLAUDE.md` senza conflitti, il branch `feature/adattamento-1-pulizia` (ancora senza commit) è stato spostato sopra `origin/feature/adattamento-django` (commit `f4e9228`), senza branch remoto collegato. Dopo il merge della #20 in `develop`, la PR di questo pezzo verso `develop` conterrà solo i commit del pezzo 1.
- Documenti aggiornati e lasciati **senza commit** a fine sessione: questo piano, `decisioni.md`, `handoff.md`, `CLAUDE.md`. Il primo commit del pezzo (sezione 9, punto 1) li comprende.
- **403 test** nella suite (`def test_` contati nel codice; l'ultima esecuzione verde è del 14/12/2026, lavoro 13).
- Dati del database di sviluppo toccati da questo pezzo (lettura fatta oggi, senza modifiche): 42 righe del registro azioni, 3 blocchi dei campi, 0 campi disattivati, 0 account disattivati, 4 prenotazioni "Annullata dal sistema" (2 per campo bloccato, 2 per account bloccato) su 23.

## 2. Requisiti coperti

| Requisito | Cosa vuol dire qui |
| --- | --- |
| REQ-BOOK-06 | Si possono prenotare entrambi i campi da tennis nello stesso orario: sparisce il vincolo "una persona, un campo alla volta" (RF-44) |
| REQ-PEN-04 (solo la parte "nessun annullamento automatico") | Al 2° strike l'account si blocca, ma le prenotazioni future restano. Il resto della revoca (nomi, riabilitazione, soglia) è del pezzo 10 |
| REQ-ROLE-01 (solo la parte "nessun registro") | Non si registra più chi ha fatto un'azione in un registro a parte. Gli autori salvati sulle prenotazioni e sui movimenti (`created_by`, `cancelled_by`, `outcome_by`) restano fino al pezzo 7 |
| D8, D16, D17, RF-56 tolto | Registro azioni, pagina dei prezzi, blocchi dei campi, campo attivo, disattivazione, incassi del giorno |

## 3. Cosa si toglie

### 3.1 Registro azioni (D8)
- App `audit` intera: `audit/` (modello `ActionLog`, `log_action()`, `views.py` vuoto, migrazione `0001_initial`, test) e la voce in `INSTALLED_APPS`.
- Tutte le chiamate a `log_action()`: 3 in `accounts/services.py` (creazione, modifica, password temporanea), 1 in `bookings/services/booking.py` (prenotazione dell'admin), 1 in `cancellation.py`, 2 in `outcomes.py`, 2 in `payments.py` (saldo, rimborso), 3 in `sanctions.py` (blocco, rimozione strike, sblocco), oltre a quelle delle funzioni tolte qui sotto.
- Funzioni che servivano solo al registro: `booking_snapshot()`, `booking_money_snapshot()` e `_local_or_none()` in `booking.py`; `member_snapshot()` e `SNAPSHOT_FIELDS` in `accounts/services.py`; `_strike_snapshot()` in `sanctions.py`; `block_snapshot()` in `courts/services.py`.
- Pulizia dei dati vecchi (`accounts/privacy.py`, `purge_old_data`): la cancellazione del registro dopo 24 mesi, il campo `action_logs` del risultato e la riga stampata "Righe del registro azioni cancellate".
- Informativa privacy (`templates/privacy.html`): le due frasi che citano "il registro delle azioni dell'admin" (vedi P4).

### 3.2 Blocchi dei campi e campo attivo (D17)
- Modello `courts.CourtBlock` con il suo vincolo `court_block_end_after_start`.
- Campo `Court.is_active` (nessuna pagina lo cambiava).
- Servizi `block_court()` e `remove_block()` (`courts/services.py`).
- Nel servizio di prenotazione: il controllo "campo non attivo o bloccato" e quindi l'errore `court_blocked` (`common/errors.py`).
- Nel calendario (`bookings/calendar.py`, `_calendar.html`): lo stato "Bloccato" della cella, la voce della legenda e lo stile `.cell-blocked` di `static/css/site.css`; i filtri `is_active=True` sui campi (anche in `bookings/views.py`, pagina di conferma).

### 3.3 Pagina dei prezzi (D16)
- Servizio `set_price()`, `PriceForm`, e la pagina "Prezzi e blocchi" (`/staff/courts/`) intera: `courts/views.py`, `courts/urls.py`, `courts/forms.py` (con `BlockForm` e `DateTimePairWidget`), `courts/services.py`, i template `courts/templates/courts/staff/courts.html` e `courts/templates/courts/widgets/datetime_pair.html`, l'`include("courts.urls")` di `config/urls.py` e la voce del menu in `templates/base.html`.
- Restano i modelli `CourtType` e `Court`, la migrazione dei 5 campi e la copia del prezzo sulla prenotazione (REQ-BOOK-14).

### 3.4 Incassi del giorno (RF-56)
- `daily_takings()`, `DailyTakings`, `CASH_KINDS`, `_start_of_day()` in `bookings/services/payments.py`.
- La pagina `/staff/takings/` (`staff_takings` in `bookings/views.py` e `bookings/urls.py`), il template `bookings/templates/bookings/staff/takings.html` e la voce "Incassi" del menu. Gli stili usati solo da questa pagina, se ce ne sono, si tolgono da `site.css`.
- `_parse_date()` resta: la usano anche calendario e conferma.

### 3.5 Disattivazione e riattivazione degli account (D17)
- `deactivate_member()`, `reactivate_member()`, `_set_active()` (`accounts/services.py`).
- Le azioni `deactivate` e `reactivate` della scheda utente (`accounts/views.py`), il riquadro con il pulsante e la riga "Attivo / Disattivato" in `user_detail.html`, la colonna e lo stile "disattivato" in `user_list.html`, i due messaggi "Account disattivato." e "Account riattivato.".
- Il campo `User.is_active` **resta** come segno dell'account reso anonimo (vedi P2).

### 3.6 Annullamento del sistema (`cancel_by_system()`)
- La funzione `cancel_by_system()` (`booking.py`) e le sue 3 chiamate: blocco del campo, disattivazione, 2° strike (`sanctions._block()`).
- Testo della notifica del blocco (`notifications/texts.py`, `_account_blocked`): si toglie la frase "Le prenotazioni non ancora iniziate sono state annullate." (l'italiano e la traduzione inglese).
- **Restano** fino al pezzo 7 lo stato "Annullata dal sistema", il campo `system_reason`, le scelte `SystemReason`, il vincolo che li lega e il testo della notifica `BOOKING_SYSTEM_CANCELLED`: servono a mostrare le 4 prenotazioni e le notifiche già nel database (vedi P3).

### 3.7 Una persona, un campo alla volta (RF-44)
- Il vincolo di esclusione `booking_no_member_overlap`, la voce `member_overlap` di `CONSTRAINT_ERRORS` e il messaggio `member_overlap` di `common/errors.py`.
- Il blocco della riga del socio in `create_booking()` resta: tiene in fila le richieste dello stesso socio e rende esatto il limite di 3 prenotazioni attive (REQ-BOOK-05, REQ-NFR-01). Il blocco della riga del campo resta anche lui; si aggiorna solo il commento, che parlava dei blocchi dei campi.

### 3.8 Cosa **non** si tocca in questo pezzo
La pagina "Cambia password" (fino al pezzo 5), le notifiche interne e `send_card_reminders` (pezzo 2), gli stati della prenotazione e l'offerta (pezzo 7), strike, blocco e sblocco con i loro nomi (pezzo 10), gli autori salvati sulle righe (pezzo 7), il resto dell'informativa (pezzo 17).

## 4. Modello dati e migrazioni

Migrazioni nuove, aggiunte a quelle esistenti (A4); nessuna migrazione vecchia si modifica.

| App | Migrazione | Cosa fa | Dati del database di sviluppo |
| --- | --- | --- | --- |
| `courts` | `0003_remove_court_blocks_and_active` | Elimina `CourtBlock` e il campo `Court.is_active` | I 3 blocchi si perdono (voluto, D17). Nessun campo era disattivato, quindi nessuno cambia stato |
| `bookings` | `0004_remove_member_overlap` | Toglie il vincolo `booking_no_member_overlap` | Nessuna riga cambia |
| `accounts` | `0003_drop_audit_table` | Cancella la tabella `audit_actionlog` e le righe di `audit` in `django_migrations` (vedi P1) | Le 42 righe del registro si perdono (voluto, D8) |

Le prenotazioni già "Annullata dal sistema" restano come sono; le convertirà il pezzo 7 insieme agli altri stati.

## 5. File toccati

- **Cancellati:** `audit/` (tutta la cartella), `courts/services.py`, `courts/views.py`, `courts/urls.py`, `courts/forms.py`, `courts/templates/` (tutta la cartella), `courts/tests/test_services.py`, `courts/tests/test_pages.py`, `bookings/templates/bookings/staff/takings.html`.
- **Modificati (codice):** `config/settings.py`, `config/urls.py`, `courts/models.py`, `bookings/models.py`, `bookings/services/booking.py`, `cancellation.py`, `outcomes.py`, `payments.py`, `sanctions.py`, `bookings/calendar.py`, `bookings/views.py`, `bookings/urls.py`, `accounts/services.py`, `accounts/views.py`, `accounts/privacy.py`, `accounts/management/commands/purge_old_data.py`, `common/errors.py`, `notifications/texts.py`.
- **Modificati (pagine e stile):** `templates/base.html`, `templates/privacy.html`, `bookings/templates/bookings/_calendar.html`, `accounts/templates/accounts/staff/user_detail.html`, `user_list.html`, `static/css/site.css`.
- **Nuove migrazioni:** le 3 della sezione 4.
- **Traduzioni:** `locale/en/LC_MESSAGES/django.po` (voci tolte e testi cambiati), poi `compilemessages`.
- **Documenti:** `docs/specifiche-tecniche.md` (moduli, modello dati, servizi, errori, pagine), `CLAUDE.md` (stato e regole su `log_action()`, `cancel_by_system()`, registro azioni), `docs/handoff.md`, `docs/decisioni.md` (risposte P1–P7), questo piano (note e verifiche).

## 6. Test

Partenza: **403**. Arrivo previsto: **348** (55 tolti; i 4 riscritti sostituiscono quelli vecchi, quindi non cambiano il conto). Commenti e docstring dei test toccati che citano regole tolte si aggiornano.

### 6.1 Test da scrivere (o riscrivere) prima del codice
Devono **fallire** prima della modifica e passare dopo.

| Test nuovo | Al posto di | Cosa prova |
| --- | --- | --- |
| `bookings/tests/test_constraints.py`: `test_req_book_06_same_member_both_tennis_courts_in_db` | `test_rf44_same_member_other_court_rejected_in_db` | Lo stesso socio ha due prenotazioni sovrapposte su `tennis_1` e `tennis_2` |
| `bookings/tests/test_create_booking.py`: `test_req_book_06_member_books_both_tennis_courts_same_time` | `test_rf44_service_reports_member_overlap` | Con il servizio, il socio prenota i due campi da tennis alla stessa ora; ognuno conta come una prenotazione attiva |
| `bookings/tests/test_concurrency.py`: `test_req_book_06_same_member_two_courts_together` | `test_rnf04_same_member_two_courts_same_time` | Due richieste simultanee dello stesso socio su due campi: riescono entrambe |
| `bookings/tests/test_sanctions.py`: `test_req_pen_04_second_strike_blocks_without_cancelling` | `test_rf28_second_strike_blocks_and_cancels_future_bookings` | Al 2° strike l'account è bloccato; le prenotazioni future (anche pagate) restano "Prenotata"/"Pagata", nessun rimborso dovuto; il socio non può prenotarne altre |

Si ritoccano prima del codice anche i test che oggi si aspettano l'annullamento al 2° strike (sezione 6.3, segnati con ★).

### 6.2 Test tolti: 55

| File | N. | Test |
| --- | --- | --- |
| `audit/tests/test_log.py` | 1 | `test_rnf07_log_action_records_actor_object_values_and_time` |
| `courts/tests/test_pages.py` | 12 | tutto il file (pagina "Prezzi e blocchi": accesso, prezzi, prezzo positivo, etichette del blocco in italiano e inglese, creazione, messaggio, blocco nel passato, fine prima dell'inizio, elenco, rimozione) |
| `courts/tests/test_services.py` | 8 | tutto il file (`set_price` e 7 test di `block_court`/`remove_block`) |
| `courts/tests/test_models.py` | 1 | `test_rf14_block_end_after_start_in_db` |
| `accounts/tests/test_admin_users.py` | 10 | `test_rf40_admin_deactivates_member`, `test_rf40_deactivation_cancels_future_bookings`, `test_rf40_admin_reactivates_member`, `test_rf40_deactivated_member_still_listed`; classe `ActionLogTests` intera (6: `create_logged`, `update_logged_with_before_and_after`, `deactivate_and_reactivate_logged`, `password_never_logged`, `action_and_log_in_same_transaction`, `no_log_for_own_password_and_language`) |
| `accounts/tests/test_login.py` | 2 | `test_rf40_deactivated_cannot_log_in`, `test_rf40_deactivation_ends_open_session` |
| `accounts/tests/test_privacy.py` | 1 | `test_rnf06_action_log_kept_24_months` |
| `bookings/tests/test_admin_pages.py` | 5 | `TakingsPageTests`: `test_admin11_takings_page_today`, `test_rf56_takings_day_navigation_in_one_row`, `test_admin11_takings_page_other_day_and_bad_date`, `test_admin11_takings_page_first_and_last_date_fall_back_to_today`, `test_rnf02_takings_page_in_english` |
| `bookings/tests/test_admin_panel.py` | 2 | `test_rf56_daily_takings_totals`, `test_rnf03_daily_takings_use_italian_date` |
| `bookings/tests/test_cancellation.py` | 3 | `test_rnf07_admin_cancellation_logged`, `test_rnf07_member_cancellation_not_logged`, `test_rnf07_late_cancellation_logs_charge_and_strike` |
| `bookings/tests/test_concurrency.py` | 1 | `test_rnf04_block_and_booking_together` |
| `bookings/tests/test_create_booking.py` | 5 | `test_rf14_blocked_court_rejected`, `test_rf14_inactive_court_not_bookable`; classe `ActionLogTests` (3) |
| `bookings/tests/test_outcomes.py` | 1 | `test_rnf07_outcomes_logged` |
| `bookings/tests/test_pages.py` | 1 | `test_rf14_calendar_shows_blocked` |
| `notifications/tests/test_events.py` | 2 | `test_rf14_court_block_notifies_each_member`, `test_rf40_deactivation_notifies_cancelled_bookings` |

### 6.3 Test ritoccati (restano, cambia solo la parte che toccava una funzione tolta)

- **Tolte solo le righe sul registro:** `test_admin8_settle_from_money_page`, `test_rnf04_two_cancellations_together_one_wins`, `test_rf54_settlement_whole_amount_removes_strike`, `test_rf48_refund_registered_once`, `test_rf52_manual_strike_removal_does_not_unblock`.
- **Registro sostituito dalla notifica di blocco** (che prova lo stesso "una volta sola"): `test_rf28_strike_on_blocked_account_only_recorded`.
- ★ **Le prenotazioni future restano** dopo il 2° strike: `test_rnf04_two_strikes_together_block_once`, `test_rf28_late_cancellation_strike_can_block`, `test_rf29_unblock_clears_strikes_keeps_debt` (via anche la riga sul registro), `test_rf28_block_notifies_member_and_admin` (nessuna notifica "annullata dal sistema"; il testo del blocco non parla più di prenotazioni annullate).
- **Annullamento del sistema tolto dall'esempio:** `test_rf48_refund_due_after_every_cancellation_without_charge` (restano socio e admin).
- **Disattivazione tolta dall'esempio:** `test_rf26_all_open_debts_across_members` (via il socio disattivato), `test_rf01_member_gets_403_on_admin_pages` (prova un'azione che esiste ancora invece di `deactivate`).
- **Campo attivo:** `test_rf03_courts_created_by_migration` (via la riga su `is_active`).
- **Menu:** `test_layout_admin_menu_marks_current_page` (via "Incassi" e "Prezzi e blocchi"); `test_admin_panel_menu_links` passa da `TakingsPageTests` (che sparisce) a `MoneyPageTests` e non controlla più "Incassi".
- **Account reso anonimo** (vedi P2): `test_rf40_admin_cannot_book_for_inactive_member` e `test_rf40_admin_member_list_only_active_members` usano un socio reso anonimo invece di uno disattivato.
- **Restano uguali** i test che usano lo stato "Annullata dal sistema" inserendo righe a mano (P3): `test_rf19_cancelled_states_cannot_be_cancelled`, `test_rf07_cancelled_booking_frees_slot_in_db`, `test_rf20_cancelled_status_requires_cancelled_at_in_db`, `test_rf18_system_reason_only_for_system_cancelled_in_db`, `test_rf09_finished_and_cancelled_do_not_count`, `test_rf12_my_bookings_shows_only_own`, `test_rf20_member_history_shows_author_and_reason`, `test_rf21_outcome_only_from_booked`, `test_rf18_admin_reason_not_translated_system_reason_translated`.

Nomi: vedi P5 per quali test si rinominano in questo pezzo.

## 7. Verifiche da eseguire davvero

1. I 4 test della sezione 6.1 e quelli ★ falliscono prima del codice (e si riporta come).
2. Suite completa verde: `manage.py test --noinput`, con il numero dei test (atteso 348) e la spiegazione di ogni differenza.
3. `manage.py check` e `makemigrations --check --dry-run` senza problemi.
4. `manage.py migrate` sul database di sviluppo: le 3 migrazioni applicate; poi, in sola lettura, controllo che la tabella `audit_actionlog` non esista più e che le 4 prenotazioni "Annullata dal sistema" siano ancora lì.
5. Ricerca nel codice (fuori da `.venv`, `docs/` e dalle migrazioni vecchie): nessun risultato per `log_action`, `ActionLog`, `audit`, `CourtBlock`, `cancel_by_system`, `daily_takings`, `staff_takings`, `staff_courts`, `set_price`, `deactivate`, `member_overlap`, `court_blocked` (tranne la scelta `SystemReason.COURT_BLOCKED` che resta per P3).
6. Traduzioni: `makemessages`, voci nuove tradotte, nessuna voce vuota o "fuzzy", `compilemessages`.
7. Prova nel browser con Claude in Chrome (le pagine cambiano): menu dell'admin senza "Incassi" e "Prezzi e blocchi"; `/staff/courts/` e `/staff/takings/` danno 404; scheda di un socio senza disattivazione; calendario senza "Bloccato" nella legenda; prenotazione dei due campi da tennis alla stessa ora con lo stesso socio; informativa senza il registro.
8. Conteggio dei REQ con un test (`piani/13-adattamento.md`, sezione 4): REQ-BOOK-06 e REQ-PEN-04 compaiono nei nomi dei test.

## 8. Fuori da questo pezzo

Tutto quello della sezione 3.8. Se durante il lavoro emerge una regola non scritta, ci si ferma e si chiede.

## 9. Commit proposti

Dopo l'approvazione, sullo stesso branch; ogni commit lascia la suite verde.
1. `docs(adattamento): aggiunge il piano del pezzo 1 (pulizia)` – questo file.
2. `chore(audit): toglie il registro azioni dell'admin` – app, chiamate, funzioni di "fotografia" dei dati, pulizia dei dati vecchi, informativa, migrazione `accounts.0003`, test.
3. `feat(prenotazioni): consente allo stesso socio due campi nello stesso orario` – vincolo, errore, migrazione `bookings.0004`, test REQ-BOOK-06.
4. `feat(strike): il secondo strike blocca senza annullare le prenotazioni` – chiamata a `cancel_by_system()` tolta da `sanctions.py`, testo della notifica, test REQ-PEN-04.
5. `chore(campi): toglie blocchi, campo attivo e pagina dei prezzi` – app `courts` ridotta ai modelli, calendario, migrazione `courts.0003`, test.
6. `chore(account): toglie disattivazione e riattivazione` – servizi, pagina, messaggi, test; `cancel_by_system()` perde qui l'ultima chiamata e si toglie.
7. `chore(admin): toglie la pagina degli incassi del giorno` – servizio, pagina, menu, test.
8. `docs(adattamento): aggiorna specifiche, CLAUDE.md e handoff dopo la pulizia`.

Le traduzioni si aggiornano nel commit che cambia i testi. Commit, push e PR solo su tua richiesta.

## 10. Decisioni da prendere

Per ognuna c'è l'opzione consigliata. Nessuna è "grossa" come A3 e A4: basta "come consigliato" se vanno bene.

**P1 – Come togliere l'app `audit` e la sua tabella.** Django non cancella da solo la tabella di un'app tolta dal progetto.
- **a) (consigliata)** Togliere l'app in questo pezzo e aggiungere in `accounts` una migrazione che cancella la tabella `audit_actionlog` se c'è (e le righe di `audit` nell'elenco delle migrazioni applicate). Così ogni database (sviluppo, stack di produzione sul PC) si pulisce con il solito `migrate`. L'operazione non si può annullare con un `migrate` all'indietro (la migrazione all'indietro non fa niente).
- b) Due passi: in questo pezzo una migrazione di `audit` che elimina il modello, e l'app vuota resta fino a un pezzo successivo. Più "da manuale", ma lascia in giro un'app vuota.
- c) Togliere l'app e lasciare la tabella nei database, da cancellare a mano. Sconsigliata.

**P2 – Il campo `User.is_active`.** Senza la disattivazione, l'unico che lo mette a falso è la pulizia dei dati (account reso anonimo). Django lo usa per rifiutare l'accesso.
- **a) (consigliata)** Tenerlo come segno dell'account reso anonimo: restano i controlli che lo usano (accesso, elenco dei soci nella prenotazione dell'admin, errore `account_inactive` nel servizio, promemoria della tessera), perché impediscono azioni su un socio anonimo (REQ-PRIV-07). Il messaggio `account_inactive` diventa «L'account non è più attivo.» invece di «L'account è disattivato.». I due test che lo provano usano un socio reso anonimo. Il pezzo 17 (privacy) lo ripenserà con l'archiviazione.
- b) Togliere anche il campo e usare `anonymized_at` in quei controlli. Più modifiche adesso, che il pezzo 17 rifarà comunque.

**P3 – Stato "Annullata dal sistema".** Dopo questo pezzo nessuno lo crea più, ma nel database di sviluppo ci sono 4 prenotazioni in questo stato.
- **a) (consigliata)** Tenere stato, motivo fisso, vincolo e testo della notifica fino al pezzo 7, che converte tutti gli 8 stati vecchi in una volta sola con una migrazione di dati.
- b) Convertirle adesso (per esempio in "Cancellata dall'admin") e togliere lo stato. Il pezzo 7 dovrebbe comunque riconvertirle, quindi lavoro doppio.

**P4 – Informativa privacy.** Oggi dice che si tiene «il registro delle azioni dell'admin» per 24 mesi.
- **a) (consigliata)** Togliere le due frasi sul registro e aggiornare `PRIVACY_NOTICE_DATE` alla data del pezzo: l'informativa non deve dichiarare dati che non si raccolgono più. Il resto dell'informativa si rifà nel pezzo 17.
- b) Lasciarla com'è fino al pezzo 17.

**P5 – Nomi dei test (A12).** A12 dice che i test delle regole uguali si rinominano "quando si tocca il loro file". Questo pezzo tocca quasi tutti i file di test (soprattutto per togliere righe sul registro), quindi applicarlo alla lettera vorrebbe dire rinominare qui gran parte dei 348 test, molti dei quali descrivono regole che cambiano nei pezzi 4–10.
- **a) (consigliata)** In questo pezzo prendono il nome `test_req_...` solo i test scritti o riscritti per una regola REQ (sezione 6.1) e quelli ★ della sezione 6.3 che ora provano REQ-PEN-04. Gli altri `test_rfNN_...` si rinominano nel pezzo che riscrive la loro regola. A12 si chiarisce in `decisioni.md`: "si rinominano quando si tocca la **regola** che provano".
- b) Rinominare in questo pezzo tutti i test dei file toccati, cercando per ognuno il REQ corrispondente.

**P6 – Test che provano l'assenza delle funzioni tolte** (per esempio "`/staff/courts/` dà 404").
- **a) (consigliata)** Nessun test apposta: non c'è un REQ da citare (`CLAUDE.md` chiede l'ID nel nome) e l'assenza si controlla una volta con la ricerca nel codice e la prova nel browser (sezione 7, punti 5 e 7).
- b) Aggiungere un test per le pagine tolte (404) e uno per l'app `audit` non installata, con un nome senza REQ.

**P7 – Notifiche già salvate del blocco.** Il testo di una notifica si scrive quando la si legge (`notifications/texts.py`), quindi anche le notifiche di blocco già nel database mostreranno il testo nuovo, senza la frase sulle prenotazioni annullate.
- **a) (consigliata)** Accettarlo: le notifiche interne spariscono comunque nel pezzo 2 e il sito non è aperto ai soci.
- b) Un tipo di notifica nuovo per il blocco senza annullamento, lasciando il vecchio testo alle notifiche vecchie. Lavoro buttato dopo il pezzo 2.

## 11. Note dall'esecuzione

**Sessione del 14/12/2026 (interrotta dopo il commit 2 su richiesta dell'utente).**
- Partenza verificata: database "healthy", **403 test verdi** (28,7 s). PR #20 ancora aperta (`gh pr view 20`: OPEN).
- Commit 1 `a5f6d2d` (piano e documenti), commit 2 `3eb132d` (registro azioni).
- **Test prima del codice (sezione 7, punto 1), eseguiti davvero.** Scritti i 4 test della 6.1 e ritoccati i 4 ★ della 6.3; tutti e 8 falliscono prima del codice, per il motivo atteso:
  - `test_req_book_06_same_member_both_tennis_courts_in_db`: `IntegrityError` sul vincolo `booking_no_member_overlap`;
  - `test_req_book_06_member_books_both_tennis_courts_same_time`: `DomainError: member_overlap` sulla seconda prenotazione;
  - `test_req_book_06_same_member_two_courts_together`: una delle due richieste riceve `DomainError('member_overlap')`;
  - `test_req_pen_04_second_strike_blocks_without_cancelling`, `test_req_pen_04_two_strikes_together_block_once`, `test_req_pen_04_late_cancellation_strike_can_block`, `test_rf29_unblock_clears_strikes_keeps_debt`: `'system_cancelled' != 'booked'` sulla prenotazione futura;
  - `test_rf28_block_notifies_member_and_admin`: c'è una notifica `booking_system_cancelled` invece di nessuna.
- **Ordine pratico dei test.** Per lasciare verde la suite a ogni commit, i test della 6.1 e i ★ sono stati tolti di nuovo dopo averli visti fallire (copia in una patch della sessione, non nel progetto) e vanno **riscritti** prima del commit 3 (REQ-BOOK-06) e del commit 4 (REQ-PEN-04): si rivede il fallimento e poi si scrive il codice. Come erano scritti:
  - REQ-BOOK-06: nel test del database due `insert_booking` dello stesso socio su `tennis_1` e `tennis_2` alla stessa ora, poi 2 righe; nel test del servizio due `create_booking` alla stessa ora e `count_active_bookings(mario) == 2`; nel test di concorrenza entrambe le richieste restituiscono una `Booking` e ci sono 2 righe.
  - REQ-PEN-04: la prenotazione in corso e quella futura restano "Prenotata", quella futura pagata resta "Pagata", `refund_amount()` è `None`, il socio non può prenotare (`account_blocked`).
  - ★ `test_rnf04_two_strikes_together_block_once` → `test_req_pen_04_two_strikes_together_block_once` (la riga del registro, già tolta nel commit 2, diventa "1 notifica `ACCOUNT_BLOCKED`"; la futura resta "Prenotata"); `test_rf28_late_cancellation_strike_can_block` → `test_req_pen_04_late_cancellation_strike_can_block`; `test_rf29_unblock_clears_strikes_keeps_debt` e `test_rf28_block_notifies_member_and_admin` **tengono il nome** (provano lo sblocco, pezzo 10, e le notifiche interne, pezzo 2: applicazione di P5). Nell'ultimo: nessuna notifica `BOOKING_SYSTEM_CANCELLED`, la futura resta "Prenotata", il testo del blocco non contiene "annullat" (italiano) né "cancel" (inglese).
- **Commit 2, scelte fatte nel codice.**
  - `cancel_by_system()` perde il parametro `actor` (serviva solo al registro); le chiamate rimaste (blocco del campo, disattivazione, 2° strike) non lo passano più.
  - I servizi tengono il parametro `actor` anche dove ora non lo usano (`create_member`, `update_member`, `set_temporary_password`, `set_price`, `remove_block`): gli autori sulle righe sono del pezzo 7.
  - `test_rf28_strike_on_blocked_account_only_recorded`: la riga del registro è sostituita da "1 sola notifica `ACCOUNT_BLOCKED`" (sezione 6.3).
  - In `courts/tests/test_services.py` sono già tolti `test_rnf07_block_actions_logged` e le righe del registro di `test_rf05_admin_changes_price`; il resto del file si toglie nel commit 5. Il conto per file della 6.2 resta giusto alla fine (il test dei blocchi registrati è uno degli 8 di quel file).
  - Classe `NotificationAndLogTests` di `accounts/tests/test_privacy.py` rinominata `NotificationRetentionTests`.
  - Traduzioni: due voci dell'informativa ritradotte, voce del registro tolta (anche la copia obsoleta `#~`), nessuna voce vuota o "fuzzy". `makemessages` ha anche riavvolto a capo tre traduzioni inglesi esistenti, senza cambiarne il testo.
  - Restano nel database le righe di `django_content_type` e `auth_permission` dell'app `audit` (la migrazione toglie solo tabella e righe di `django_migrations`, come da P1): innocue; non si toccano senza una decisione.
- Suite dopo il commit 2: **387 test verdi** (403 − 16: `audit` 1, `ActionLogTests` degli account 6, privacy 1, cancellazioni 3, prenotazione 3, esiti 1, blocchi registrati 1); `check` e `makemigrations --check --dry-run` senza problemi. La migrazione `accounts.0003` **non è ancora applicata** al database di sviluppo (si fa nella sezione 7, punto 4).

**Sessione del 14/12/2026, sera (commit 3–7).**
- Partenza verificata: Docker Desktop era spento (avviato da Claude), database "healthy", **387 test verdi**. PR #20 ancora aperta (`gh pr view 20`: OPEN).
- **Commit 3 `bd18901` (REQ-BOOK-06).** I 3 test riscritti come descritto sopra falliscono prima del codice: `IntegrityError` sul vincolo `booking_no_member_overlap` (database e servizio, quest'ultimo con `DomainError: member_overlap`) e `DomainError('member_overlap')` nella prova di concorrenza. Dopo il codice un errore mio nel test del servizio: `count_active_bookings()` legge l'ora corrente, che non era fissata (0 invece di 2); corretto con `fixed_now(NOW)` come il resto del file. Tolti anche i riferimenti a RF-44 nei commenti di `bookings/models.py`, `config/settings.py` e `config/tests/test_settings.py`.
- **Commit 4 `64957b0` (REQ-PEN-04).** Il test REQ-PEN-04 e i 4 ★ falliscono prima del codice per il motivo atteso (`'system_cancelled' != BOOKED` in 4, notifica `booking_system_cancelled` presente nel quinto). `makemessages` ha proposto per il nuovo testo del blocco una traduzione "fuzzy" sbagliata (quella di "Account bloccato…"): riscritta.
- **Commit 5 `c5ccffb` (campi).** Oltre ai test della 6.2, ritoccato `test_rnf02_calendar_legend_in_english` (via "Blocked"), gemello inglese di `test_rf11_member_calendar_legend` della 6.3: fallito alla prima esecuzione, non era nell'elenco. Tolti anche gli stili `.datetime-pair` (usati solo dal widget della pagina dei blocchi). Il commento sul blocco delle righe in `create_booking()` ora dice che tiene in fila le richieste sullo stesso campo.
- **Commit 6 `60ee55b` (account).** Nell'elenco dei soci la colonna "Stato" resta, con il solo "Bloccato" (serve allo sblocco, pezzo 10; lo controlla `test_rf29_unblock_from_user_page`); tolti "Attivo/Disattivato" e lo stile attenuato delle righe non attive. Aggiornati i commenti su `is_active` in `accounts/models.py` e `accounts/forms.py` e la docstring di `all_open_debts()`. Traduzione del nuovo messaggio: «The account is no longer active.» (anche qui la proposta "fuzzy" era il vecchio testo).
- **Commit 7 `d239471` (incassi).** Come da piano; il test dei link del menu è passato a `MoneyPageTests`.
- **Traduzioni.** A ogni commit: `makemessages`, voci nuove tradotte, copie obsolete `#~` tolte, `msgfmt -c` senza errori, nessuna voce vuota o "fuzzy", `compilemessages`. Voci tradotte: 317 → 299 (commit 5) → 291 (commit 6) → 281 (commit 7).
- **Durata della suite.** Subito dopo l'avvio di Docker la suite ha impiegato 77–104 secondi; dal commit 5 in poi 33–45 secondi. Non indagato oltre: ambiente appena avviato.
- **Trovato e non toccato:** `README.md` descrive ancora le funzioni tolte (incassi, disattivazione, prezzi e blocchi, registro azioni, cartella `audit/`). Non è tra i file del piano (sezione 5): **da decidere con l'utente**.

## 12. Verifiche eseguite

Il 14/12/2026, sul PC, dopo il commit 7.

1. **Test prima del codice:** vedi sezione 11 (8 test nella prima sessione, rivisti fallire prima dei commit 3 e 4).
2. **Suite completa: 348 test verdi** (32,7 s), come previsto. Da 403: −16 nel commit 2 (sezione 11), −0 nei commit 3 e 4 (test riscritti al posto dei vecchi), −25 nel commit 5 (pagina dei campi 12, servizi dei campi 7 rimasti dopo il commit 2, vincolo del blocco 1, concorrenza 1, prenotazione 2, calendario 1, notifica del blocco 1), −7 nel commit 6 (scheda utente 4, login 2, notifica della disattivazione 1), −7 nel commit 7 (pagina degli incassi 5, servizio 2). Totale 55, come nella sezione 6.2.
3. `manage.py check`: nessun problema. `makemigrations --check --dry-run`: "No changes detected".
4. **Migrazioni sul database di sviluppo:** `migrate` ha applicato `accounts.0003_drop_audit_table`, `bookings.0004_remove_member_overlap`, `courts.0003_remove_court_blocks_and_active`; `showmigrations` senza migrazioni in sospeso. Lettura prima e dopo: tabella `audit_actionlog` (42 righe) → non esiste più, nessuna riga di `audit` in `django_migrations`; tabella `courts_courtblock` (3 blocchi) → non esiste più; colonna `courts_court.is_active` → tolta; vincoli di esclusione `booking_no_court_overlap` e `booking_no_member_overlap` → resta solo il primo. Prenotazioni uguali prima e dopo: 23, di cui 4 "Annullata dal sistema" (2 `account_blocked`, 2 `court_blocked`).
5. **Ricerca nel codice** (fuori da `.venv`, `docs/`, `.git`, `.impeccable` e dalle migrazioni vecchie): nessun risultato per `log_action`, `daily_takings`, `staff_takings`, `staff_courts`, `set_price`. Restano solo: le nuove migrazioni (`ActionLog`/`audit`, `CourtBlock`, `member_overlap` nei loro nomi), `CLAUDE.md` (si aggiorna nel commit 8), `README.md` (vedi sezione 11), `ASD-Richieste.md` e le istruzioni della skill Impeccable (`audit` con un altro significato), le scelte `SystemReason.ACCOUNT_DEACTIVATED` e `COURT_BLOCKED` con la loro traduzione e i test che le usano (tenute per P3), il commento generico di `.btn-danger` in `site.css`.
6. **Traduzioni:** vedi sezione 11.
7. **Prova nel browser:** *in sospeso*, l'estensione Claude in Chrome non era collegata. Fatti intanto, con il server di sviluppo e sessioni create con `force_login` (nessuna password cambiata), controlli via HTTP: `/staff/courts/` e `/staff/takings/` danno 404; menu dell'admin con Calendario, Da chiudere, Debiti e rimborsi, Utenti; legenda del calendario del socio con Libero, Occupato, La tua prenotazione, Passato; scheda e elenco dei soci senza "Attivo/Disattivato" né azioni di disattivazione; informativa senza "registro delle azioni".
8. **REQ con un test:** REQ-BOOK-06 (3 test) e REQ-PEN-04 (3 test) compaiono nei nomi dei test.
