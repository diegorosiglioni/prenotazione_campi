# Piano 10 – Nuovo aspetto del sito con Impeccable

12/12/2026 · branch `feature/aspetto` · approvato dall'utente il 12/12/2026 ("continua")

Lavoro chiesto dall'utente dopo la revisione `10-aspetto-revisione.md` (critique 23/40, audit 11/16). Decisioni D1–D8 prese il 12/12/2026 (`decisioni.md`). Alla fine di questo lavoro:
- il sito ha un **nuovo stile completo**, scelto dall'utente tra le proposte di Impeccable, su tutte le pagine (tesserato, admin, login, privacy, pagine d'errore);
- sono risolte le criticità dei pacchetti A (accessibilità), B (calendario leggibile), D ("Le mie prenotazioni" ordinate) ed E (barra in alto);
- `DESIGN.md` descrive il nuovo stile, così i prossimi lavori restano coerenti;
- **il funzionamento non cambia**: stesse pagine, stessi moduli, stesse regole controllate dal server, stessi testi dei messaggi (salvo le piccole aggiunte della sezione 3.4).

Glossario minimo:
- **Direzione** (o "mondo visivo"): l'idea da cui nascono colori, caratteri, forme dei pulsanti e delle tabelle. Impeccable ne propone alcune su una pagina con delle schede; l'utente ne sceglie una.
- **Contratto della direzione**: sei righe brevi che fissano la direzione scelta, scritte da Impeccable in un file di lavoro (`.impeccable/`, fuori da Git). Serve a non allontanarsene durante il lavoro.
- **Token** (variabili del CSS): i valori dello stile (colori, dimensioni, spazi) scritti una volta in cima a `site.css` e richiamati per nome.
- **`rem`**: unità di misura che parte dalla dimensione del testo scelta nel browser; chi ingrandisce il testo nelle impostazioni lo vede ingrandito anche nel sito.
- **`rowspan`**: una cella di tabella alta più righe; serve a disegnare una prenotazione di 90 minuti come un blocco unico.
- **Revisione finale**: controllo fatto da un sotto-agente di Impeccable (`impeccable-finish-reviewer`) che confronta il sito con la direzione scelta e restituisce un elenco di correzioni.

## 1. Prerequisiti

- Branch `feature/aspetto`, creato da `develop` dopo il merge della PR #18.
- Database di sviluppo avviato (`docker compose up -d db`).
- Impeccable installato in `.claude/` (`decisioni.md`, 2026-12-12). Il suo programma scarica il proprio motore da GitHub (`github.com/pbakaus/impeccable/releases`), già fatto nella revisione; la pagina delle proposte gira sul PC (`127.0.0.1`).
- Dati di prova per vedere tutti gli stati del calendario (sezione 7): prenotazioni future di `T001` e `T002` e un blocco di un campo, creati con i servizi del progetto (`create_booking()` e il servizio dei blocchi) nel database di sviluppo. Cambia solo il database di sviluppo.

## 2. Requisiti coperti

Nessun requisito nuovo e nessuna regola cambiata. Il lavoro tocca come si vedono questi:

| Requisito | Cosa si fa qui |
| --- | --- |
| RF-02 | Il calendario del tesserato resta senza nomi; quello dell'admin li mostra (provato dai test esistenti e da quelli nuovi) |
| RF-03, RF-04 | Intestazione di ogni campo con durata e prezzo dello slot; celle dove uno slot non può iniziare mostrate come "non prenotabile" |
| RF-08 | Campo data con i limiti dei 14 giorni (`min`, `max`); avviso quando la data chiesta è stata corretta; riga "Prenotabile fino a …" |
| RF-11 | Calendario più leggibile: blocchi unici per le prenotazioni, colori degli stati distinti, intestazione fissa, ore passate raccolte |
| RF-12 | "Le mie prenotazioni": stato scritto una volta, prezzo delle cancellate attenuato, colonne allineate |
| RF-16 | "Cancella" con lo stesso aspetto quando si può e quando è disattivato (il testo del motivo resta quello di oggi) |
| RNF-01 | Solo desktop, CSS e HTML standard (Chrome come browser di prova, `decisioni.md` 2026-12-12) |
| RNF-02 | Ogni testo nuovo passa da gettext, con traduzione inglese; le pagine si guardano anche in inglese |
| RNF-10 | Orari 24 ore, euro, date gg/mm/aaaa anche nei testi nuovi |

## 3. Scelte prese

### 3.1 Dalle risposte dell'utente (D1–D8)

1. **Nuovo stile completo** (D1): si sceglie una nuova direzione, non si ritocca il verde attuale. Il vecchio aspetto è solo un esempio di cosa c'è da mostrare.
2. **Pacchetti A, B, D, E** dentro il nuovo stile, su tutte le pagine; **C fuori** (D2).
3. **"L'admin"** resta in tutti i testi (D3).
4. **Font** (D4): ammesso un font con licenza libera, salvato in `static/fonts/` con la licenza accanto, mai caricato da internet; al massimo due famiglie. Si sceglie con la direzione.
5. **Barra in alto** (D5): rifatta liberamente, con le stesse pagine raggiungibili.
6. **Fuori da Git** (D6, D7): `.claude/` e `.impeccable/` in `.gitignore`; in Git `PRODUCT.md` e, alla fine, `DESIGN.md`.
7. **`DESIGN.md`** alla fine (D8).

