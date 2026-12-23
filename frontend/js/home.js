// funzione per mostrare il prossimo evento
async function caricaProssimoEvento() {
  const box = document.getElementById("prossimo-evento");
  try {
    const eventi = await chiamaApi("/api/eventi");
    if (eventi.length === 0) {
      box.innerHTML = "<p>Nessun evento disponibile</p>";
      return;
    }
    const evento = eventi[0];
    const giorno = new Date(evento.data).toLocaleDateString("it-IT", {
      weekday: "long",
      day: "numeric",
      month: "long",
    });
    box.innerHTML = ` <h3>${pulisci(evento.titolo)}</h3>
      <p>${giorno} alle ${evento.ora} - posti liberi: ${evento.posti_liberi}</p>
      <a href="eventi.html" class="pulsante">Prenota</a>`;
  } catch (errore) {
    box.innerHTML = "<p>Impossibile caricare gli eventi.</p>";
  }
}

caricaProssimoEvento();
