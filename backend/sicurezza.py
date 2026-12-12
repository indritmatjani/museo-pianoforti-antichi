#creando password
from datetime import datetime,timedelta
import hashlib
import secrets
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer
from database import connetti

def hash_password(password, sale=None):
    if sale is None:
        sale = secrets.token_hex(16)
    impronta = hashlib.pbkdf2_hmac('sha256', password.encode(), sale.encode(), 200000).hex()
    return f"{sale}${impronta}"

def password_corretta(password, salvato):
    sale = salvato.split('$')[0]
    impronta = hash_password(password, sale)
    return impronta == salvato

def crea_sessione(db, utente_id):
    token = secrets.token_urlsafe(32)
    scadenza = (datetime.now() + timedelta(hours=8)).isoformat(timespec='seconds')
    db.execute("insert into sessioni (token, utente_id, scade_il) values (?,?,?)", (token, utente_id, scadenza))
    return token


accesso = HTTPBearer(auto_error=False)

def utente_collegato(credenziali=Depends(accesso)):
    if not credenziali:
        raise HTTPException(status_code=401, detail="Devi fare il login")
    db = connetti()
    adesso = datetime.now().isoformat(timespec='seconds')
    utente = db.execute("select u.id, u.nome, u.ruolo from sessioni s inner join utenti_staff u on u.id = s.utente_id where s.token = ? and s.scade_il > ?", (credenziali.credentials, adesso)).fetchone()
    db.close()
    if not utente:
        raise HTTPException(status_code=401, detail="Sessione scaduta o non valida")
    return dict(utente)