### 3.2 Come si sceglie la direzione (passo 1, con l'utente)

Seguendo il percorso di Impeccable per un nuovo mondo visivo (`new-work`):
1. `impeccable context`, poi lettura di `PRODUCT.md`, CSS e template.
2. Claude elenca sette mondi vicini al circolo sportivo (per esempio tabelloni, segnapunti, tessere, campi tracciati) e li trasforma in direzioni complete.
3. `impeccable concept-seed --scope direction --mode operate`: il programma assegna una direzione e ne aggiunge altre da confrontare (serve a non finire sullo stile "da gestionale" di sempre).
4. **Pagina delle proposte** sul PC (`impeccable serve-question`), aperta in Chrome: tre schede (direzione assegnata, alternativa migliore, "il solito" stile standard), ognuna con un nome semplice e una frase che dice com'è. **L'utente sceglie**, chiede un'altra mano di proposte ("più tranquille" o "più audaci") oppure scrive una correzione. Tipo di pagina: Operate (il visitatore deve fare un lavoro), quindi le proposte sono schizzi in HTML, non immagini generate.
5. Claude scrive il contratto della direzione nel file di lavoro di Impeccable e registra la scelta in `decisioni.md`.

**Qui il lavoro si ferma finché l'utente non ha scelto.**

### 3.3 Regole del nuovo stile, qualunque sia la direzione

- **Pulsanti**: restano le tre classi che i template usano già (normale = azione principale, `btn-secondary`, `btn-danger`), con l'aspetto nuovo. Così i template non vanno toccati solo per cambiare nome alle classi.
- **Colori solo nelle variabili** in cima a `site.css` (U9), compresi quelli del calendario e dei messaggi.
- **Testo in `rem`** (U6), partendo dalla dimensione scelta nel browser; testo del calendario almeno 0,95 em (F39).
- **Contrasti**: testo almeno 4,5 a 1; bordi dei campi, fuoco e colori degli stati del calendario almeno 3 a 1 contro lo sfondo e tra loro dove servono a distinguere (U2, F11). Ogni stato del calendario ha anche un segno o un testo, non solo il colore.
- **Fuoco** sempre visibile, anche nella barra e nei campi (F7, U1).
- **Niente immagini inventate**: nessuna foto dei campi, nessun logo (non ce ne sono, `PRODUCT.md`). Eventuali disegni (per esempio le linee di un campo) solo in CSS o SVG fatti a mano, e solo se la direzione li chiede.
- **Un solo file CSS** scritto a mano; al più un piccolo file JavaScript del sito per il fuoco dopo il cambio di giorno (U3). Nessuna libreria nuova.

### 3.4 Piccole modifiche dell'interfaccia (non delle regole)

Il pacchetto B contiene alcune modifiche che cambiano come si usa la pagina, ma non le regole. Le elenco perché "il funzionamento resta lo stesso" sia una scelta consapevole:

| Punto | Oggi | Dopo |
| --- | --- | --- |
| F2 | Il campo "Vai al giorno" cambia giorno a ogni tasto | Cambia giorno solo con "Vai" o con Invio |
| F3 | Una data oltre i 14 giorni o passata viene corretta senza dirlo | Il campo data ha i limiti; se la data è stata corretta, un avviso dice quale giorno si vede e perché |
| F13 | "Giorno prima" e "Giorno dopo" spariscono al primo e all'ultimo giorno | Restano al loro posto, disattivati |
| F14, F38 | Nessun ritorno rapido a oggi | Link "Oggi", "(oggi)" / "(domani)" accanto alla data, riga "Prenotabile fino a …" |
| F1 | Oggi si vedono tutte le righe dalle 8:00, anche quelle passate | Le ore passate di oggi stanno in una riga sola ("08:00–18:00 · passato") |
| U10 | `/?date=…` porta al calendario di oggi | Porta al calendario di quel giorno |
| F34 | "Cambia password" è nella barra e in "Il mio account" | Solo in "Il mio account" (la pagina e il cambio obbligatorio al primo accesso restano uguali) |
| F33 | Il nome del sito in alto non è un link | Porta al calendario |

Tutte le altre correzioni sono solo aspetto o accessibilità (testi nascosti per i lettori di schermo, titoli delle schede, nomi dei menu).

## 4. Modello dati

Nessuna modifica, nessuna migrazione.

## 5. Passi e file toccati

Un passo alla volta, test prima del codice, traduzioni, prova nel browser. Dopo ogni passo mi fermo e ti mostro il risultato; il commit solo quando lo chiedi.

### Passo 0 – Pulizia (prima di tutto)
- `.gitignore`: `.claude/` e `.impeccable/` (D6).
- `PRODUCT.md`: la riga sui font (D4) e la barra (D5) aggiornate alle nuove decisioni.

### Passo 1 – Scelta della direzione (con l'utente, sezione 3.2)
- Nessun file del sito. Contratto in `.impeccable/` (fuori da Git); scelta in `decisioni.md`.

