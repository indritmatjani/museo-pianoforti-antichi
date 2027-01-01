// prenotazioni di oggi, una scheda per ognuna
async function caricaPrenotazioni() {
  const box = document.getElementById("prenotazioni");
  try {
    const prenotazioni = await chiamaApi("/api/staff/prenotazioni");
    if (prenotazioni.length === 0) {
      box.innerHTML = "<p>Oggi non ci sono prenotazioni.</p>";
      return;
    }
    let schede = "";
    for (const p of prenotazioni) {
      let note = "";
      if (p.note) {
        note = `<p>Note: ${pulisci(p.note)}</p>`;
      }
      let pulsante = "";
      if (p.stato === "confermata") {
        pulsante = `<button type="button" class="pulsante" onclick="checkin(${p.id})">Segna presente</button>`;
      }
      schede += `
        <article class="scheda">
          <p class="tipo">${p.ora} - ${pulisci(p.titolo)}</p>
          <h3>${pulisci(p.nome)}</h3>
          <p>Persone: ${p.persone}</p>
          <p>Codice: ${p.codice}</p>
          ${note}
          <p>Stato: <strong>${p.stato}</strong></p>
          ${pulsante}
        </article>`;
    }
    box.innerHTML = schede;
  } catch (errore) {
    box.innerHTML = `<p class="messaggio errore">${pulisci(errore.message)}</p>`;
  }
}

// check-in di chi è arrivato, poi ricarica l'elenco
async function checkin(id) {
  try {
    await chiamaApi("/api/staff/prenotazioni/" + id + "/checkin", "POST");
  } catch (errore) {
    alert(errore.message);
  }
  caricaPrenotazioni();
  if (sessionStorage.getItem("ruolo") === "responsabile") {
    caricaStatistiche();
  }
}

// nuovo evento, solo per il responsabile
async function creaEvento(e) {
  e.preventDefault();
  const esito = document.getElementById("esito-evento");
  const dati = {
    titolo: document.getElementById("titolo").value,
    tipo: document.getElementById("tipo").value,
    descrizione: document.getElementById("descrizione").value,
    data: document.getElementById("data").value,
    ora: document.getElementById("ora").value,
    durata_minuti: Number(document.getElementById("durata").value),
    capienza: Number(document.getElementById("capienza").value),
  };
  try {
    await chiamaApi("/api/staff/eventi", "POST", dati);
    esito.innerHTML = `<p class="messaggio ok">Evento creato: ora si può prenotare dalla pagina Visite e Concerti.</p>`;
    document.getElementById("form-evento").reset();
  } catch (errore) {
    esito.innerHTML = `<p class="messaggio errore">${pulisci(errore.message)}</p>`;
  }
}

document.getElementById("form-evento").addEventListener("submit", creaEvento);


//statistiche
async function caricaStatistiche() {
  const box = document.getElementById("statistiche");
  try {
    const s = await chiamaApi("/api/staff/statistiche");
    box.innerHTML = `<p>Prenotazioni: ${s.prenotazioni}</p>
      <p>Presenze: ${s.presenze}</p>
      <p>Disdette: ${s.disdette}</p>
      <p>Voto medio: ${s.voto_medio}</p>`;
  } catch (errore) {
    box.innerHTML = "<p>Impossibile caricare le statistiche.</p>";
  }
}
