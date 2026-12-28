//chiamata al server e ritorno dati
async function chiamaApi(indirizzo, metodo = "GET", dati = null) {
  const opzioni = { method: metodo, headers: {} };
  if (dati) {
    opzioni.headers["Content-Type"] = "application/json";
    opzioni.body = JSON.stringify(dati);
  }
  // se lo staff ha fatto il login, manda anche il token
  const token = sessionStorage.getItem("token");
  if (token) {
    opzioni.headers["Authorization"] = "Bearer " + token;
  }
  const risposta = await fetch(indirizzo, opzioni);
  const risultato = await risposta.json();
  if (!risposta.ok) {
    if (Array.isArray(risultato.detail)) {
      throw new Error("Controlla i dati inseriti");
    }
    throw new Error(risultato.detail);
  }
  return risultato;
}

// toglie il codice html dai testi scritti dagli utenti
function pulisci(testo) {
  const div = document.createElement("div");
  div.textContent = testo;
  return div.innerHTML;
}
