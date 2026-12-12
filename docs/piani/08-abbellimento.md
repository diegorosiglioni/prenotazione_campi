# Piano 8 – Abbellimento del sito

12/12/2026 · approvato dall'utente con le proposte consigliate

Lavoro chiesto dall'utente dopo i 7 pezzi delle specifiche. Alla fine di questo lavoro:
- il sito ha un aspetto ordinato e coerente su tutte le pagine (colori, pulsanti, tabelle, moduli, messaggi);
- la barra in alto separa le pagine di lavoro da quelle dell'account e mostra la pagina in cui si è;
- il calendario ha una legenda dei colori;
- sono risolte le due osservazioni lasciate per questo lavoro (etichette del blocco, spaziatura degli incassi).

Glossario minimo:
- **CSS**: il file che decide l'aspetto delle pagine (colori, spazi, caratteri), separato dal contenuto.
- **Contrasto**: quanto il testo si distingue dallo sfondo. La regola WCAG AA chiede almeno 4,5 a 1 per il testo normale.
- **`aria-current="page"`**: un'indicazione nel codice della pagina che dice ai lettori di schermo "questa è la pagina corrente"; il CSS la usa anche per evidenziare la voce del menu.

## 1. Prerequisiti

- Branch `feature/abbellimento`, creato da `develop` dopo il merge della PR #16.
- Database di sviluppo avviato (`docker compose up -d db`) per i test e per le foto delle pagine.
- Nessuna nuova dipendenza: niente librerie grafiche, niente font scaricati da internet.

## 2. Requisiti coperti

| Requisito | Cosa si fa qui |
| --- | --- |
| RNF-01 | Solo desktop, versioni recenti di Chrome, Firefox, Edge e Safari: CSS senza trucchi legati a un solo browser |
| RNF-02 | I testi nuovi (legenda, etichette di data e ora) passano da gettext, con traduzione inglese |
| RF-11 | Calendario più leggibile, con la legenda; resta senza nomi per il tesserato |
| RF-14 | Modulo del blocco con un'etichetta per la data e una per l'ora (osservazione 3 del piano 3) |
| RF-56 | Pagina degli incassi con la navigazione tra i giorni ordinata (osservazione del piano 7, sezione 11) |

## 3. Scelte prese

Proposte da Claude, accettate dall'utente il 12/12/2026 ("ok a tutto").

1. **Perimetro.** Solo aspetto: CSS e piccoli ritocchi ai template. Nessuna regola o funzione nuova; solo desktop (il responsive resta fuori, RNF-01).
2. **Nessuna libreria grafica.** Resta un solo file CSS scritto a mano (`static/css/site.css`), riordinato per sezioni, con i font di sistema.
3. **Stile.** Verde come colore principale; tre tipi di pulsante: principale (verde), secondario (grigio), pericoloso (rosso). Tabelle, moduli e messaggi più ordinati. Contrasti del testo controllati (almeno 4,5 a 1).
4. **Barra in alto.** A sinistra le pagine di lavoro, a destra notifiche, account, cambio password ed "Esci"; la pagina corrente è evidenziata (`aria-current="page"`).
5. **Calendario.** Colori più distinti e una legenda: libero, occupato, la tua prenotazione (solo per il tesserato), bloccato, passato.
6. **Osservazioni rimaste.** Nel blocco, data e ora con etichette separate; negli incassi, link dei giorni e campo data in fila, ben distanziati, come nel calendario.

## 4. Modello dati

Nessuna modifica, nessuna migrazione.

## 5. File toccati

- `static/css/site.css`: riscritto per sezioni (variabili, base, barra, pulsanti, moduli, tabelle, messaggi, calendario).
- `templates/base.html`: barra in due gruppi, voce corrente con `aria-current="page"`.
- Template con pulsanti pericolosi o secondari: classe del tipo di pulsante (per esempio "Annulla prenotazione", "Rimuovi").
- `bookings/templates/bookings/_calendar.html`: legenda.
- `courts/forms.py`: etichette separate per data e ora del blocco (widget con le etichette accessibili).
- `bookings/templates/bookings/staff/takings.html`: navigazione dei giorni come nel calendario.
- `locale/en/LC_MESSAGES/django.po`: traduzioni dei testi nuovi.

## 6. Test da scrivere prima del codice

- La barra in alto segna la pagina corrente con `aria-current="page"` (tesserato e admin).
- Il calendario mostra la legenda; il tesserato vede "La tua prenotazione", l'admin no (RF-11).
- Il modulo del blocco ha un'etichetta per ciascuno dei quattro campi di data e ora (RF-14), anche in inglese (RNF-02).
- Gli incassi mostrano ancora i link "Giorno prima" e "Giorno dopo" (RF-56).

## 7. Verifiche da eseguire davvero

- Suite completa, `check`, `makemigrations --check --dry-run`, `compilemessages`, nessuna traduzione vuota o "fuzzy".
- Foto delle pagine principali prima e dopo, con Claude in Chrome sul server di sviluppo: login, calendario (tesserato e admin), le mie prenotazioni, notifiche, da chiudere, debiti e rimborsi, incassi, utenti, prezzi e blocchi.
- Prove con Firefox, Edge e Safari: all'utente.

## 8. Fuori da questo lavoro

- Layout per telefoni (responsive): fuori dalla prima versione (RNF-01).
- Logo o colori del circolo: nessuno fornito; si aggiungono più avanti se arrivano.
- Tema scuro, animazioni, icone.

## 9. Commit proposti

1. `docs(piani): aggiunge il piano dell'abbellimento del sito`
2. `feat(aspetto): rinnova il foglio di stile e i pulsanti`
3. `feat(aspetto): divide la barra in alto ed evidenzia la pagina corrente`
4. `feat(calendario): aggiunge la legenda dei colori`
5. `fix(aspetto): etichette di data e ora del blocco e spaziatura degli incassi`
6. `docs: aggiorna decisioni e passaggio di consegne dell'abbellimento`

## 10. Note dall'esecuzione

## 11. Verifiche eseguite
