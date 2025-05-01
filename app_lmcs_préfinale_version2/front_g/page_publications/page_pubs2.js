document.addEventListener("DOMContentLoaded", () => {
    const publicationsGrid = document.querySelector(".publications-grid");
    let publications = []; // Stocke les publications globalement




    async function fetchPublications() {
        try {
            const accessToken = localStorage.getItem("accessToken"); // Assurez-vous que le token est stocké après la connexion
            console.log("Token récupéré :", accessToken);
            if (!accessToken) {
                alert("Vous devez être connecté pour voir les publications.");
            }
            const response = await fetch("http://127.0.0.1:8000/api/publications/", {
                method: "GET",
                headers: {
                    "Authorization": `Token ${accessToken}`,
                    "Content-Type": "application/json"
                }
            });

            if (!response.ok) {
                throw new Error("Erreur lors de la récupération des publications");
            }

            publications = await response.json();
            console.log("Données reçues :", publications);
            displayPublications(publications);
        } catch (error) {
            console.error("Erreur:", error);
        }
    }

    function displayPublications(publications) {
        publicationsGrid.innerHTML = ""; // Vider la grille avant d'ajouter les nouvelles publications
    
        publications.forEach(pub => {
            const pubCard = document.createElement("div");
            pubCard.classList.add("publication-card");
    
            // Vérifier et formater les liens correctement
            let formattedSource = "Non disponible"; // Valeur par défaut

            if (pub.source_link && pub.source_link !== "non_disponible") {
               formattedSource = `<a href="${pub.source_link}" target="_blank" class="link-clickable">Click</a>`;
            } else {
               formattedSource = `<span class="link-unavailable">Non disponible</span>`;
            }


            let formattedLinks = "Non disponible"; // Valeur par défaut

           if (pub.lien && pub.lien !== "non_disponible") {
               formattedLinks = pub.lien.split(" | ").map(link => `
               <a href="${link}" target="_blank" class="link-clickable">Click</a>
               `).join(" | ");
            } else {
             formattedLinks = `<span class="link-unavailable">Non disponible</span>`;
             }
            
            let formattedPages = pub.nombre_pages ? pub.nombre_pages.replace(" | ", " / ") : "N/A";
    
           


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
            // Ajouter les écouteurs après le rendu
    addModalListeners();
    }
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

    fetchPublications();
});

  
function voirDetailsPublication(publicationId) {
    // Stocker l'ID de la publication dans le localStorage
    localStorage.setItem("publication_id", publicationId);
    
    // Rediriger vers la page "click_pub"
    window.location.href = `../click_pub/index.html?id=${publicationId}`;
}