# Piano 5 – Esiti, pagamenti, debiti e strike

09/12/2026 · approvato dall'utente con le proposte consigliate (scelta 1A e soluzione della scelta 2)

Quinto dei 7 pezzi di `specifiche-tecniche.md` (sezione 7). Alla fine di questo pezzo:
- l'admin segna l'esito di ogni prenotazione (Pagata, Offerta, No-show, Non pagata) e lo corregge;
- quando cancella nelle ultime 2 ore sceglie se addebitare l'importo e se dare uno strike;
- il sito tiene il conto di pagamenti, debiti, saldi e rimborsi;
- al secondo strike l'account si blocca, e lo sblocca solo l'admin;
- il tesserato vede nella sua area il proprio debito e gli strike.

Non ci sono ancora le notifiche (pezzo 6) né le pagine riassuntive dell'admin: lista "da chiudere", "Debiti e rimborsi" di tutti i tesserati, incassi del giorno (pezzo 7).

## 1. Prerequisiti

- Branch `feature/esiti-pagamenti`, creato da `develop` dopo il merge della PR #10.
- Database di sviluppo avviato (`docker compose up -d db`).
- Nessuna nuova dipendenza.

## 2. Requisiti coperti

| Requisito | Cosa si realizza qui | Cosa resta ai pezzi successivi |
| --- | --- | --- |
| RF-17 | Cancellazione dell'admin nelle ultime 2 ore: scelta di addebito e strike; una prenotazione pagata copre l'addebito | Notifica al tesserato: pezzo 6 |
| RF-21, RF-22, RF-23 | Esiti Pagata e Offerta, con il pagamento registrato | – |
| RF-24, RF-25, RF-49 | No-show e Non pagata solo dopo l'inizio, con addebito e strike | – |
| RF-50 | Correzione dell'esito: debito e strike si aggiornano, la correzione va nel registro | – |
| RF-51 | Una prenotazione pagata o offerta non usata resta com'è | – |
| RF-26, RF-54 | Debito calcolato dai movimenti; saldo per intero su una prenotazione | Elenco di tutti i debiti: pezzo 7 |
| RF-39 | Il saldo rimuove lo strike collegato e non sblocca | Notifica "strike rimosso": pezzo 6 |
| RF-48 | Rimborso da restituire, ricavato dai movimenti, e sua registrazione | Elenco di tutti i rimborsi: pezzo 7 |
| RF-27, RF-28 | Al secondo strike: account bloccato e prenotazioni non iniziate annullate con "account bloccato" | Avvisi del primo strike e del blocco: pezzo 6 |
| RF-29, RF-52 | Sblocco manuale (azzera gli strike, il debito resta); rimozione manuale di uno strike | Notifica di sblocco: pezzo 6 |
| RF-46 | Area personale: debito con dettaglio, strike attivi, scadenza della tessera | – |
| RF-53 | Debito del tesserato in evidenza nel dettaglio della prenotazione | – |
| RNF-04 | Due esiti simultanei sulla stessa prenotazione; due strike simultanei sullo stesso tesserato | – |
| RNF-07 | Ogni azione dell'admin su esiti, soldi, strike e blocchi va nel registro | – |

## 3. Scelte prese

Approvate dall'utente il 09/12/2026 con la proposta consigliata di ciascuna, e registrate in `decisioni.md`. Le scelte 1 e 2 riguardano il significato dei requisiti; le altre sono scelte tecniche o di pagina.

1. **Correzione dopo un saldo** (ipotesi aperta in `decisioni.md`). Esempio: una prenotazione segnata No-show, poi saldata (lo strike è già stato tolto), e infine l'admin si accorge che il tesserato era venuto e aveva pagato. Opzioni:
   - **A (consigliata).** Dopo un saldo l'esito si corregge solo tra No-show e Non pagata, cambiando solo il nome: debito saldato e strike restano come sono. Verso Pagata o Offerta il sito rifiuta, con il messaggio "Il debito di questa prenotazione è già stato saldato: l'esito si può correggere solo tra No-show e Non pagata." I soldi sono già stati incassati e contati negli incassi di quel giorno: cambiarli renderebbe falso un riepilogo già chiuso.
   - B. Correzione sempre possibile: il saldo si annulla e, se il nuovo esito è Pagata, diventa il pagamento. Più flessibile, ma cambia gli incassi di un giorno passato.
   - C. Dopo un saldo nessuna correzione.
