// mostra gli eventi con i posti liberi e li mette nella lista
async function caricaEventi() {
  const box = document.getElementById("eventi");
  const lista = document.getElementById("evento");
  try {
    const eventi = await chiamaApi("/api/eventi");
    if (eventi.length === 0) {
      box.innerHTML = "<p>Al momento non ci sono eventi in programma.</p>";
      return;
    }
    let schede = "";
    let opzioni = "";
    for (const evento of eventi) {
      const giorno = new Date(evento.data).toLocaleDateString("it-IT", {
        weekday: "long",
        day: "numeric",
        month: "long",
      });
      let tipo = "Visita guidata";
      if (evento.tipo === "concerto") {
        tipo = "Concerto";
      }
      let posti = `Posti liberi: ${evento.posti_liberi}`;
      let pulsante = "";
      if (evento.posti_liberi > 0) {
        pulsante = `<button type="button" class="pulsante" onclick="scegliEvento(${evento.id})">Prenota</button>`;
        opzioni += `<option value="${evento.id}">${pulisci(evento.titolo)} - ${giorno} alle ${evento.ora}</option>`;
      } else {
        posti = "Esaurito";
      }
      let descrizione = "";
      if (evento.descrizione) {
        descrizione = `<p>${pulisci(evento.descrizione)}</p>`;
      }
      schede += `
        <article class="scheda">
          <p class="tipo">${tipo}</p>
          <h3>${pulisci(evento.titolo)}</h3>
          <p>${giorno} alle ${evento.ora} (${evento.durata_minuti} minuti)</p>
          ${descrizione}
          <p><strong>${posti}</strong></p>
          ${pulsante}
        </article>`;
    }
    box.innerHTML = schede;
    lista.innerHTML = opzioni;
  } catch (errore) {
    box.innerHTML = "<p>Impossibile caricare gli eventi.</p>";
  }
}

// clic su Prenota in una scheda
function scegliEvento(id) {
  document.getElementById("evento").value = id;
  document.getElementById("modulo").scrollIntoView({ behavior: "smooth" });
}

caricaEventi();


// invio della prenotazione al server
async function prenota(e) {
  e.preventDefault();
  const esito = document.getElementById("esito");
  const dati = {
    evento_id: Number(document.getElementById("evento").value),
    nome: document.getElementById("nome").value,
    email: document.getElementById("email").value,
    persone: Number(document.getElementById("persone").value),
    note: document.getElementById("note").value,
    consenso: document.getElementById("consenso").checked,
  };
  try {
    const risposta = await chiamaApi("/api/prenotazioni", "POST", dati);
    const giorno = new Date(risposta.data).toLocaleDateString("it-IT", { weekday: "long", day: "numeric", month: "long" });
    esito.innerHTML = `
      <div class="messaggio ok">
        <p>Prenotazione confermata: <strong>${pulisci(risposta.titolo)}</strong>, ${giorno} alle ${risposta.ora}.</p>
        <p>Il tuo codice è <strong class="codice">${risposta.codice}</strong></p>
        <p>Conservalo: con il codice e la tua email puoi controllare o annullare la prenotazione.</p>
      </div>`;
    document.getElementById("form-prenotazione").reset();
    caricaEventi();
  } catch (errore) {
    esito.innerHTML = `<p class="messaggio errore">${pulisci(errore.message)}</p>`;
  }
}

document.getElementById("form-prenotazione").addEventListener("submit", prenota);