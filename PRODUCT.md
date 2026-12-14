# Product

<!-- impeccable:product-schema 1 -->

Scheda del prodotto per Impeccable (strumento di design). Fonte di verità restano `docs/requisiti-prenotazione-campi.md` e `docs/decisioni.md`: se c'è un contrasto, valgono quelli.

## Platform

web

## Users

- **Tesserato.** Persona con tessera cartacea valida di un circolo con 5 campi (calcio, 2 tennis, pallacanestro, bocce). Apre il sito da un browser desktop per vedere quali orari sono liberi, prenotare per sé, cancellare fino a 2 ore prima, controllare le proprie prenotazioni, il debito e le notifiche. Età e dimestichezza con il computer **non note** (risposta dell'utente, 12/12/2026): finché non si sa, si progetta in modo prudente, per età miste e anche per chi usa poco il computer.
- **Admin.** Un solo account, condiviso tra gestore e bar, usato su un PC del bar (la sessione scade dopo 30 minuti, RNF-05). Prenota a nome dei tesserati, registra gli esiti (pagata, offerta, no-show, non pagata), incassa in contanti, gestisce debiti, rimborsi, strike, tesserati, prezzi e blocchi dei campi. Lavora spesso di fretta, con persone davanti.

## Product Purpose

Sostituisce le prenotazioni a voce, al bar e per telefono con un'unica agenda online. Impedisce che due persone prenotino lo stesso campo nello stesso orario e tiene lo storico di chi non si presenta o non paga. Successo: nessuna doppia prenotazione, tesserati che prenotano da soli, admin che chiude le giornate senza fogli di carta.

## Positioning

Non è un portale commerciale di prenotazione: è l'agenda interna di un circolo, con le sue regole (massimo 3 prenotazioni attive, slot a passi di 15 minuti, 14 giorni avanti, strike e blocco, pagamento in contanti in sede) applicate dal sistema. Il tesserato non vede mai chi ha prenotato gli altri slot (RF-02).

## Operating Context

- Tesserato: a casa o al lavoro, su un browser desktop recente (RNF-01); visite brevi e mirate (guardare il calendario, prenotare, controllare).
- Admin: PC condiviso al bar, molte azioni ripetute nella giornata (lista "Da chiudere", incassi del giorno, saldi).
- Picco a luglio e agosto, circa 20 prenotazioni al giorno.

## Capabilities and Constraints

- Template Django lato server, HTMX solo per il calendario; un solo foglio di stile scritto a mano (`static/css/site.css`), senza librerie grafiche. Ammesso un font con licenza libera salvato nel progetto (`static/fonts/`, con la licenza), mai caricato da internet, al massimo due famiglie (decisione D4 del 12/12/2026).
- Nuovo stile completo (decisione D1 del 12/12/2026): il funzionamento resta lo stesso (pagine, moduli, regole, testi dei messaggi); aspetto, barra in alto e disposizione delle pagine si possono cambiare.
- Solo desktop nella prima versione: il layout per telefoni è fuori perimetro (RNF-01).
- Interfaccia in italiano (predefinito) e inglese; ogni testo passa da gettext (RNF-02). I testi inglesi sono spesso più lunghi.
- Orari in formato 24 ore, importi in euro, date gg/mm/aaaa in entrambe le lingue (RNF-10).
- Fuori perimetro: pagamenti online, app, email/SMS, registrazione autonoma, statistiche oltre agli incassi del giorno.
- Termini del dominio (glossario dei requisiti): slot, prenotazione attiva, esito, debito, saldo, movimento, strike, tessera valida / in scadenza, account bloccato / disattivato.

## Brand Commitments

Il circolo e il sito si chiamano **"Palle Girate"**, uguale in italiano e in inglese. Il logo è l'emblema verde e crema delle tre palline (calcio, tennis, pallacanestro), in `static/img/logo.png`; sulla barra scura sta in un cerchio chiaro (decisioni, 14/12/2026). Nessun colore ufficiale (risposta dell'utente, 12/12/2026). Il verde del piano 8 e la barra in alto su due righe non sono vincoli. Nei testi si continua a dire "l'admin" (decisione D3). Tono già in uso: si dà del "tu" al tesserato, frasi brevi e concrete.

## Evidence on Hand

Oltre a nome e logo (dati dall'utente il 14/12/2026), nessuna foto dei campi, testimonianza o dato reale del circolo. È un progetto del corso ITS trattato come se fosse vero (risposta dell'utente, 12/12/2026): non inventare nomi, foto, recensioni o numeri.

## Product Principles

1. Le regole le applica il sistema e le spiega con parole semplici: chi prenota capisce subito perché una cosa non si può fare.
2. Il calendario è il cuore: deve dire a colpo d'occhio cosa è libero, cosa è occupato e cosa è tuo.
3. Per l'admin conta la velocità: le azioni frequenti a un clic, il denaro sempre chiaro.
4. Niente di finto: nessun contenuto inventato, nessuna decorazione che non serve al lavoro.

## Accessibility & Inclusion

Contrasto del testo almeno 4,5 a 1 (WCAG AA, regola del piano 8); pagina corrente segnata con `aria-current="page"`; etichette su tutti i campi dei moduli. Età degli utenti non nota: testi leggibili e obiettivi da cliccare comodi.