2. **Prenotazione pagata, cancellata dall'admin nelle ultime 2 ore.** RF-17 e RF-48 distinguono due casi: con addebito il pagamento copre l'importo e non c'è rimborso; senza addebito si rimborsa. Le specifiche però dicono di non creare l'addebito quando la prenotazione è pagata, e senza addebito il sito non saprebbe distinguere i due casi: le mostrerebbe entrambe come "rimborso da restituire". Proposta: anche sulla prenotazione pagata si registra l'addebito, e il debito di una prenotazione diventa **addebito − pagamento − saldo**. Il risultato è quello dei requisiti: debito zero, nessun rimborso. Gli incassi del giorno non cambiano. Le specifiche (sezione 2, `Movement`, e sezione 3) vanno corrette di conseguenza.
3. **Effetti di ogni esito.** Tutti gli importi sono il prezzo salvato sulla prenotazione.
   - Pagata: un movimento `payment`.
   - Offerta: nessun movimento.
   - No-show e Non pagata: un `charge` e uno strike (tipo `no_show` o `unpaid`).
   - Cancellata dall'admin con addebito: un `charge`. Per un'offerta l'addebito non si può scegliere (decisione del 2026-12-09).
   - Cancellata dall'admin con strike: uno strike `late_cancellation`, anche per Pagata e Offerta.
4. **Come funziona la correzione.** Gli effetti dell'esito vecchio si annullano: il movimento si segna come annullato (`voided_at`), lo strike ancora attivo si segna come rimosso con causa `correction`. Poi si applicano gli effetti del nuovo esito. Unica eccezione: tra No-show e Non pagata l'addebito resta lo stesso, e lo strike si sostituisce solo se è ancora attivo. Così una correzione non fa ricomparire uno strike che l'admin aveva tolto a mano o con lo sblocco. Non si "corregge" verso lo stesso esito né si torna a Prenotata (`invalid_transition`).
5. **Secondo strike.** Dopo ogni nuovo strike (esito, correzione, cancellazione con strike): se il tesserato ha almeno 2 strike attivi e non è già bloccato, l'account si blocca. Nella stessa transazione:
   - le prenotazioni non ancora iniziate vengono annullate con `cancel_by_system` e il motivo "account bloccato"; quelle pagate diventano rimborsi da restituire;
   - nel registro va una riga `user_blocked`.
   Se è già bloccato, lo strike si registra e basta (RF-28).
6. **Saldo e rimborso.**
   - Saldo: solo su una prenotazione con debito aperto, per l'intero importo (RF-54). Toglie lo strike attivo di quella prenotazione con causa `settlement` (RF-39). Non sblocca l'account.
   - Rimborso: solo se è da restituire, per l'importo del pagamento (RF-48).
   - Se arriva un secondo invio (doppio clic, due schede aperte), il sito risponde con un messaggio, senza registrare due volte.
7. **Strike e sblocco.**
   - Rimozione manuale di uno strike attivo, con causa `manual` (RF-52).
   - Sblocco: l'account torna prenotabile, tutti gli strike attivi si rimuovono con causa `unblock`, il debito resta, le prenotazioni annullate non tornano (RF-29).
   - Rimuovere uno strike già rimosso, o sbloccare un account non bloccato, non fa niente, come la disattivazione del pezzo 2.
8. **Nuovi codici d'errore.**
   - `outcome_too_early` (già nelle specifiche): "No-show e Non pagata si possono segnare solo dopo l'inizio dello slot."
   - `outcome_settled`, se si sceglie 1A.
   - `no_debt_to_settle`: "Questa prenotazione non ha un debito da saldare."
   - `no_refund_due`: "Questa prenotazione non ha un rimborso da restituire."
9. **Pagina di dettaglio della prenotazione (admin).** Si aggiunge a quella del pezzo 4:
   - in alto, in evidenza, il debito aperto del tesserato, con il link alla sua pagina (RF-53);
   - i pulsanti degli esiti. Prima dell'inizio dello slot No-show e Non pagata sono disattivati, con la spiegazione;
   - per una prenotazione con esito, il modulo "Correggi esito" con l'elenco degli esiti ammessi;
   - i movimenti e lo strike della prenotazione;
   - i pulsanti "Registra saldo" e "Registra rimborso", quando servono;
   - nelle ultime 2 ore, due caselle nel modulo di cancellazione: "Addebita l'importo" (non per le offerte) e "Assegna uno strike", **non spuntate in partenza**. Una nota spiega che, su una prenotazione pagata, senza addebito si deve restituire l'importo.
   Nessuna finestra di conferma del browser: ogni azione si può correggere, e tutte finiscono nel registro.
