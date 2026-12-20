#server per le API del museo
# avvio dalla cartella backend: .\venv\Scripts\python -m uvicorn main:app --reload

import secrets
from pydantic import BaseModel, Field
from fastapi import FastAPI, HTTPException, Depends
from fastapi.staticfiles import StaticFiles
from sicurezza import password_corretta, crea_sessione, utente_collegato
from datetime import date
from database import connetti, crea_database

crea_database()
app = FastAPI(title="Museo di pianoforti antichi")

# dati del modulo di prenotazione, li controlla pydantic
class NuovaPrenotazione(BaseModel):
    evento_id: int = Field(..., description="ID dell'evento a cui si vuole prenotare")
    nome: str = Field(max_length=80, min_length=2, description="Nome del partecipante")
    email: str = Field(max_length=120,pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", description="Email del partecipante")
    persone: int = Field(..., ge=1,le=6, description="Numero di persone per la prenotazione")
    note: str = Field(max_length=200, default="", description="Note aggiuntive per la prenotazione")
    consenso: bool = Field(..., description="Accettazione della privacy policy")


@app.post("/api/prenotazioni", status_code=201)
def prenota(dati: NuovaPrenotazione):
    if not dati.consenso:
        raise HTTPException(status_code=400, detail="Devi accettare la privacy policy per prenotare")
    db = connetti()
    try:
        # blocca il db finchè non ho finito, cosi non c'è overbooking
        db.execute("BEGIN IMMEDIATE")
        evento = db.execute("select * from eventi where id = ?", (dati.evento_id,)).fetchone()
        prenotati = db.execute("select coalesce(sum(persone),0) from prenotazioni where evento_id = ? and stato in ('confermata', 'presente')", (dati.evento_id,)).fetchone()[0]
        if not evento:
            raise HTTPException(status_code=404, detail="Evento non trovato")
        if evento["data"] < date.today().isoformat():
            raise HTTPException(status_code=400, detail="Evento già passato, non è possibile prenotare")
        posti_liberi = evento["capienza"] - prenotati
        if posti_liberi < dati.persone:
            raise HTTPException(status_code=409, detail=f"Non ci sono abbastanza posti liberi per {dati.persone} persone. Posti liberi: {posti_liberi}")
        # codice tipo ARQ-4F7K2, senza 0 O 1 I che si confondono
        codice = "ARQ-" + "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(5))
        db.execute("insert into prenotazioni (codice, evento_id, nome, email, persone, note) values (?,?,?,?,?,?)", (codice, dati.evento_id, dati.nome.strip(), dati.email.strip().lower(), dati.persone, dati.note.strip()))
        db.commit()
        return {"codice": codice, "titolo": evento["titolo"], "data": evento["data"], "ora": evento["ora"]}
    finally:
        db.close()




@app.get("/api/strumenti")
def leggi_strumenti():
    db = connetti()
    strumenti = db.execute("select * from strumenti order by anno").fetchall()
    db.close()
    return [dict(s) for s in strumenti]

@app.get("/api/eventi")
def leggi_eventi():
    db = connetti()
    oggi = date.today().isoformat()
    # i posti liberi non sono salvati: si calcolano togliendo dalla capienza le persone prenotate
    eventi = db.execute("""
        select e.*, e.capienza - coalesce(sum(p.persone), 0) as posti_liberi
        from eventi e
        left join prenotazioni p on p.evento_id = e.id and p.stato in ('confermata', 'presente')
        where e.data >= ?
        group by e.id
        order by e.data, e.ora
    """, (oggi,)).fetchall()
    db.close()
    return [dict(e) for e in eventi]



#ricerca evento per codice prenotazione e email

class codiceEmail(BaseModel):
    codice: str = Field(max_length=20, description="Codice della prenotazione")
    email: str = Field(max_length=120,pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", description="Email del partecipante")

@app.post("/api/prenotazioni/ricerca")
def ricerca_prenotazione(dati: codiceEmail):
    db = connetti()
    prenotazione = db.execute("select p.*, e.titolo, e.data, e.ora from prenotazioni p join eventi e on p.evento_id = e.id where p.codice = ? and p.email = ?", (dati.codice.strip().upper(), dati.email.strip().lower())).fetchone()
    db.close()
    if not prenotazione:
        raise HTTPException(status_code=404, detail="Prenotazione non trovata")
    return dict(prenotazione)

#prenotazione annulla

@app.post("/api/prenotazioni/annulla")
def annulla_prenotazione(dati: codiceEmail):
    db = connetti()
    try:
        prenotazione = db.execute("select p.*, e.data from prenotazioni p inner join eventi e on p.evento_id = e.id where p.codice = ? and p.email = ?", (dati.codice.strip().upper(), dati.email.strip().lower())).fetchone()
        if not prenotazione:
            raise HTTPException(status_code=404, detail="Prenotazione non trovata")
        if prenotazione["stato"] != "confermata":
            raise HTTPException(status_code=409, detail="Prenotazione non può essere annullata, stato: " + prenotazione["stato"])
        if prenotazione["data"] < date.today().isoformat():
            raise HTTPException(status_code=400, detail="Prenotazione non può essere annullata, evento già passato")
        db.execute("update prenotazioni set stato = 'annullata' where id = ?", (prenotazione["id"],))
        db.commit()
        return {"message": "Prenotazione annullata con successo"}
    finally:
        db.close()


#feedback

class NuovoFeedback(codiceEmail):
    voto: int = Field(..., ge=1, le=5, description="Voto da 1 a 5")
    commento: str = Field(max_length=500, default="", description="Commento opzionale")

@app.post("/api/feedback", status_code=201)
def aggiungi_feedback(dati: NuovoFeedback):
    db = connetti()
    try:
        prenotazione = db.execute("select id,stato from prenotazioni where codice = ? and email = ?", (dati.codice.strip().upper(), dati.email.strip().lower())).fetchone()
        if not prenotazione:
            raise HTTPException(status_code=404, detail="Prenotazione non trovata")
        if prenotazione["stato"] != "presente":
            raise HTTPException(status_code=409, detail="Prenotazione non può essere valutata, stato: " + prenotazione["stato"])
        if db.execute("select * from feedback where prenotazione_id = ?", (prenotazione["id"],)).fetchone():
            raise HTTPException(status_code=409, detail="Feedback già inviato per questa prenotazione")
        db.execute("insert into feedback (prenotazione_id, voto, commento) values (?, ?, ?)", (prenotazione["id"], dati.voto, dati.commento.strip()))
        db.commit()
        return {"message": "Feedback aggiunto con successo"}
    finally:
        db.close()

#login staff    

class Login(BaseModel):
    email: str = Field(max_length=120,pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$", description="Email dello staff")
    password: str = Field(min_length=6, max_length=100, description="Password dello staff")



#endpoint per login staff

@app.post("/api/login")
def login(dati: Login):
    db = connetti()
    try:
        utente = db.execute("select * from utenti_staff where email = ?", (dati.email.strip().lower(),)).fetchone()
        if not utente or not password_corretta(dati.password, utente["password_hash"]):
            raise HTTPException(status_code=401, detail="Email o password errati")
        token = crea_sessione(db, utente["id"])
        db.commit()
        return {"token": token, "nome": utente["nome"], "ruolo": utente["ruolo"]}
    finally:
        db.close()

#endpoint per logout staff

@app.post("/api/logout")
def logout(utente=Depends(utente_collegato)):
    db = connetti()
    try:
        db.execute("delete from sessioni where utente_id = ?", (utente["id"],))
        db.commit()
        return {"message": "Logout effettuato con successo"}
    finally:
        db.close()

#area staff

@app.get("/api/staff/prenotazioni")
def prenotazioni_di_oggi(utente= Depends(utente_collegato)):
    db = connetti()
    oggi = date.today().isoformat()
    prenotazioni = db.execute("select p.*, e.titolo, e.data, e.ora from prenotazioni p inner join eventi e on p.evento_id = e.id where e.data = ? order by e.ora, p.nome", (oggi,)).fetchall()
    db.close()
    return [dict(p) for p in prenotazioni]

#check-in prenotazione
@app.post("/api/staff/prenotazioni/{prenotazione_id}/checkin")
def checkin_prenotazione(prenotazione_id: int, utente=Depends(utente_collegato)):
    db = connetti()
    try:
        prenotazione = db.execute("select p.*, e.data from prenotazioni p inner join eventi e on p.evento_id = e.id where p.id = ?", (prenotazione_id,)).fetchone()
        if not prenotazione:
            raise HTTPException(status_code=404, detail="Prenotazione non trovata")
        if prenotazione["stato"] != "confermata":
            raise HTTPException(status_code=409, detail="Prenotazione non può essere registrata come presente, stato: " + prenotazione["stato"])
        if prenotazione["data"] != date.today().isoformat():
            raise HTTPException(status_code=400, detail="Prenotazione non può essere registrata come presente, evento non è oggi")
        db.execute("update prenotazioni set stato = 'presente' where id = ?", (prenotazione_id,))
        db.commit()
        return {"message": "Check-in effettuato con successo"}
    finally:
        db.close()

#creazione eventi

class NuovoEvento(BaseModel):
    titolo: str = Field(min_length=3, max_length=100, description="Titolo dell'evento")
    tipo: str = Field(pattern=r"^(visita|concerto)$", description="visita o concerto")
    descrizione: str = Field(max_length=400, default="", description="Descrizione opzionale")
    data: date
    ora: str = Field(pattern=r"^([01][0-9]|2[0-3]):[0-5][0-9]$", description="Ora nel formato hh:mm")
    durata_minuti: int = Field(default=60, ge=15, le=480, description="Durata in minuti")
    capienza: int = Field(..., ge=1, le=200, description="Numero massimo di persone")

@app.post("/api/staff/eventi", status_code=201)
def crea_evento(evento: NuovoEvento, utente=Depends(utente_collegato)):
    if utente["ruolo"] != "responsabile":
        raise HTTPException(status_code=403, detail="Non hai i permessi per creare eventi")
    if evento.data < date.today():
        raise HTTPException(status_code=400, detail="La data dell'evento non può essere prima della data odierna")
    db = connetti()
    try:
        db.execute("insert into eventi (titolo, tipo, descrizione, data, ora, durata_minuti, capienza) values (?, ?, ?, ?, ?, ?, ?)", (evento.titolo.strip(), evento.tipo, evento.descrizione.strip(), evento.data.isoformat(), evento.ora, evento.durata_minuti, evento.capienza))
        db.commit()
        return {"message": "Evento creato con successo"}
    finally:
        db.close()


#statistiche feedback
@app.get("/api/staff/statistiche")
def statistiche(utente=Depends(utente_collegato)):
    if utente["ruolo"] != "responsabile":
        raise HTTPException(status_code=403, detail="Non hai i permessi per visualizzare le statistiche")
    db = connetti()
    prenotazioni = db.execute("select count(*) from prenotazioni").fetchone()[0]
    presenze = db.execute("select count(*) from prenotazioni where stato = 'presente'").fetchone()[0]
    disdette = db.execute("select count(*) from prenotazioni where stato = 'annullata'").fetchone()[0]
    voto_medio = db.execute("select round(avg(voto),2) from feedback").fetchone()[0]
    db.close()
    return {"prenotazioni": prenotazioni, "presenze": presenze, "disdette": disdette, "voto_medio": voto_medio}






#collegamento con il frontend
app.mount("/", StaticFiles(directory="../frontend", html=True))
