# Piano 9 – Privacy (RNF-06)

12/12/2026 · approvato dall'utente con le proposte consigliate

Chiude l'unica ipotesi aperta di `decisioni.md`. Alla fine di questo lavoro:
- c'è una pagina pubblica con l'informativa privacy, in italiano e inglese, raggiungibile da ogni pagina;
- i dati vecchi si cancellano da soli secondo tempi stabiliti, e i tesserati usciti da tempo diventano anonimi;
- la guida della messa online chiede i dati del titolare e un server nell'Unione Europea.

Glossario minimo:
- **Titolare del trattamento**: chi decide perché e come si usano i dati (qui il circolo). L'informativa deve dire chi è e come contattarlo.
- **Informativa**: il testo che spiega quali dati si raccolgono, perché, per quanto tempo e quali diritti ha la persona (GDPR, articolo 13).
- **Rendere anonimo**: togliere da un account i dati che permettono di riconoscere la persona, lasciando la riga nel database.

Avvertenza: il testo dell'informativa segue lo schema dell'articolo 13 del GDPR ma non è una consulenza legale. Il titolare lo fa rileggere prima di aprire il sito.

## 1. Prerequisiti

- Branch `feature/privacy`, creato da `feature/abbellimento` perché la PR #17 non era ancora unita: va unito dopo di lei.
- Database di sviluppo avviato. Nessuna nuova dipendenza.

## 2. Requisiti coperti

| Requisito | Cosa si fa qui |
| --- | --- |
| RNF-06 | Informativa, dati minimi (verificati: nessun indirizzo IP, solo cookie tecnici), tempi di conservazione |
| RF-40 | L'account non si cancella mai: dopo i tempi stabiliti diventa anonimo |
| RF-20, RF-26, RF-48 | Lo storico resta finché serve: mai cancellato con debito aperto, strike attivo o rimborso da restituire |
| RNF-02 | Informativa e testi nuovi tradotti in inglese |

## 3. Scelte prese

Proposte da Claude, accettate dall'utente il 12/12/2026 ("si va bene quello che hai scelto").

1. **Pagina dell'informativa** `/privacy/`, aperta a tutti, link in fondo a ogni pagina (anche quella di login). Nome e contatto del titolare da `PRIVACY_OWNER` e `PRIVACY_CONTACT`: in produzione sono obbligatori (`compose.prod.yaml`), sul PC hanno un valore segnaposto.
2. **Tempi di conservazione:** tentativi di login 24 ore; sessioni scadute cancellate; notifiche 12 mesi; prenotazioni con pagamenti e strike 24 mesi dalla fine dello slot, ma mai con debito aperto, strike attivo o rimborso da restituire; registro azioni 24 mesi.
3. **Vecchi account:** 24 mesi dopo la scadenza della tessera, senza debito, rimborsi o strike attivi, il tesserato diventa anonimo: nome e cognome vuoti, email e telefono vuoti, codice tessera sostituito da `ANON` più il numero dell'account, account disattivato e password inutilizzabile. Si salva la data in `anonymized_at`. L'admin non è mai toccato.
4. **Comando `purge_old_data`**, lanciato dallo scheduler insieme ai promemoria (ogni ora); rilanciato non fa danni e stampa quante righe ha tolto.
5. **Server nell'Unione Europea**, nella lista "Prima di aprire il sito al pubblico" di `deploy.md`.

## 4. Modello dati

- `accounts.User.anonymized_at`: data e ora in cui l'account è stato reso anonimo (vuota per gli altri). Una migrazione.
- Le righe del registro azioni continuano a non essere mai modificate; si cancellano solo quando scade il tempo di conservazione.

## 5. File toccati

- `accounts/privacy.py`: i tempi di conservazione in un solo posto (usati dal comando e dall'informativa) e la funzione `purge_old_data()`, che restituisce quante righe ha tolto per tipo.
- `accounts/management/commands/purge_old_data.py`, `docker/scheduler.sh`.
- Pagina: vista e URL `privacy`, template `templates/privacy.html`, link in `templates/base.html`.
- `accounts/models.py` (campo), liste e dettaglio utenti (scritta "Account anonimo").
- `config/settings.py`, `.env.example`, `.env.prod.example`, `compose.prod.yaml`, `docs/deploy.md`.
- Traduzioni.

## 6. Test da scrivere prima del codice

- Ogni tipo di dato si cancella dopo il suo tempo e non prima (casi al limite).
- Una prenotazione vecchia con debito aperto, strike attivo o rimborso da restituire resta, con i suoi movimenti e strike.
- Un tesserato con tessera scaduta da più di 24 mesi diventa anonimo; con debito o strike attivo no; l'admin mai; un account già anonimo non cambia.
- Il comando rilanciato non toglie altro e stampa i conteggi.
- La pagina privacy si apre senza login, in italiano e in inglese, mostra titolare, contatto e tempi; ogni pagina ha il link.
- In produzione mancano titolare o contatto: la configurazione si ferma.

## 7. Verifiche da eseguire davvero

- Suite completa, `check`, `makemigrations --check`, `compilemessages`, nessuna traduzione vuota o "fuzzy".
- `purge_old_data` lanciato sul database di sviluppo (i dati di prova sono recenti: atteso quasi tutto 0, tranne sessioni scadute e tentativi di login vecchi).
- Pagina privacy vista nel browser.

## 8. Fuori da questo lavoro

- Esportazione dei dati su richiesta della persona (portabilità): si gestisce a mano su richiesta, come scritto nell'informativa.
- Backup: esclusi per scelta (decisione del 2026-10-20).

## 9. Commit proposti

1. `docs(piani): aggiunge il piano della privacy`
2. `feat(privacy): cancella i dati vecchi e rende anonimi i vecchi account`
3. `feat(privacy): aggiunge la pagina dell'informativa`
4. `docs: aggiorna decisioni, guida e passaggio di consegne della privacy`

## 10. Note dall'esecuzione

## 11. Verifiche eseguite
