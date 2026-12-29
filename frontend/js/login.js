// se c'è un token salvato mostra l'area staff, altrimenti il login
function mostraArea() {
  const token = sessionStorage.getItem("token");
  document.getElementById("accesso").hidden = token !== null;
  document.getElementById("area-staff").hidden = token === null;
  if (token) {
    caricaPrenotazioni();
    // il modulo dei nuovi eventi lo vede solo il responsabile
    document.getElementById("solo-responsabile").hidden =
      sessionStorage.getItem("ruolo") !== "responsabile";
    if (sessionStorage.getItem("ruolo") === "responsabile") {
      caricaStatistiche();
    }
    document.getElementById("utente").textContent =
      sessionStorage.getItem("nome") +
      " (" +
      sessionStorage.getItem("ruolo") +
      ")";
  }
}

// login: il server risponde con il token, che resta salvato finché la scheda è aperta
async function entra(e) {
  e.preventDefault();
  const esito = document.getElementById("esito");
  const dati = {
    email: document.getElementById("email").value,
    password: document.getElementById("password").value,
  };
  try {
    const utente = await chiamaApi("/api/login", "POST", dati);
    sessionStorage.setItem("token", utente.token);
    sessionStorage.setItem("nome", utente.nome);
    sessionStorage.setItem("ruolo", utente.ruolo);
    document.getElementById("form-login").reset();
    esito.innerHTML = "";
    mostraArea();
  } catch (errore) {
    esito.innerHTML = `<p class="messaggio errore">${pulisci(errore.message)}</p>`;
  }
}

// logout: il server cancella la sessione e il browser dimentica il token
async function esci() {
  try {
    await chiamaApi("/api/logout", "POST");
  } catch (errore) {
    console.log("Sessione già scaduta");
  }
  sessionStorage.clear();
  // ricarica la pagina, cosi non restano i nomi dei visitatori
  location.reload();
}

document.getElementById("form-login").addEventListener("submit", entra);
mostraArea();
