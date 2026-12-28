// codice ed email della prenotazione trovata, servono anche per annullare e per il voto
let codiceTrovato = "";
let emailTrovata = "";

// cerca la prenotazione con codice ed email
async function cerca(e) {
  e.preventDefault();
  const risultato = document.getElementById("risultato");
  const dati = {
    codice: document.getElementById("codice").value,
    email: document.getElementById("email").value,
  };
  try {
    const p = await chiamaApi("/api/prenotazioni/ricerca", "POST", dati);
    codiceTrovato = dati.codice;
    emailTrovata = dati.email;
    const giorno = new Date(p.data).toLocaleDateString("it-IT", { weekday: "long", day: "numeric", month: "long", year: "numeric" });
    let persone = p.persone + " persone";
    if (p.persone === 1) {
      persone = "1 persona";
    }
    const oggi = new Date().toISOString().slice(0, 10);
    let stato = "Confermata";
    if (p.stato === "presente") {
      stato = "Presente";
    } else if (p.stato === "annullata") {
      stato = "Annullata";
    } else if (p.data < oggi) {
      stato = "Assente";
    }
    // si può annullare solo se è confermata e l'evento non è passato
    let pulsanti = "";
    if (p.stato === "confermata" && p.data >= oggi) {
      pulsanti = `<button type="button" class="pulsante" onclick="annulla()">Annulla la prenotazione</button>`;
    }
    // il voto si lascia solo se era presente
    if (p.stato === "presente") {
      pulsanti = `
        <form id="form-voto" onsubmit="vota(event)">
          <h3>Com'è andata?</h3>
          <label for="voto">Il tuo voto</label>
          <select id="voto" required>
            <option value="5">5 - Ottimo</option>
            <option value="4">4 - Buono</option>
            <option value="3">3 - Discreto</option>
            <option value="2">2 - Scarso</option>
            <option value="1">1 - Pessimo</option>
          </select>
          <label for="commento">Commento (facoltativo)</label>
          <textarea id="commento" maxlength="500"></textarea>
          <button type="submit" class="pulsante">Invia il voto</button>
        </form>`;
    }
    risultato.innerHTML = `
      <div class="messaggio ok">
        <p><strong>${pulisci(p.titolo)}</strong></p>
        <p>${giorno} alle ${p.ora}</p>
        <p>A nome di ${pulisci(p.nome)}, ${persone}</p>
        <p>Codice: <strong>${p.codice}</strong> - Stato: <strong>${stato}</strong></p>
      </div>
      ${pulsanti}`;
  } catch (errore) {
    risultato.innerHTML = `<p class="messaggio errore">${pulisci(errore.message)}</p>`;
  }
}

// annulla la prenotazione trovata
async function annulla() {
  if (!confirm("Vuoi davvero annullare la prenotazione?")) {
    return;
  }
  const risultato = document.getElementById("risultato");
  try {
    await chiamaApi("/api/prenotazioni/annulla", "POST", { codice: codiceTrovato, email: emailTrovata });
    risultato.innerHTML = `<p class="messaggio ok">La prenotazione è stata annullata. I posti sono di nuovo liberi per altri visitatori.</p>`;
  } catch (errore) {
    risultato.innerHTML = `<p class="messaggio errore">${pulisci(errore.message)}</p>`;
  }
}

// invia il voto e il commento
async function vota(e) {
  e.preventDefault();
  const risultato = document.getElementById("risultato");
  const dati = {
    codice: codiceTrovato,
    email: emailTrovata,
    voto: Number(document.getElementById("voto").value),
    commento: document.getElementById("commento").value,
  };
  try {
    await chiamaApi("/api/feedback", "POST", dati);
    risultato.innerHTML = `<p class="messaggio ok">Grazie per il tuo voto!</p>`;
  } catch (errore) {
    risultato.innerHTML = `<p class="messaggio errore">${pulisci(errore.message)}</p>`;
  }
}

document.getElementById("form-ricerca").addEventListener("submit", cerca);