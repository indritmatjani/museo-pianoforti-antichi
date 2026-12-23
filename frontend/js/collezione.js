//mostra le schede degli oggetti della collezione
async function caricastrumenti() {
    const box = document.getElementById("strumenti");
    try {
        const strumenti = await chiamaApi("/api/strumenti");
        if (strumenti.length === 0) {
            box.innerHTML = "<p>Non ci sono strumenti nella collezione</p>";
            return;
        }
        let schede = "";
        for (const strumento of strumenti) {
            let descrizione = "";
            if (strumento.descrizione) {
                descrizione = `<p>${pulisci(strumento.descrizione)}</p>`;
            }
            schede += `<article class="scheda">
            <h3>${pulisci(strumento.nome)}</h3>
            <p class="costruttore">${pulisci(strumento.costruttore)}</p>
            <p>${pulisci(strumento.datazione)} - ${pulisci(strumento.paese)}</p>
            ${descrizione}
            </article>`;
        }
        box.innerHTML = schede;
    } catch (errore) {
        box.innerHTML = `<p>Impossibile caricare la collezione</p>`;
    }
}

caricastrumenti();
