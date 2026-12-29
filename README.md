# Prenotazioni online per il Museo di Pianoforti Antichi

Corso di laurea L-31 Informatica per le Aziende Digitali.

Project Work PW 22: "Digitalizzazione dei processi aziendali in un'impresa culturale: progettazione di una piattaforma informatica per la gestione di servizi, dati e utenti".

## In cosa consiste questo progetto

La traccia richiede di analizzare un processo di un'impresa culturale e di migliorarlo attraverso la digitalizzazione.

Come caso di studio ho deciso di prendere in esame il Museo di Pianoforti Antichi "Bartolomeo Cristofori" di Arquà Petrarca, in provincia di Padova. Il museo è gestito dalla Fondazione Musicale Masiero e Centanin. Dalle informazioni presenti sul sito della Fondazione si capisce che al momento non esiste un sistema di prenotazione online: da quanto si legge, le visite si prenotano tramite telefono, email o WhatsApp. Lo stesso vale per i gruppi: agenzie turistiche, associazioni, scuole, università e conservatori devono contattare lo staff direttamente.

Il progetto consiste nella creazione di una piattaforma web con la quale il visitatore potrà prenotare una visita guidata o un concerto consultando i posti liberi, controllare o annullare la prenotazione usando il codice univoco che riceverà al momento della prenotazione e, infine, lasciare una recensione. Lo staff, invece, registrerà le presenze tramite la propria area riservata del sito, e l'unico utente che potrà creare e gestire gli eventi e analizzare l'andamento e i relativi dati sarà il responsabile del museo.

Il Sito si tratta di un prototipo didattico, non del sito ufficiale del museo. Eventi, posti, prenotazioni e account sono dati di prova, creati appositamente per verificare il corretto funzionamento della piattaforma.

## Avvio

Serve solo Python, dalla versione 3.12 in su (si scarica da https://www.python.org/downloads/).
Il database si crea da solo.

Per farlo partire:

1. Scaricare il progetto
2. Aprire un terminale dentro la cartella `backend`.
3. Copiare questi comandi, uno alla volta.

Windows:

```
py -m venv venv
.\venv\Scripts\python -m pip install -r requirements.txt
.\venv\Scripts\python -m uvicorn main:app
```

Mac e Linux:

```
python3 -m venv venv
./venv/bin/python -m pip install -r requirements.txt
./venv/bin/python -m uvicorn main:app
```

4. Aprire il browser su http://127.0.0.1:8000

Se Windows non riconosce `py`, al suo posto scrivere `python`. Dalla seconda volta basta l'ultimo comando. Per fermare il server si preme Ctrl+C.

Al primo avvio viene creato il file `museo.db` con i dati di prova. Le date partono da quel giorno, quindi c'è sempre un evento oggi. Per ricominciare da capo si ferma il server, si cancella `museo.db` e si riavvia.

## Account di prova

| Ruolo        | Email                   | Password        |
| ------------ | ----------------------- | --------------- |
| Responsabile | responsabile@museo.test | responsabile123 |
| Operatore    | accoglienza@museo.test  | operatore123    |

## Cosa si può fare

- **Visitatore:** guardare la collezione e gli eventi, prenotare senza registrarsi, cercare e annullare la prenotazione con codice ed email, lasciare un voto dopo la visita. Per provare subito il voto: codice `ARQ-R2S3T`, email `paolo@esempio.com`.
- **Operatore:** vedere le prenotazioni di oggi e segnare chi è arrivato.
- **Responsabile:** come l'operatore, e in più creare nuovi eventi e vedere le statistiche.

## Com'è fatto

- `frontend`: le pagine del sito in HTML, CSS e JavaScript.
- `backend`: il server in Python con FastAPI e il database SQLite.

La documentazione delle API si apre su http://127.0.0.1:8000/docs con il server acceso.