10. **Pagina del tesserato (admin).** Si aggiunge:
    - "Bloccato" accanto allo stato;
    - il debito totale e le prenotazioni con debito aperto o rimborso da restituire, con link al dettaglio;
    - gli strike, attivi e rimossi (con data e causa), con "Rimuovi" su quelli attivi;
    - il pulsante "Sblocca account" quando serve.
    Nell'elenco utenti compare la scritta "Bloccato". Saldi e rimborsi si registrano dalla pagina della prenotazione, così ogni saldo resta legato a una sola prenotazione (RF-54).
11. **Area personale del tesserato (RF-46).** In "Il mio account" si aggiungono il debito aperto (totale e dettaglio per prenotazione: campo, data, importo), il numero di strike attivi e, se l'account è bloccato, l'avviso "Account bloccato: puoi accedere ma non prenotare. Contatta l'admin." La scadenza della tessera c'è già.
12. **Registro azioni (RNF-07).** Righe nuove:
    - `booking_outcome_set` e `booking_outcome_corrected`;
    - `settlement_registered` e `refund_registered`;
    - `strike_removed`, `user_blocked` e `user_unblocked`.
    Le righe portano i valori prima e dopo, compresi movimenti e strike creati o annullati. La riga `booking_cancelled` ora dice anche se c'è stato addebito o strike.
13. **Blocchi delle righe.** Sempre utente → prenotazione. Il blocco dell'utente fa passare uno alla volta anche due strike simultanei sullo stesso tesserato, quindi il blocco al secondo strike scatta una volta sola. Il database rifiuta comunque due movimenti validi dello stesso tipo sulla stessa prenotazione, e due strike attivi sulla stessa prenotazione.
14. **Notifiche.** Nessuna in questo pezzo, come nei pezzi 3 e 4. Il pezzo 6 le aggiunge in questi servizi: primo strike, account bloccato (tesserato e admin), sblocco, debito aperto, strike rimosso dopo il saldo.

## 4. Modello dati

Una migrazione in `bookings`:

| Modifica | Note |
| --- | --- |
| `Booking.outcome_by`, `Booking.outcome_at` | Chi ha impostato l'ultimo esito e quando |
| `Strike` | `member`, `booking`, `kind` (`no_show`, `unpaid`, `late_cancellation`), `created_at`, `removed_at`, `removal_cause` (`settlement`, `manual`, `correction`, `unblock`) |
| Vincoli di `Strike` | Al massimo uno strike attivo per prenotazione; `removed_at` e `removal_cause` presenti insieme o assenti insieme |
| `Movement` | `member`, `booking`, `kind` (`payment`, `charge`, `settlement`, `refund`), `amount`, `created_at`, `created_by`, `voided_at` |
| Vincoli di `Movement` | `amount > 0`; al massimo un movimento valido per (`booking`, `kind`) |

## 5. Servizi e pagine

### Servizi

| File | Funzioni |
| --- | --- |
| `bookings/services/outcomes.py` | `set_outcome(actor, booking, status)` da Prenotata; `correct_outcome(actor, booking, status)` tra gli esiti (scelte 3, 4, 1); `allowed_outcomes(booking)` per le pagine |
| `bookings/services/payments.py` | `booking_debt`, `member_debt`, `open_debts(member)`, `refund_due(booking)`, `refunds_due(member)`; `register_settlement(actor, booking)`, `register_refund(actor, booking)` |
| `bookings/services/sanctions.py` | `add_strike` (con il controllo del secondo strike), `remove_strike(actor, strike)`, `unblock_member(actor, member)`, `active_strikes(member)` |
| `bookings/services/cancellation.py` | `cancel_booking(actor, booking, reason="", charge=False, strike=False)`: le due scelte valgono solo per l'admin e solo quando la prenotazione diventa `admin_cancelled`; altrimenti è un errore di programmazione (`ValueError`) |

### Pagine

