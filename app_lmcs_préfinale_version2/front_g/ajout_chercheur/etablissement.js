function gererAutreOption() {
    const select = document.getElementById("etablissement");
    const container = document.getElementById("etablissementContainer");
  
    if (select.value === "autre") {
      // Remplacer le select par un input texte
      container.innerHTML = `
        <input type="text" id="etablissement" placeholder="Précisez l'établissement" style="width: 1190px;">
      `;
    }
  }
  