### Passo 2 – Fondamenta: stile, barra in alto, accessibilità comune (A, E)
- `static/css/site.css`: riscritto da capo nella nuova direzione (variabili, base, barra, pulsanti, moduli, tabelle, messaggi; il calendario al passo 3).
- `static/fonts/` con la licenza, solo se la direzione sceglie un font (D4).
- `templates/base.html`: link "Vai al contenuto" (U4); `<main id="contenuto">`; nome del sito come link al calendario (F33); "Cambia password" tolto dalla barra (F34); numero delle notifiche in un riquadro, con il testo per i lettori di schermo (F36); nomi dei menu (`aria-label`, U7); titolo della scheda "Pagina · Prenotazione campi" (U5); scheda giusta evidenziata nel riepilogo (Calendario) e nella cancellazione (Le mie prenotazioni) (F16).
- Template che impostano il titolo della scheda (`{% block title %}`): solo il nome della pagina, il nome del sito lo aggiunge `base.html`.
- `templates/500.html` (non usa `base.html`): stesso aspetto, colori ripetuti in poche righe.

### Passo 3 – Calendario (B, più F6 e U3 di A)
- `bookings/calendar.py`: righe delle ore passate raccolte (F1); prenotazioni e blocchi come blocchi unici (`rowspan`, F12); stato "non prenotabile" per le celle dove uno slot non può iniziare (F9); ore intere marcate (F40); dati della data (oggi/domani, ultimo giorno prenotabile, data corretta) (F3, F14).
- `bookings/views.py`: limiti `min`/`max` e avviso della data corretta (F3).
- `accounts/views.py`: `/` porta al calendario conservando `?date=` (U10).
- `bookings/templates/bookings/_calendar.html` e `calendar.html`: intestazione fissa con campo, durata e prezzo (F5, F10); testo nascosto "Prenota Calcio 10:00–11:30" (F6); `caption` con la data e `scope` sulle intestazioni (F6); cella intera cliccabile (F39); legenda con campioni uguali alle celle (F8); navigazione dei giorni ferma, "Oggi", "(oggi)" (F13, F14, F38); campo data solo con "Vai" (F2).
- `static/js/calendar.js` (nuovo, poche righe, senza librerie): dopo il cambio di giorno con l'HTMX il fuoco va sulla data mostrata, il titolo della scheda si aggiorna e la nuova data viene annunciata (U3).
- `static/css/site.css`: sezione del calendario.

### Passo 4 – "Le mie prenotazioni" (D)
- `bookings/templates/bookings/_booking_table.html`, `my_bookings.html`, `_cancellation.html`: stato scritto una volta, poi quando e da chi (F23); prezzo attenuato sulle cancellate e annullate, il numero resta (F24); "Cancella" con lo stesso aspetto da attivo e da disattivato (F25); stesse larghezze di colonna nelle due tabelle (F26); intestazione "Azioni" nascosta alla vista (U8).

### Passo 5 – Tutte le altre pagine nel nuovo stile
- Tesserato: login, riepilogo (`confirm.html`), cancellazione (`cancel.html`), il mio account, cambio password, notifiche, privacy, pagine d'errore 403 e 404.
- Admin: da chiudere, dettaglio della prenotazione, debiti e rimborsi, incassi, utenti (elenco, dettaglio, nuovo), prezzi e blocchi (con `courts/templates/courts/widgets/datetime_pair.html`).
- Solo classi e struttura dei template; nessun testo dei messaggi cambiato, nessun modulo cambiato.