| Indirizzo | Chi | In più rispetto a oggi |
| --- | --- | --- |
| `/staff/bookings/<id>/` | admin | Debito in evidenza, esiti, correzione, movimenti, strike, saldo, rimborso, scelte di addebito e strike (scelta 9) |
| `/staff/users/<id>/` | admin | Bloccato, debito, rimborsi, strike con "Rimuovi", "Sblocca account" (scelta 10) |
| `/staff/users/` | admin | "Bloccato" nell'elenco |
| `/account/` | tesserato | Debito con dettaglio, strike attivi, avviso di blocco (scelta 11) |

## 6. Passi e comandi (PowerShell)

**Passo 1 – Modello.** Prima i test dei vincoli, da vedere fallire; poi modelli, vincoli, migrazione, aiuti dei test.
```powershell
.\.venv\Scripts\python.exe manage.py makemigrations bookings
.\.venv\Scripts\python.exe manage.py test bookings --noinput
```

**Passo 2 – Strike e soldi.** Prima i test, poi `payments.py` e `sanctions.py`: debito, rimborso da restituire, saldo, rimborso, strike, secondo strike, rimozione, sblocco.

**Passo 3 – Esiti.** Prima i test, poi `outcomes.py`: esiti, RF-49, correzioni, scelta 1, registro.

**Passo 4 – Cancellazione con addebito e strike.** Prima i test, poi le due scelte in `cancel_booking`.

**Passo 5 – Concorrenza.** Due esiti simultanei sulla stessa prenotazione; due strike simultanei sullo stesso tesserato con uno strike già attivo (blocco una sola volta). Controprova togliendo per un momento il blocco della riga dell'utente.

**Passo 6 – Pagine.** Prima i test delle pagine, **eseguiti e visti fallire** prima delle view (nel pezzo 4 era saltato); poi view, moduli e template.

**Passo 7 – Traduzioni.** `makemessages`, traduzione a mano (riscrivendo le voci "fuzzy"), `compilemessages`.

**Passo 8 – Verifiche.** Test, `check`, `makemigrations --check --dry-run`, `migrate` sul database di sviluppo, prova nel browser con Claude in Chrome:
- l'admin segna Pagata una prenotazione futura; il tesserato la cancella; nel dettaglio compare il rimborso da restituire e l'admin lo registra;
- No-show prima dell'inizio: pulsante disattivato; dopo l'inizio: debito e strike; il tesserato li vede nella sua area;
- secondo strike: account bloccato, prenotazioni future annullate con "account bloccato", il tesserato non può prenotare;
- saldo: debito a zero, strike rimosso, account ancora bloccato; sblocco dalla pagina del tesserato;
- correzione No-show → Pagata prima del saldo; con la scelta 1A, rifiuto dopo un saldo;
- cancellazione nelle ultime 2 ore con addebito e strike; registro azioni con le righe nuove; pagine anche in inglese.

