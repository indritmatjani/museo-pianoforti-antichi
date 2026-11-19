# connessione al DB con sqlite e creazione delle tabelle 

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
    db = connetti()
    db.executescript((CARTELLA / "schema.sql").read_text(encoding="utf-8"))
    db.commit()
    db.close()

