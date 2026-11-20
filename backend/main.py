#server per le API del museo
# avvio dalla cartella backend: .\venv\Scripts\python -m uvicorn main:app --reload

from fastapi import FastAPI 
from datetime import date
from database import connetti, crea_database 

crea_database()
app = FastAPI(title="Museo di pianoforti antichi")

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