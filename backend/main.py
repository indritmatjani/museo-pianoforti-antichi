#server per le API del museo
# avvio dalla cartella backend: .\venv\Scripts\python -m uvicorn main:app --reload

from fastapi import FastAPI 

from database import connetti, crea_database 

crea_database()
app = FastAPI(title="Museo di pianoforti antichi")

@app.get("/api/strumenti")
def leggi_strumenti():
    db = connetti()
    strumenti = db.execute("select * from strumenti order by anno").fetchall()
    db.close()
    return [dict(s) for s in strumenti]