### Passo 6 – Revisione finale e `DESIGN.md`
- `impeccable detect` sulle pagine cambiate; foto delle pagine (sezione 7).
- Revisione finale con il sotto-agente `impeccable-finish-reviewer`, poi un giro di correzioni.
- Di nuovo critique e audit delle tre pagine della revisione, per confrontare i voti (23/40 e 11/16).
- `DESIGN.md` scritto dal sotto-agente `impeccable-documenter` (D8), riletto da Claude: niente dati inventati.
- `locale/en/LC_MESSAGES/django.po`: traduzioni di tutti i testi nuovi.
- Documenti: questo piano (sezioni 10 e 11), `decisioni.md`, `handoff.md`, `CLAUDE.md` (riga sull'aspetto), `PRODUCT.md` se cambia qualcosa.

## 6. Test da scrivere prima del codice

Nuovi test in `common/tests/test_layout.py` (parti comuni) e `bookings/tests/test_pages.py` (calendario e prenotazioni). Le prove che non hanno un requisito si chiamano `test_layout_...` e citano il punto della revisione, come nel piano 8.

Parti comuni (passo 2):
- ogni pagina ha il link "Vai al contenuto" verso `#contenuto` (U4) e il titolo della scheda finisce con "Prenotazione campi" (U5);
- il nome del sito porta al calendario (F33); "Cambia password" non è nella barra ma è in "Il mio account" (F34);
- i menu hanno un nome (`aria-label`) (U7);
- nel riepilogo "Calendario" ha `aria-current="page"`, nella cancellazione "Le mie prenotazioni" (F16);
- la pagina in inglese mostra i testi nuovi tradotti (RNF-02).

Calendario (passo 3):
- `test_rf04_...`: intestazione con durata e prezzo di ogni campo; celle dove non si può iniziare marcate "non prenotabile" (calcio dopo le 21:30, tutti dopo le 22:00);
- `test_rf08_...`: il campo data ha `min` = oggi e `max` = oggi + 14 giorni; una data oltre il limite mostra l'ultimo giorno con l'avviso; una data passata mostra oggi con l'avviso; "Giorno prima" disattivato oggi e "Giorno dopo" disattivato l'ultimo giorno; "(oggi)" e il link "Oggi";
- `test_rf11_...`: le ore passate di oggi sono in una riga sola; una prenotazione di 90 minuti è una cella con `rowspan="6"` e l'orario "10:00–11:30"; ogni "Prenota" ha il testo nascosto con campo e ora; la tabella ha `caption` e `scope`; il modulo del giorno non ha più `hx-trigger` su `change`;
- `test_rf02_...`: il calendario del tesserato resta senza nomi anche con i blocchi unici; quello dell'admin li mostra;
- `/?date=AAAA-MM-GG` porta a `/calendar/?date=AAAA-MM-GG` (U10).

"Le mie prenotazioni" (passo 4):
- `test_rf12_...`: lo stato compare una sola volta per riga; le cancellate hanno il prezzo con la classe attenuata; la colonna delle azioni ha l'intestazione "Azioni";
- `test_rf16_...`: nelle ultime 2 ore "Cancella" è un pulsante disattivato con lo stesso aspetto (classe) di quello attivo, e il motivo resta scritto.

Prima di scrivere i test nuovi controllo quali test esistenti leggono l'HTML che cambia (barra, calendario, tabelle): se una prova cercava una parola che ora sta in un altro posto, la preciso e lo scrivo nelle note (come nel piano 8), senza indebolirla.

Il JavaScript del fuoco (U3) non ha test automatici (il progetto non ha strumenti per provare il JavaScript): si prova nel browser.

## 7. Verifiche da eseguire davvero

- Suite completa (`manage.py test --noinput`), `check`, `makemigrations --check --dry-run`, `makemessages` e `compilemessages`, nessuna traduzione vuota o "fuzzy".
- Contrasti calcolati sui colori delle variabili (testo, bordi, fuoco, stati del calendario tra loro).
- Prova nel browser con Claude in Chrome sul server di sviluppo, prima con i dati di prova della sezione 1:
  - tesserato `T001`: login, calendario di oggi e di un giorno con prenotazioni e un blocco (stati libero, occupato, tua, bloccato, passato, non prenotabile), cambio giorno con "Vai", "Oggi", data oltre i 14 giorni, riepilogo, le mie prenotazioni, cancellazione, account, notifiche, privacy; uso con la sola tastiera (Tab dall'inizio, "Vai al contenuto", fuoco dopo il cambio di giorno);
  - admin `DIEGO`: calendario con i nomi, da chiudere, dettaglio, debiti e rimborsi, incassi, utenti, prezzi e blocchi;
  - le stesse pagine principali in inglese (testi più lunghi);
  - testo del browser ingrandito nelle impostazioni (U6).
- Le conferme di prenotazione e cancellazione si provano solo su prenotazioni di prova; nessun'altra azione che cambia dati.
- Stack di produzione sul PC: facoltativo, solo se cambia qualcosa nei file statici che `collectstatic` deve raccogliere (font, JavaScript).

## 8. Fuori da questo lavoro

- Pacchetto C (regole spiegate al momento giusto: F4, F17–F22, F28–F32, F35, F37): cambia testi e comportamenti.
- F15 (cancellare dal calendario), F27 (passate a pagine), F41 (scorciatoie Mattina · Pomeriggio · Sera).
- Layout per telefoni (RNF-01) e tema scuro.
- Logo, foto, nome o colori di un circolo: nessuno fornito.

## 9. Commit proposti

Solo quando l'utente li chiede.

1. `chore(git): esclude dal repository le cartelle di Claude e Impeccable`
2. `docs(aspetto): aggiunge scheda del prodotto, revisione e piano dell'aspetto`
3. `feat(aspetto): nuovo stile, barra in alto, calendario e le mie prenotazioni` (passi 2–4 in un solo commit, scelta dell'utente del 13/12/2026: alcuni file contenevano modifiche di più passi e le versioni intermedie non erano mai state provate da sole)
4. `feat(aspetto): porta il nuovo stile alle altre pagine`
5. `fix(aspetto): correzioni della revisione finale`
6. `docs(aspetto): aggiunge DESIGN.md e aggiorna decisioni e passaggio di consegne`

## 10. Note dall'esecuzione

- **Passo 0** (12/12/2026): `.claude/` e `.impeccable/` in `.gitignore`; `PRODUCT.md` aggiornato a D1, D3, D4, D5.
- **Passo 1** (12/12/2026): prima della scelta, tre domande all'utente (circolo immaginato come polisportiva di paese; da evitare: difficile da leggere, aspetto da portale commerciale; pagina guida: il calendario). Impeccable ha assegnato la quarta delle sette idee di Claude, "Cartelli dei campi", e ha proposto sei stili di confronto, tutti scartati (da ognuno si è tenuta una regola, vedi `decisioni.md`). Pagina delle proposte con tre schede (Cartelli dei campi, Tabellone segnapunti, Il solito) e bozze in HTML del calendario. **Scelta dell'utente: "Cartelli dei campi"**, senza correzioni. Contratto della direzione in `.impeccable/surfaces/` (fuori da Git). Il programma di Impeccable si è collegato al suo sito per le proposte; l'invio delle statistiche anonime della scelta è stato spento (`IMPECCABLE_NO_TELEMETRY`).

- **Passo 2** (12/12/2026): `site.css` riscritto da capo nella direzione (variabili dei colori in cima, testo in `rem`, fuoco blu di 3 px sul fondo chiaro e bianco nella barra); il calendario ha per ora solo i colori nuovi, la sua sezione vera arriva al passo 3. Caratteri Barlow (Medium, SemiBold, Bold) e Barlow Condensed (SemiBold, Bold) in `static/fonts/`, scaricati con l'autorizzazione dell'utente dal repository ufficiale dell'autore (`github.com/jpt/barlow`, commit `dc2940e`), con `OFL.txt` e un `README.md` che dice da dove vengono; circa 300 KB in tutto. `base.html`: "Vai al contenuto", `<main id="contenuto">`, barra su una sola fascia scura (nome del sito come link al calendario, schede, poi notifiche, account, esci), "Cambia password" solo in "Il mio account", menu con nome ("Pagine", "Account"), scheda giusta evidenziata nel riepilogo, nella cancellazione e nel cambio password. Scelte prese da Claude dentro il piano: (1) anche il numero di "Da chiudere" dell'admin sta nello stesso riquadro di quello delle notifiche, per coerenza; (2) le 11 pagine che non avevano un titolo della scheda ora lo hanno, uguale al loro titolo; (3) la barra va su due righe (nome e account sopra, schede sotto) quando non c'è posto: sotto 64rem per il tesserato e sotto 94rem per l'admin, che con sei schede ha bisogno di circa 1470 punti; (4) colore degli errori `#b0172d`, distinto dal rosso mattone del tennis; messaggi e avvisi con il bordo intero, senza la striscia a sinistra. Test esistenti precisati, senza indebolirli: il contatore delle notifiche (`notifications/tests/test_pages.py`) e di "Da chiudere" (`bookings/tests/test_admin_pages.py`) ora cercano il riquadro invece di "(2)"; il titolo inglese (`config/tests/test_locale.py`) si prova su una pagina con il suo nome, perché `base.html` da solo non ha più un titolo completo; in `common/tests/test_layout.py` la pagina del cambio password segna "Il mio account".

- **Passo 3** (13/12/2026): calendario rifatto. `bookings/calendar.py` costruisce la griglia a blocchi: prenotazioni, blocchi, tratti "non prenotabile" e tratti passati sono una sola cella alta quanto durano (`rowspan`), con l'orario scritto; le celle libere dove nessuno slot ci sta sono "Non prenotabile". Intestazione con un cartello per campo (colore del campo, nome, durata e prezzo), ferma in alto scorrendo. Data grande con "oggi"/"domani", "Giorno prima", "Oggi", "Giorno dopo" sempre al loro posto (disattivati quando non servono), campo data con i limiti e il pulsante "Vai" (niente più cambio a ogni tasto), avviso quando la data chiesta non si può mostrare, riga "Prenotabile fino a …" e legenda con campioni uguali alle celle. `/?date=…` porta al calendario di quel giorno. `static/js/calendar.js` (16 righe, nessuna libreria): dopo il cambio di giorno con l'HTMX aggiorna il titolo della scheda e porta il fuoco sulla data. Scelte prese da Claude dentro il piano: (1) le ore passate di oggi sono raccolte in una riga **solo per il tesserato**; l'admin vede tutta la giornata, perché dal calendario apre il dettaglio delle prenotazioni finite per segnarne l'esito (le ore passate sono un blocco "Passato" per campo); (2) il titolo della pagina (`h1`) è la data, dentro la parte che l'HTMX sostituisce, e il titolo della scheda diventa "Lunedì 14/12/2026 · Calendario · Prenotazione campi"; (3) "oggi"/"domani" senza parentesi, in grigio: il blu resta solo per ciò che è tuo e per le azioni (contratto della direzione); (4) tolte le frecce testuali da "Giorno prima"/"Giorno dopo" (niente caratteri usati come icone); (5) la legenda del tesserato non ha più "Passato", che lui non vede mai come cella; quella dell'admin sì; (6) nuovo filtro dei template `weekday_date` (`common/templatetags/dates.py`): Django scrive i giorni italiani con la maiuscola, dentro una frase vanno in minuscolo ("fino a martedì 03/11/2026"); (7) righe del tratteggio di "Occupato" scurite a 3,1 a 1 contro il bianco, con il testo su un fondo pieno per restare leggibile. Test esistenti precisati, senza indebolirli: quelli del calendario in `bookings/tests/test_pages.py` cercano le celle nuove (una cella con `rowspan` invece di 16 celle "Bloccato", la legenda con "Non prenotabile"); in `common/tests/test_layout.py` il titolo della scheda del calendario ha la data davanti.

- **Passo 4** (13/12/2026): "Le mie prenotazioni" e gli elenchi delle prenotazioni dell'admin (scheda dell'utente), che usano lo stesso pezzo di template. Stato in grassetto scritto una volta; sotto, quando e il motivo, e chi ha cancellato solo se lo stato non lo dice già (F23): le etichette degli stati sono quelle dei requisiti (RF-21) e non cambiano, quindi "Cancellata dall'admin" e "Annullata dal sistema" non ripetono più "dall'admin" e "dal sistema", mentre "Cancellata" (gratuita) dice "da te", "dal tesserato" o "dall'admin". Prezzo attenuato e barrato sulle cancellate e annullate (F24). "Cancella" ha l'aspetto del pulsante secondario sia attivo (un link alla pagina di conferma) sia disattivato, e un testo nascosto con campo, data e ora (F25). Colonne di larghezza fissa, uguali nelle due tabelle (F26); colonna delle azioni con l'intestazione "Azioni" per i lettori di schermo (U8). Scelte prese da Claude dentro il piano: (1) il prezzo **non** si attenua su "Cancellata dall'admin", perché l'admin può aver messo un addebito (RF-17) e il prezzo attenuato sembrerebbe "niente da pagare"; (2) nella scheda dell'utente dell'admin la colonna del link "Dettaglio" è più stretta di quella dei pulsanti. Test esistenti precisati: `test_rf20_member_history_shows_author_and_reason` cercava "dall'admin" nella riga sotto lo stato; ora chi ha cancellato è nello stato stesso, e il test cerca "Cancellata dall'admin"; `test_rf16_cancel_button_disabled_with_explanation` controlla anche la classe del pulsante disattivato.

- **Passo 5** (13/12/2026): le altre pagine nel linguaggio del calendario, senza testi né moduli nuovi. (1) **Cartello della prenotazione**: riepilogo, cancellazione e dettaglio dell'admin si aprono con il cartello del campo nel suo colore (nome in Barlow Condensed maiuscolo), unito al riquadro dei dati; il cartello è nascosto ai lettori di schermo, perché la riga "Campo" dice già il nome. (2) **Segno del campo**: un quadratino nel colore del campo accanto al nome in "Le mie prenotazioni", nella scheda dell'utente, in da chiudere, debiti e rimborsi, prezzi (per tipo di campo) e blocchi. (3) **Due colonne** (dati a sinistra, moduli a destra) nel dettaglio della prenotazione, nella scheda dell'utente e in "Il mio account": l'admin vede esito, saldo e cancellazione senza scorrere. Nel dettaglio i moduli del saldo e del rimborso sono passati nella colonna di destra, sotto l'esito; "Pagamenti e strike" a sinistra mostra solo lo storico. La scheda dell'utente usa tutta la larghezza (84rem), perché le tabelle di debiti e strike andavano a capo in ogni cella. (4) **Incassi**: la stessa testata del calendario (titolo a sinistra; "Giorno prima", "Giorno dopo" e il campo data a destra, larga quanto la tabella), senza le frecce scritte come caratteri; "Mostra" diventa il pulsante normale, come "Vai"; i totali in un riquadro sotto la colonna degli importi, come in fondo a un foglio di cassa. (5) **Tabelle**: larghe al massimo 72rem come "Le mie prenotazioni" (prezzi e blocchi 48rem); importi allineati a destra; due tabelle di seguito distanziate; ogni colonna di pulsanti ha l'intestazione nascosta "Azioni" (U8); le notifiche non lette su un fondo azzurro chiaro (blu = tuo), oltre che in grassetto. (6) Riquadri dei moduli e dei dati con la stessa larghezza (34rem) e, dentro una colonna, larghi quanto la colonna. (7) "Nuovo tesserato" ha l'aspetto del pulsante secondario (link a una pagina d'azione, regola di `CLAUDE.md`). Login, cambio password, privacy, 403 e 404 prendono già tutto da `base.html` e dal CSS del passo 2: non li ho toccati. Test esistenti precisati: `test_rf56_takings_day_navigation_in_one_row` cerca i link nel `nav` con nome "Giorni" e il campo data nella testata; `test_rf12_actions_column_has_a_header` conta l'intestazione "Azioni" solo nell'elenco delle prenotazioni, perché ora ce l'ha anche la tabella degli strike sopra.

- **Passo 6** (13–14/12/2026, **in corso**, fermo in attesa delle risposte dell'utente): fatte le misure del rilevatore, le foto, la revisione finale e di nuovo critique e audit; risultati, punteggi e decisioni D1–D26 in `10-aspetto-revisione-finale.md`. Correzioni della revisione finale già applicate (nessun testo cambiato): (1) la griglia del calendario non ha più la larghezza massima delle tabelle e finisce sullo stesso bordo destro della testata e della legenda; (2) nei moduli le caselle stanno sulla stessa riga della loro etichetta, con la spiegazione sotto (solo CSS); (3) nel riepilogo del tesserato "Conferma" non sta più in un riquadro vuoto: il riquadro c'è solo quando ci sono campi (riepilogo dell'admin), in `bookings/templates/bookings/confirm.html`; (4) una prenotazione ridotta a una riga ha un po' di spazio sopra e sotto, nome e orario su due righe e l'orario mai spezzato; (5) nella scheda dell'utente dell'admin la tabella "Prenotazioni" è larga 84rem come le colonne sopra; (6) il riquadro d'errore sopra un cartello è largo quanto il cartello; (8) barra di scorrimento nei grigi del sito. La 7 (righe di strike e debito fuori dai riquadri in "Il mio account") non è applicata ed è la D1. Mancano: le correzioni scelte dall'utente tra D1–D26, le traduzioni se servono, la prova nel browser, `DESIGN.md` e i documenti finali.

## 11. Verifiche eseguite

**Passo 2 (12/12/2026, sul PC):** 413 test superati; `check` e `makemigrations --check` senza problemi; traduzioni senza voci vuote o "fuzzy". Contrasti calcolati: testo 16,1 a 1, testo attenuato 6,1, link 7,4, pulsante 8,1, bordo dei campi 6,0 sul bianco, fuoco 7,4 (blu) e 15,6 (bianco nella barra), bianco sui colori dei campi tra 4,9 (pallacanestro) e 6,5. Prova nel browser con Claude in Chrome (sessioni di prova create dal server, senza toccare le password): login, calendario, account, cambio password, notifiche, le mie prenotazioni come `T001`; da chiudere, debiti e rimborsi, account come `DIEGO`; pagina 403. Con la tastiera: "Vai al contenuto" è il primo elemento e porta al contenuto, il fuoco si vede su ogni voce della barra. Barra dell'admin su una riga a 1536 punti anche con i testi inglesi (simulati nella pagina); testo ingrandito a 20 punti simulato: le misure crescono, la barra su due righe sta nello schermo (il cambio automatico dipende dalla dimensione scelta nelle impostazioni del browser, non simulabile da script). Rilevatore di Impeccable su login e privacy: dopo aver limitato la riga dell'informativa a 56ch, nessun difetto, solo note di consiglio. **Non provate:** la pagina 500 nel browser (non si può provocare dal sito; resta coperta dai test esistenti) e le pagine in inglese con un utente vero.

**Passo 3 (13/12/2026, sul PC):** 430 test superati (17 nuovi: 16 sul calendario e 1 sulla pagina iniziale; 8 test del calendario precisati); `check` e `makemigrations --check` senza problemi; traduzioni senza voci vuote o "fuzzy". Contrasti calcolati: linea delle ore intere 3,1 a 1 sul bianco, righe del tratteggio di "Occupato" 3,1, testo sul tratteggio 10 e sul fondo pieno 13, "Non prenotabile" 6,1, "Passato" 5,5, bianco su "la tua prenotazione" 8,1, testo sul passaggio del mouse 12,1. Dati di prova creati con i servizi nel database di sviluppo: prenotazioni di `T001` (tennis 1 e pallacanestro il 14/12) e `T002` (calcio il 14/12, tennis 2 il 13/12) e un blocco delle bocce (14/12, 18:00–21:00); per `T002` il servizio ha rifiutato una seconda prenotazione sovrapposta, come vuole la regola. Prova nel browser con Claude in Chrome: tesserato `T001` oggi (ore passate in una riga "08:00–16:00 · ore passate") e domani (tutti gli stati: libero, occupato, tua, bloccato, non prenotabile), intestazione ferma scorrendo, cambio di giorno con l'HTMX (titolo della scheda aggiornato, fuoco sulla data, indirizzo aggiornato, pulsanti fermi), solo tastiera (Invio su "Giorno prima", anello blu sulla data, il Tab dopo va al primo pulsante attivo), data oltre i 14 giorni con l'avviso; admin `DIEGO` con nomi, stato e orario, tutta la giornata con i blocchi "Passato"; calendario in inglese (lingua di `T001` messa in inglese per la prova e poi rimessa in italiano) su una riga. Rilevatore di Impeccable sulle pagine del tesserato e dell'admin salvate dal server: nessun difetto, solo la nota di consiglio sulle strisce, che il contratto della direzione chiede (tratteggio e transenne). Il server di sviluppo è stato riavviato perché caricasse il nuovo filtro dei template. **Non provati:** la conferma di una prenotazione dal calendario (il riepilogo è del passo 5) e il testo del browser ingrandito nelle impostazioni.

**Passo 4 (13/12/2026, sul PC):** 434 test superati (4 nuovi, 2 precisati); `check` e `makemigrations --check` senza problemi; traduzioni senza voci vuote o "fuzzy". Prova nel browser con Claude in Chrome come `T001`: tutti i casi in una pagina (prenotata, cancellata da te, cancellata gratis dall'admin con motivo, cancellata dall'admin nelle ultime 2 ore con motivo, annullata dal sistema, pagata), colonne allineate tra "Prossime" e "Passate", "Cancella" attivo e disattivato con lo stesso aspetto, fuoco della tastiera visibile su "Cancella". Cancellazione vera, dalla pagina, della prenotazione di prova della pallacanestro del 14/12 (creata da Claude al passo 3): conferma, messaggio "Prenotazione cancellata.", riga diventata "Cancellata · 13/12/2026 16:27 · da te" con il prezzo barrato. Una prenotazione di `T001` per il calcio di oggi alle 17:15, non creata da Claude, non è stata toccata; è servita a vedere il pulsante disattivato. Come admin `DIEGO`: scheda di `T001` con lo stesso elenco, "dal tesserato" e la colonna "Dettaglio" più stretta.

**Passo 5 (13/12/2026, sul PC):** 439 test superati (5 nuovi in `common/tests/test_layout.py`, 2 precisati); `check` e `makemigrations --check` senza problemi; `makemessages` senza testi nuovi (solo i riferimenti spostati), nessuna voce vuota o "fuzzy", `compilemessages` eseguito. Prova nel browser con Claude in Chrome (server di sviluppo riavviato; sessioni di prova create dal server, senza password): come `T001` il mio account, le mie prenotazioni, notifiche, cambio password, riepilogo di una prenotazione (calcio 15/12 alle 20:00, solo la pagina, **non confermata**), cancellazione (solo la pagina, **non confermata**), 403 aprendo una pagina dell'admin; come `DIEGO` dettaglio di una prenotazione con esito da registrare e di una con debito, scheda di `T002`, utenti, debiti e rimborsi, incassi del 09/12, da chiudere (vuota), prezzi e blocchi; le stesse pagine principali dell'admin in inglese (lingua di `DIEGO` messa in inglese per la prova e poi rimessa in italiano); fuoco della tastiera visibile sui link dei giorni degli incassi. Misure nel browser: tabella, testata e totali degli incassi finiscono sullo stesso bordo destro. Nessun dato cambiato oltre alla lingua (rimessa com'era) e alle sessioni di prova. Nel modulo dei dati della scheda dell'utente il campo del codice tessera appare come un rettangolo grigio nelle foto: il colore calcolato dal browser è bianco con il testo nero, quindi è l'estensione che copre il campo nelle foto, non il sito. **Non provate:** la pagina 404 nel browser (il server di sviluppo con `DEBUG` mostra quella di Django; resta coperta dai test) e il testo del browser ingrandito nelle impostazioni.

**Passo 6, prima parte (13–14/12/2026, sul PC):** 440 test superati (1 nuovo in `common/tests/test_layout.py`, scritto prima della modifica di `confirm.html` e fallito prima di essa); `check` e `makemigrations --check` senza problemi; nessun testo nuovo da tradurre. Rilevatore di Impeccable su 20 pagine salvate dal server di sviluppo (tesserato e admin, solo letture) e sui template: nessun difetto vero, solo la nota di consiglio sulle strisce che il contratto chiede. Foto a pagina intera (1536×826) in `.impeccable/review/`, fuori da Git. Revisione finale con `impeccable-finish-reviewer`: 8 correzioni, due controlli delle foto rifatte, 7 risolte, la 7 da decidere (D1). Critique (28/40, partenza 23) e audit (12/16, partenza 11) con due sotto-agenti uno dopo l'altro in Claude in Chrome, come `T001` con sessioni di prova create dal server; nessun modulo inviato, nessun dato cambiato; tutti i contrasti misurati almeno 4,8 a 1. Server di sviluppo riavviato per la prova. **Non provati:** le correzioni nel browser vero oltre alle foto (barra di scorrimento compresa), il testo ingrandito dalle impostazioni del browser (B2 e B3 vengono dalle misure del sotto-agente nella pagina), le pagine in inglese, un lettore di schermo vero.

**Passo 6, seconda parte (14/12/2026, sul PC, branch `feature/aspetto-rifiniture`):** correzioni D2–D16 della revisione finale, con l'opzione consigliata (D1: lasciato com'è). 4 commit: `a5b4d36` calendario (D2, D4, D9, D10, D12, D13, D15, solo CSS), `f56413d` accessibilità e testi ripetuti (D3, D6, D7, D8, D11, D14), `d9e94b5` quarto d'ora in corso (D5, `bookings/calendar.py`), `b12ca0e` HTMX solo nel calendario e SemiBold in anticipo (D16). **444 test superati** (4 nuovi, 8 precisati, tutti scritti prima del codice e falliti prima di esso); traduzioni: nessun testo nuovo. Prova nel browser con Claude in Chrome come `T001` (sessione creata dal server, senza password) e con i dati dimostrativi: puntinato di "Non prenotabile", ora evidenziata sotto il puntatore, griglia attenuata durante il caricamento (classe messa a mano e tolta), spazio sotto i cartelli fermi (104 contro 81 punti), nomi dei campi dentro il cartello con il testo al 100, 125, 150 e 200% (simulato nella pagina), "Stato" visibile al 200%, colonne delle due tabelle allineate, riepilogo senza la riga "Campo", avviso senza la riga ripetuta, "Passato" nella legenda, HTMX solo nel calendario e cambio di giorno con l'HTMX che funziona come prima. **Non provati:** le larghezze in percentuale sotto i 60em nel browser (la finestra non si è ristretta), la riga del quarto d'ora in corso nel browser (coperta dai test), un lettore di schermo vero. `DESIGN.md` non scritto.
