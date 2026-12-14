# Palle Girate · prenotazione campi sportivi

[![Test](https://github.com/diegorosiglioni/prenotazione_campi/actions/workflows/tests.yml/badge.svg?branch=develop)](https://github.com/diegorosiglioni/prenotazione_campi/actions/workflows/tests.yml)

> 🚧 **Progetto in lavorazione.** Tutti i pezzi sono realizzati; l'ultimo è in revisione. Lo stato aggiornato è nella sezione [Stato del progetto](#stato-del-progetto).

Web app per gestire le prenotazioni di **5 campi sportivi** (calcio, 2 campi da tennis, pallacanestro, bocce).
Sostituisce le prenotazioni a voce, al bar e per telefono con un'unica agenda online e impedisce che due persone prenotino lo stesso campo nello stesso orario.

Progetto scolastico realizzato con **Django** e **PostgreSQL**, partendo da requisiti scritti e numerati (`RF-xx`, `RNF-xx`) e procedendo un pezzo alla volta, ognuno con il suo piano, i suoi test e una Pull Request.

## Funzionalità

**Tesserato**
- accesso con codice tessera e password, cambio password e lingua (italiano / inglese);
- calendario dei campi, prenotazione, cancellazione e storico delle proprie prenotazioni, con stato e prezzo;
- regole applicate dal sistema: nessuna sovrapposizione, massimo 3 prenotazioni attive, slot a passi di 15 minuti negli orari di apertura, prenotazioni fino a 14 giorni avanti, tessera valida;
- debito aperto e strike nell'area personale; notifiche interne (strike, blocco, debito, tessera in scadenza).

**Admin** (un unico account, usato dal gestore o dal bar)
- calendario completo e prenotazioni a nome di un tesserato;
- esiti delle prenotazioni (pagata, offerta, no-show, non pagata) e loro correzione, con debiti e strike che seguono l'esito;
- lista "Da chiudere" con il contatore sempre visibile nel menu;
- debiti e rimborsi di tutti i tesserati, con saldo e rimborso da un clic;
- incassi del giorno: pagamenti, saldi, rimborsi e totale in contanti;
- gestione dei tesserati (creazione, modifica, disattivazione, sblocco), prezzi per tipo di campo e blocchi dei campi;
- registro di tutte le azioni dell'admin.

## Punti tecnici

- **Nessuna doppia prenotazione, anche con richieste simultanee:** il controllo è fatto nel database con un vincolo di esclusione PostgreSQL (`btree_gist`) e con le transazioni, non solo nelle view. Ci sono test di concorrenza dedicati.
- **Orari corretti con l'ora legale:** date timezone-aware su `Europe/Rome`; l'ora corrente passa da un unico punto (`common.now()`), così i test possono fissarla. Anche gli incassi si contano per data italiana.
- **Denaro calcolato, mai salvato a parte:** debiti, rimborsi e incassi si ricavano sempre dai movimenti validi (pagamento, addebito, saldo, rimborso).
- **Sicurezza del login:** limite ai tentativi falliti, validazione delle password, sessione che scade dopo 30 minuti di inattività.
- **Registro azioni:** ogni azione dell'admin viene salvata nella stessa transazione dell'operazione.
- **Interfaccia bilingue:** tutti i testi passano da gettext (italiano predefinito, inglese), anche le pagine d'errore.
- **Pronto per la produzione:** Docker Compose con PostgreSQL, Django con gunicorn, Caddy per HTTPS automatico e file statici, e un servizio che invia i promemoria ogni ora. Guida in [`docs/deploy.md`](docs/deploy.md).
- **Test automatici e CI:** oltre 350 test; GitHub Actions esegue controlli, migrazioni e test su PostgreSQL a ogni push e Pull Request.
- **Documentazione:** requisiti, specifiche tecniche, decisioni e piano di ogni pezzo sono nella cartella [`docs/`](docs/).

## Tecnologie

Python 3.13 · Django 5.2 · PostgreSQL 18 · Docker Compose · gunicorn · Caddy · HTMX · GitHub Actions

## Stato del progetto

| Pezzo | Stato |
| --- | --- |
| 1. Base del progetto (Django, PostgreSQL in Docker, traduzioni, CI) | ✅ Completato |
| 2. Account e login | ✅ Completato |
| 3. Campi e prenotazione (calendario, vincoli, concorrenza) | ✅ Completato |
| 4. Cancellazioni | ✅ Completato |
| 5. Esiti, pagamenti, debiti e strike | ✅ Completato |
| 6. Notifiche e job giornaliero | ✅ Completato |
| 7. Pannello admin e deploy | 🔄 In revisione sul branch `feature/pannello-admin` |

Il deploy è provato sul PC; la messa online richiede un server con un nome di dominio (vedi [`docs/deploy.md`](docs/deploy.md)).

## Avvio in locale (Windows)

Servono Python 3.13, Docker Desktop e gettext.

```powershell
# 1. Ambiente Python e dipendenze
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# 2. Configurazione: copia il modello e compila DJANGO_SECRET_KEY e POSTGRES_PASSWORD
Copy-Item .env.example .env

# 3. Database PostgreSQL in Docker
docker compose up -d db

# 4. Migrazioni, traduzioni e account admin
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py compilemessages --ignore=.venv
.\.venv\Scripts\python.exe manage.py create_admin

# 5. Avvio
.\.venv\Scripts\python.exe manage.py runserver
```

Test:

```powershell
.\.venv\Scripts\python.exe manage.py test --noinput
```

## Struttura

```
accounts/        utente personalizzato, login, password, gestione tesserati
audit/           registro delle azioni dell'admin
bookings/        prenotazioni, cancellazioni, esiti, debiti, strike, pannello admin
courts/          campi, tipi di campo, prezzi e blocchi
notifications/   notifiche interne e promemoria della tessera
common/          orologio centralizzato e parti condivise
config/          impostazioni Django, formati e lettura del file .env
templates/       layout comune e pagine d'errore
docker/          immagine, avvio di gunicorn, Caddy e scheduler della produzione
docs/            requisiti, specifiche tecniche, decisioni, piani e guida al deploy
```

## Licenza

[MIT](LICENSE) © 2026 Diego Rosiglioni
