#dati di esempio per testare il backend
#i dati dei pianoforti vengono presi dal sito della fondazione https://www.fondazionemusicale.it/museo/museo-di-pianoforti-antichi/
#eventi, prenotazioni e utenti sono inventati per provare il sito


from sicurezza import hash_password
from datetime import date, timedelta


#pianoforti: nome, costruttore, anno, periodo, provenienza, note
STRUMENTI = [
    ("Pantalon", "Anonimo", 1775, "seconda metà del Settecento", "Austria", None),
    ("Pianoforte (attribuito)", "Anton Walter", 1800, "fine XVIII - inizio XIX secolo", "Austria", None),
    ("Pianoforte", "Joachim Ehlers", 1818, "1818-1820", "Austria",
     "Joachim Ehlers era anche costruttore di arpe."),
    ("Pianoforte", "Mathias Müller", 1820, "1820", "Austria",
     "Mathias Müller visse dal 1770 al 1844."),
    ("Pianoforte a coda", "Anton Zierer", 1825, "1825", "Austria",
     "Costruito a Vienna."),
    ("Pianoforte", "Ignaz Bösendorfer", 1847, "1847", "Austria", None),
    ("Pianoforte", "Johann Baptist Streicher", 1873, "1873", "Austria", None),
]

#eventi: giorni da oggi, titolo, tipo, descrizione, ora, durata, capienza
EVENTI = [
    (-6, "Visita guidata al museo", "visita", "Il percorso tra i pianoforti della collezione.", "10:30", 60, 20),
    (0, "Visita guidata al museo", "visita", "Il percorso tra i pianoforti della collezione.", "15:00", 60, 20),
    (3, "Visita con prova degli strumenti", "visita", "Dopo la visita si può suonare uno strumento.", "15:30", 90, 10),
    (7, "Schubert al fortepiano", "concerto", "Musiche di Schubert su uno strumento dell'Ottocento.", "17:00", 75, 40),
    (14, "Visita per le scuole", "visita", "Un percorso più breve, pensato per le classi.", "10:00", 50, 25),
]

#prenotazioni: codice, numero evento, nome, email, persone, stato

PRENOTAZIONI =  [
    ("ARQ-A1B2C", 1, "Giulia Ferri", "giulia@esempio.com", 2, "presente"),
    ("ARQ-R2S3T", 1, "Paolo Riva", "paolo@esempio.com", 3, "presente"),
    ("ARQ-H8K2M", 1, "Chiara Galli", "chiara@esempio.com", 2, "confermata"),   # non si è presentata
    ("ARQ-D3E4F", 2, "Marco Neri", "marco@esempio.com", 4, "confermata"),
    ("ARQ-G5H6J", 3, "Anna Costa", "anna@esempio.com", 3, "confermata"),
    ("ARQ-K7L8M", 4, "Luca Bianchi", "luca@esempio.com", 1, "annullata"),
]

def inserisci_dati_di_esempio(db):
    db.executemany(
        "insert into strumenti (nome, costruttore, anno, datazione, paese, descrizione) values (?, ?, ?, ?, ?, ?)",
        STRUMENTI)

    oggi = date.today()
    for giorni, titolo, tipo, descrizione, ora, durata, capienza in EVENTI:
        data_evento = (oggi + timedelta(days=giorni)).isoformat()
        db.execute(
            "insert into eventi (titolo, tipo, descrizione, data, ora, durata_minuti, capienza) values (?, ?, ?, ?, ?, ?, ?)",
            (titolo, tipo, descrizione, data_evento, ora, durata, capienza))

    db.executemany(
        "insert into prenotazioni (codice, evento_id, nome, email, persone, stato) values (?, ?, ?, ?, ?, ?)",
        PRENOTAZIONI)

    db.execute("insert into feedback (prenotazione_id, voto, commento) values (1, 5, ?)",
               ("Visita molto interessante, si sente la differenza tra gli strumenti.",))

    # utenti di prova, la password si salva come hash
    db.execute("insert into utenti_staff (nome, email, password_hash, ruolo) values (?, ?, ?, ?)",
               ("Marta Zanon", "responsabile@museo.test", hash_password("responsabile123"), "responsabile"))
    db.execute("insert into utenti_staff (nome, email, password_hash, ruolo) values (?, ?, ?, ?)",
               ("Nicola Ferro", "accoglienza@museo.test", hash_password("operatore123"), "operatore"))