**Passo 9 – Documenti.** `decisioni.md` (scelte approvate, chiusura dell'ipotesi aperta), specifiche (sezioni 2 e 3, tabella "Errori"), `CLAUDE.md`, `handoff.md`, questo piano (note ed esiti).

## 7. Test da scrivere prima del codice

| File | Test | Cosa verifica |
| --- | --- | --- |
| `bookings/tests/test_constraints.py` | `test_rf39_one_active_strike_per_booking_in_db` | Secondo strike attivo sulla stessa prenotazione rifiutato; uno rimosso più uno attivo ammessi |
| | `test_rf54_one_valid_movement_per_kind_in_db` | Due `settlement` validi rifiutati; uno annullato più uno valido ammessi; importo zero rifiutato |
| `bookings/tests/test_payments.py` | `test_rf26_debt_is_charges_minus_payments_and_settlements` | Debito di prenotazione e tesserato, solo movimenti validi |
| | `test_rf54_settlement_whole_amount_removes_strike` | Saldo per intero, strike rimosso con causa `settlement`, account ancora bloccato (RF-39) |
| | `test_rf54_settlement_refused_without_debt` | `no_debt_to_settle`, anche al secondo invio |
| | `test_rf48_refund_due_and_registered` | Pagata e poi cancellata dal tesserato, dall'admin, dal sistema: rimborso da restituire; registrato una volta; poi `no_refund_due` |
| `bookings/tests/test_sanctions.py` | `test_rf27_first_strike_does_not_block` | Un solo strike: account non bloccato, può prenotare |
| | `test_rf28_second_strike_blocks_and_cancels_future_bookings` | Bloccato; future annullate con `account_blocked`; già iniziate intatte; riga `user_blocked` |
| | `test_rf28_strike_on_blocked_account_only_recorded` | Terzo strike registrato, nessun nuovo blocco nel registro |
| | `test_rf52_manual_strike_removal_does_not_unblock` | Causa `manual`, account ancora bloccato |
| | `test_rf29_unblock_clears_strikes_keeps_debt` | Strike rimossi con causa `unblock`, debito invariato, può prenotare |
| `bookings/tests/test_outcomes.py` | `test_rf22_paid_records_payment` | Stato, `outcome_by` e `outcome_at`, movimento `payment` |
| | `test_rf23_offered_no_movement` | Nessun movimento |
| | `test_rf49_no_show_and_unpaid_only_after_start` | Prima dell'inizio `outcome_too_early`; all'inizio esatto ammessi; Pagata e Offerta sempre |
| | `test_rf24_rf25_charge_and_strike` | Addebito del prezzo salvato e strike del tipo giusto |
| | `test_rf21_outcome_only_from_booked` | Da stati cancellati: `invalid_transition` |
| | `test_rf50_correction_updates_debt_and_strike` | No-show → Pagata: addebito annullato, strike rimosso (`correction`), pagamento creato; Pagata → Non pagata: il contrario |
| | `test_rf50_correction_between_no_show_and_unpaid_keeps_charge` | Stesso addebito; strike sostituito solo se attivo |
| | `test_rf50_correction_can_cause_second_strike` | Correzione che porta a 2 strike: blocco |
| | `test_rf50_correction_does_not_unblock` | Correzione che toglie lo strike del blocco: resta bloccato |
| | `test_rf50_correction_after_settlement` | Scelta 1 (con 1A: verso Pagata `outcome_settled`, verso Non pagata ammessa) |
| | `test_rf51_paid_or_offered_stays_after_start` | Pagata e Offerta non diventano No-show senza correzione esplicita |
| | `test_rnf07_outcomes_logged` | Righe con prima/dopo, ore italiane |
| `bookings/tests/test_cancellation.py` | `test_rf17_admin_charge_and_strike_choices` | Prenotata: addebito e/o strike come scelto; Offerta: addebito non ammesso, strike sì |
| | `test_rf17_paid_with_charge_no_debt_no_refund` | Debito zero, nessun rimborso (scelta 2) |
| | `test_rf48_paid_without_charge_refund_due` | Rimborso da restituire |
| | `test_rf17_choices_refused_outside_last_two_hours` | Con 2 ore o più, o per il tesserato: errore di programmazione |
| | `test_rf28_late_cancellation_strike_can_block` | Strike alla cancellazione come secondo strike: blocco |
| `bookings/tests/test_concurrency.py` | `test_rnf04_two_outcomes_together_one_wins` | Due esiti simultanei: uno riesce, l'altro `invalid_transition`; un solo movimento |
| | `test_rnf04_two_strikes_together_block_once` | Esiti simultanei su due prenotazioni dello stesso tesserato: 2 strike, un solo `user_blocked` |
| `bookings/tests/test_pages.py` | `test_rf53_detail_shows_member_debt` | Debito in evidenza |
| | `test_rf49_outcome_buttons_on_detail` | Pulsanti; No-show disattivato con spiegazione prima dell'inizio, in italiano e inglese |
| | `test_rf50_correct_outcome_from_detail` | Modulo di correzione, esito cambiato |
| | `test_rf54_settlement_and_refund_from_detail` | Pulsanti e messaggi; al secondo invio il messaggio d'errore |
| | `test_rf17_cancel_with_choices_from_detail` | Caselle solo nelle ultime 2 ore; "Addebita" assente per le offerte |
| | `test_rf01_member_cannot_post_outcomes` | 403 |
| `accounts/tests/test_admin_users.py` | `test_rf52_remove_strike_from_user_page` | Strike, "Rimuovi", causa `manual` |
| | `test_rf29_unblock_from_user_page` | "Bloccato" nell'elenco e nella pagina; "Sblocca account" |
| `accounts/tests/test_account.py` | `test_rf46_member_area_shows_debt_and_strikes` | Debito con dettaglio, strike attivi, avviso di blocco |

## 8. Verifiche da eseguire davvero

| Verifica | Comando | Risultato atteso |
| --- | --- | --- |
| Test rossi prima del codice | `manage.py test --noinput` (a ogni passo, anche per le pagine) | Falliscono i test nuovi, per i motivi attesi |
| Controprova di concorrenza | Test di concorrenza senza il blocco della riga dell'utente | Il test fallisce almeno qualche volta |
| Test verdi | `manage.py test --noinput` | Tutti superati, con il numero dei test |
| Configurazione | `manage.py check` | "System check identified no issues" |
| Migrazioni | `makemigrations --check --dry-run` | "No changes detected" |
| Migrazioni sul database di sviluppo | `manage.py migrate` | Migrazione applicata senza errori |
| Traduzioni | `compilemessages` | Nessun errore; nessuna voce vuota o "fuzzy" |
| Prova nel browser | Passo 8 | Annotata come eseguita, con l'esito |
| CI | Esito sulla PR | Verde |

## 9. Fuori da questo pezzo

- Notifiche (primo strike, blocco, sblocco, debito aperto, strike rimosso): pezzo 6.
- Lista "da chiudere" con contatore, pagina "Debiti e rimborsi" di tutti i tesserati, incassi del giorno (RF-56): pezzo 7. I calcoli che serviranno (debito, rimborsi da restituire) nascono qui in `payments.py`.
- Le osservazioni 2 e 3 della prova nel browser del pezzo 3.

## 10. Commit proposti

1. `docs(piani): aggiunge il piano di esiti, pagamenti e strike`
2. `feat(prenotazioni): aggiunge strike e movimenti di denaro`
3. `feat(prenotazioni): aggiunge debiti, saldi, rimborsi, strike e sblocco`
4. `feat(prenotazioni): aggiunge esiti e correzione degli esiti`
5. `feat(prenotazioni): aggiunge addebito e strike alla cancellazione dell'admin`
6. `test(prenotazioni): aggiunge le prove di esiti e strike simultanei`
7. `feat(prenotazioni): aggiunge le pagine di esiti, debiti e strike`
8. `docs: aggiorna decisioni, specifiche e passaggio di consegne del pezzo 5`

I commit 3 e 4 sono diventati uno solo (`feat(prenotazioni): aggiunge esiti, debiti, saldi, rimborsi, strike e sblocco`): i test di debiti e strike usano gli esiti per preparare i dati, quindi i due passi sono stati fatti insieme.

## 11. Note dall'esecuzione

- **Vincolo in più.** `outcome_by` e `outcome_at` presenti insieme o assenti insieme, come per gli strike (`removed_at` e `removal_cause`). Non cambia nessuna regola: impedisce solo dati a metà.
- **Registro azioni senza modifiche.** Lo strike si crea insieme all'esito; il controllo del secondo strike (`block_if_second_strike`) viene dopo la riga dell'esito nel registro. Così le righe sono in ordine (esito, poi `user_blocked`, poi gli annullamenti) e nessuna riga viene riscritta.
- **Fotografie nel registro.** Le righe di esiti, saldi, rimborsi e cancellazioni dell'admin portano anche movimenti e strike della prenotazione. Nella fotografia del tesserato ora c'è anche `is_blocked`.
- **Pagina di dettaglio.** Ogni modulo dice quale azione fa (`action`: `cancel`, `outcome`, `correct`, `settle`, `refund`). Una richiesta senza azione, o con un esito che non esiste, riceve "richiesta non valida" (400): le pagine non la mandano mai. I test della cancellazione del pezzo 4 ora mandano `action=cancel`. Le caselle di addebito e strike arrivate dove non valgono (pagina vecchia, richiesta fatta a mano) vengono ignorate.
- **Dopo il saldo.** Il modulo "Correggi esito" propone solo gli esiti ammessi: dopo un saldo solo No-show o Non pagata. Il rifiuto `outcome_settled` resta nel servizio, per una pagina vecchia.
- **Test rossi.** Passi 1, 4 e 6 (modello, cancellazione con scelte, pagine): test eseguiti e visti fallire prima del codice, per i motivi attesi. Passi 2 e 3 (servizi di soldi, strike ed esiti): i test sono stati scritti prima, ma eseguiti la prima volta dopo il codice; al primo giro due test sbagliati (copie delle prenotazioni non rilette dopo il cambio), corretti.
- **Errore di ambiente.** Una sostituzione fatta con `Get-Content`/`Set-Content` di PowerShell ha rovinato le lettere accentate di un file di test; il file è stato ripristinato da Git prima di qualsiasi commit. Regola aggiunta in `CLAUDE.md`.
- **Dati di prova.** Per la prova nel browser sono state inserite 5 prenotazioni nel database di sviluppo con uno script (due già finite stamattina, per poter segnare No-show e Non pagata).

## 12. Verifiche eseguite

09/12/2026, sul PC.

| Verifica | Esito |
| --- | --- |
| Test rossi prima del codice | Eseguita per i passi 1, 4 e 6: passo 1 `ImportError` (`Movement` mancante); passo 4 `TypeError` (`charge` sconosciuto); passo 6: 17 fallimenti (testi e pulsanti mancanti) e 1 errore di un test, corretto. Passi 2–3: vedi sezione 11 |
| Controprova di concorrenza | Eseguita: senza i blocchi delle righe il test dei due esiti fallisce 3 volte su 5 (`2 != 1`), quello dei due strike 4 volte su 5 (account non bloccato); con i blocchi passano 5 volte su 5 |
| Test verdi | Eseguita: 284 test superati (277 secondi). Il primo giro completo aveva 1 fallimento dovuto al test: cambiava la lingua salvando una copia vecchia del tesserato, che toglieva il blocco. Corretto, poi rieseguita tutta la suite |
| `manage.py check` | Eseguita: "System check identified no issues (0 silenced)." |
| `makemigrations --check --dry-run` | Eseguita: "No changes detected" |
| Migrazioni sul database di sviluppo | Eseguita: `bookings.0003_strikes_and_movements` applicata senza errori |
| Traduzioni | Eseguita: 57 testi tradotti, di cui 19 proposte "fuzzy" riscritte; nessuna voce vuota né "fuzzy"; `compilemessages` senza errori |
| Prova nel browser | Eseguita da Claude con Claude in Chrome (vedi sotto) |
| CI | Vedi la PR |

### Prova nel browser (09/12/2026, verso le 16:00)

| Controllo | Esito |
| --- | --- |
| Pagata e rimborso | L'admin segna Pagata Tennis 1 dell'11/12 di T002 (movimento "pagamento € 20,00"); T002 la cancella; il dettaglio mostra "Rimborso da restituire: € 20,00"; "Registra rimborso" → "Rimborso registrato.", pulsante sparito |
| No-show prima e dopo l'inizio | Su una prenotazione futura No-show e Non pagata sono grigi, con la spiegazione; su Tennis 2 delle 8:00 di oggi No-show → addebito € 20,00, strike attivo, "Debito aperto del tesserato: € 20,00" in evidenza |
| Area personale | T002 vede "Strike attivi: 1", "Debito aperto: € 20,00" con il dettaglio |
| Secondo strike | Non pagata su Bocce delle 10:00 → T002 "Bloccato" (elenco utenti e dettaglio), Pallacanestro del 12/12 "Annullata dal sistema: account bloccato" |
| Saldo | Su Tennis 2: "Saldo registrato.", strike "rimosso (saldo del debito)", debito del tesserato da € 30,00 a € 10,00, account ancora bloccato; la correzione propone solo "Non pagata" (scelta 1A) |
| Sblocco | Dalla pagina di T002: "Account sbloccato.", strike rimasto rimosso con "sblocco dell'account", debito € 10,00 invariato |
| Cancellazione nelle ultime 2 ore | Calcio delle 17:00 di T001: nota "Cancellata dall'admin", caselle "Addebita l'importo" e "Assegna uno strike"; con motivo e tutte e due: addebito € 60,00, strike "cancellazione nelle ultime 2 ore" |
| Inglese | T001 in inglese: "Active strikes: 1", "Open debt: € 60.00", "Cancelled by the admin"; poi lingua rimessa in italiano |
| Registro azioni | Righe `booking_outcome_set` (3), `refund_registered`, `user_blocked`, `booking_system_cancelled`, `settlement_registered`, `user_unblocked`, `booking_cancelled`, con ore italiane; nessuna riga per la cancellazione del tesserato |

Osservazione: nel modulo di cancellazione la casella sta sopra la sua etichetta invece che accanto, per lo stile provvisorio delle etichette (`label` a tutta riga). Da sistemare con l'abbellimento del sito.
