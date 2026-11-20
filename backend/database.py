# connessione al DB con sqlite e creazione delle tabelle + inserimento dati di esempio

import sqlite3
from pathlib import Path

CARTELLA = Path(__file__).parent
PERCORSO_DB = CARTELLA / "museo.db"

def connetti():
    db = sqlite3.connect(PERCORSO_DB)
    db.row_factory = sqlite3.Row
    db.execute("pragma foreign_keys = ON")  # abilita i vincoli di chiave esterna
    return db

def crea_database():
    from dati_esempio import inserisci_dati_di_esempio
    db = connetti()
    db.executescript((CARTELLA / "schema.sql").read_text(encoding="utf-8"))
    if db.execute("select count(*) from eventi").fetchone()[0] == 0:
        inserisci_dati_di_esempio(db)
    db.commit()
    db.close()

