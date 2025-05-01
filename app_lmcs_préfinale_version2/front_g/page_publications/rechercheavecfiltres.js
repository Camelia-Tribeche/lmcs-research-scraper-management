(() => {
  const searchInput = document.getElementById("searchInput");
  const publicationsGrid = document.querySelector(".publications-grid");
  const applyFiltersButton = document.getElementById("applyFiltersButton");
  const accessToken = localStorage.getItem("accessToken");

  let filters = {
      annee: "",
      editeur: "",
      chercheur_nom: "",
  };

  // Appliquer les filtres quand on clique sur le bouton "Rechercher"
  applyFiltersButton.addEventListener("click", () => {
      filters.annee = document.getElementById("filterAnnee").value.trim();
      filters.editeur = document.getElementById("filterEditeur").value.trim();
      filters.chercheur_nom = document.getElementById("filterAjoutePar").value.trim();

      searchFilteredResults();
  });

  function searchFilteredResults() {
      const query = searchInput.value.trim();
      const params = new URLSearchParams();

      // Ajouter la recherche par titre (si entrée)
      if (query.length > 0) {
          params.append("titre_publication", query);
      }

      // Ajouter les filtres aux paramètres
      if (filters.annee) {
          params.append("annee", filters.annee);
      }
      if (filters.editeur) {
          params.append("editeur", filters.editeur);
      }
      if (filters.chercheur_nom) {
          params.append("chercheur_nom", filters.chercheur_nom);
      }

      // Appeler l'API avec les paramètres filtrés
      fetch(`http://localhost:8000/api/publications/?${params.toString()}`, {
          method: "GET",
          headers: {
              "Authorization": `Bearer ${accessToken}`,
              "Content-Type": "application/json",
          },
      })
      .then(response => response.json())
      .then(data => {
          displayPublicationsResults(data);
      })
      .catch(error => {
          console.error("Erreur lors de la recherche filtrée :", error);
      });
  }

  function displayPublicationsResults(publications) {
    const publicationsGrid = document.querySelector(".publications-grid");
    publicationsGrid.innerHTML = ""; // Vider la grille avant d'ajouter les résultats filtrés
  
    if (!publications || publications.length === 0) {
      publicationsGrid.innerHTML = "<p>Aucune publication trouvée.</p>";
      return;
    }
  
    publications.forEach(pub => {
      const pubCard = document.createElement("div");
      pubCard.classList.add("publication-card");
  
      // Formater le source
      let formattedSource = "Non disponible";
      if (pub.source_link && pub.source_link !== "non_disponible") {
        formattedSource = `<a href="${pub.source_link}" target="_blank" class="link-clickable">Click</a>`;
      } else {
        formattedSource = `<span class="link-unavailable">Non disponible</span>`;
      }
  
      // Formater les liens supplémentaires
      let formattedLinks = "Non disponible";
      if (pub.lien && pub.lien !== "non_disponible") {
        formattedLinks = pub.lien.split(" | ").map(link =>
          `<a href="${link}" target="_blank" class="link-clickable">Click</a>`
        ).join(" | ");
      } else {
        formattedLinks = `<span class="link-unavailable">Non disponible</span>`;
      }
  
      // Formater les pages
      let formattedPages = pub.nombre_pages ? pub.nombre_pages.replace(" | ", " / ") : "N/A";
  
      // Contenu HTML de la carte
      pubCard.innerHTML = `
                <div class="card-header">
                    <div class="card-icons">
                        <i class="fa-solid fa-pen edit-btn" data-id="${pub.publication_id}"></i>
                        <i class="fa-solid fa-xmark delete-btn" data-id="${pub.publication_id}"></i>
                    </div>
                </div>
                <h3 class="card-title">${pub.titre_publication}</h3>
                <div class="card-content">
                    <p><strong>Auteur(s):</strong> ${pub.co_auteurs || "Non renseigné"}</p>
                    <p><strong>Source:</strong> ${formattedSource}</p>
                    <p><strong>Année de publication:</strong> ${pub.annee}</p>
                    <p><strong>Nombre de pages:</strong> ${formattedPages}</p>
                    <p><strong>Liens:</strong> ${formattedLinks}</p>
      
                </div>
                <a href="#" class="publication-more" onclick="voirDetailsPublication('${pub.publication_id}')">
                Voir plus
                <img src="../../image/voirpluspub.svg" alt="Voir plus" class="icon">
            </a>
            `;
  
      publicationsGrid.appendChild(pubCard);
    });
  
    addModalListeners();
    function addModalListeners() {
      // Écouteurs pour les boutons Modifier
      document.querySelectorAll(".edit-btn").forEach(btn => {
          btn.addEventListener("click", (event) => {
              const publicationId = event.target.dataset.id;
  
              // Trouver la publication correspondante
              const publication = publications.find(pub => pub.publication_id == publicationId);
              if (publication) {
                  document.getElementById('auteurs').value = publication.co_auteurs || "";
                  document.getElementById('type').value = publication.type || "";
                  document.getElementById('source').value = publication.source_link || "";
                  document.getElementById('volume').value = publication.volume || "";
                  document.getElementById('pages').value = publication.nombre_pages || "";
                  document.getElementById('citation').value = publication.nombre_citations || "";
                  document.getElementById('annee').value = publication.annee || "";
                  document.getElementById('lien').value = publication.lien || "";
  
                  openModal(detailsModal);
              }
          });
      });
  
      // Écouteurs pour les boutons Supprimer
      document.querySelectorAll(".delete-btn").forEach(btn => {
          btn.addEventListener("click", () => {
              openModal(deleteModal);
          });
      });
  }
}
})();
