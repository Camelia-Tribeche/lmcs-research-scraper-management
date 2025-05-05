document.addEventListener("DOMContentLoaded", async () => {
    // 1️⃣ Récupérer les paramètres de l'URL
   // const nomUser = localStorage.getItem("user-name") || "Utilisateur";
  
 // const emailUser = localStorage.getItem("user-email") || "emailUser@example.com";
 // const photoUser = localStorage.getItem("user-photo") || "../../image/profile_default.png";

  //document.getElementById("user-name").textContent = nomUser;
  //document.getElementById("user-email").textContent = emailUser;
//  document.getElementById("user-photo").src = photoUser;
   
    const editIcon = document.getElementById("edit-button");
    const params = new URLSearchParams(window.location.search);
    const userId = localStorage.getItem("userId");
    const token = localStorage.getItem("accessToken");
    const role = localStorage.getItem("userRole") || "Role inconnu";
    console.log("user_id=",userId);
    const chercheurId = params.get("id");
    
    if (!chercheurId) {
        console.error("Aucun ID de chercheur trouvé dans l'URL");
        return;
    }
     // Liste des rôles autorisés
const rolesAutorises = ["assistant_niveau_2", "directeur"];

if (rolesAutorises.includes(role) && editIcon) {
        editIcon.style.display = "inline-block";
        editIcon.addEventListener("click", () => {
            window.location.href = `../modifier_info_chercheur/index.html?id=${chercheurId}`;
        });
    }

    console.log("ID du chercheur récupéré :", chercheurId); // 🔍 Vérification

    // 2️⃣ Faire un appel à l'API Django pour récupérer les détails du chercheur
    fetch(`http://127.0.0.1:8000/api/chercheurs/${chercheurId}/`)
        .then(response => {
            if (!response.ok) {
                throw new Error(`Erreur HTTP : ${response.status}`);
            }
            return response.json();
        })
        .then(chercheur => {
            console.log("Données du chercheur :", chercheur); // 🔍 Vérification
            afficherChercheur(chercheur);
        })
        .catch(error => console.error("Erreur lors du chargement des données :", error));

        const resphoto = await fetch(`http://127.0.0.1:8000/api/users/?chercheur_id=${chercheurId}`);
                    if (!resphoto.ok) {
                        throw new Error(`Erreur fetch user chercheur_id=${chercheurId}`);
                    }
    
                    const userchercheur = await resphoto.json();
                    const userch = userchercheur[0];
                    const photo = userch.photo || "../../image/profile_default.png";     
            document.getElementById("photo-custom").src = photo;//custom
                 
        
  // ▶️ 3. Charger les publications du chercheur
  try {
    const pubResponse = await fetch(`http://127.0.0.1:8000/api/publications/?chercheur_id=${chercheurId}`, {
        
      });     
    if (!pubResponse.ok) throw new Error("Erreur lors du chargement des publications");

    const publications = await pubResponse.json();
    const publicationContainer = document.querySelector(".publication-list"); 
    publicationContainer.innerHTML = ""; // Nettoyage avant d'afficher

    if (publications.length === 0) {
        publicationContainer.innerHTML = "<p>Aucune publication disponible.</p>";
        return;
    }

    publications.forEach(pub => {
       // console.log("Publication récupérée :", pub);
        const pubItem = document.createElement("div");
        pubItem.classList.add("publication-item");
        pubItem.innerHTML = `
            <p class="publication-title">${pub.titre_publication}</p>
            <p class="publication-date">Année: ${pub.annee}</p>
            <a href="#" class="publication-more" onclick="voirDetailsPublication('${pub.publication_id}')">
                Voir plus
                <img src="../../image/voirpluspub.svg" alt="Voir plus" class="icon">
            </a>
        `;
        publicationContainer.appendChild(pubItem);
    });

  } catch (error) {
    console.error(error);
    alert("Impossible de charger les publications.");
  }      
});



// 3️⃣ Fonction pour afficher les informations sur la page
function afficherChercheur(chercheur) {
    document.getElementById("chercheur-nom").innerText = chercheur.nom_complet;
    document.getElementById("chercheur-email").innerText = chercheur.mail !== "non disponible" ? chercheur.mail : "Email non disponible";
    document.getElementById("chercheur-grade").innerText = chercheur.grade_recherche !== "non disponible" ? chercheur.grade_recherche : "non disponible";
    document.getElementById("chercheur-qualite").innerText = chercheur.qualite !== "non disponible" ? chercheur.qualite: "non disponible";
    document.getElementById("chercheur-diplome").innerText = chercheur.diplome !== "non disponible" ? chercheur.diplome : "non disponible";
    document.getElementById("chercheur-etablissement").innerText = chercheur.etablissement_origine !== "non disponible" ? chercheur.etablissement_origine : "non disponible";
    document.getElementById("chercheur-hindex").innerText = chercheur.hindex !== "non disponible" ? chercheur.hindex : "non disponible";
    document.getElementById("chercheur-equipe").innerText = chercheur.equipe !== "non disponible" ? chercheur.equipe : "non disponible";
    document.getElementById("chercheur-tel").innerText = chercheur.tel !== "non disponible" ? chercheur.tel : "non disponible";
   
    // Gestion des liens
    function updateLink(id, url) {
        const linkElement = document.getElementById(id);
        if (linkElement) {
            if (url && url !== "non_disponible") {
                linkElement.href = url;
                linkElement.style.color = ""; // Réinitialise la couleur
                linkElement.style.pointerEvents = "auto"; // Active le clic
                linkElement.style.opacity = "1"; // Remet l'opacité normale
            } else {
                linkElement.href = "#"; // Évite un lien cassé
                linkElement.style.color = "gray"; // Grise le texte
                linkElement.style.pointerEvents = "none"; // Désactive le clic
                linkElement.style.opacity = "0.5"; // Diminue la visibilité
            }
        } else {
            console.warn(`⚠️ Élément non trouvé : ${id}`);
        }
    }

    updateLink("chercheur-personnel", chercheur.url_personnel);
    updateLink("chercheur-dblp", chercheur.url_dblp);
    updateLink("chercheur-scholar", chercheur.url_scholar);
    updateLink("chercheur-rg", chercheur.url_researchgate);

    
    
}



function voirDetailsPublication(publicationId) {
    // Stocker l'ID de la publication dans le localStorage
    localStorage.setItem("publication_id", publicationId);
    
    // Rediriger vers la page "click_pub"
    window.location.href = `../click_pub/index.html?id=${publicationId}`;
}

/*Fin integration */


document.addEventListener('DOMContentLoaded', function() {
    // Système des publications
    const toggleButton = document.getElementById('toggleButton');
    const publicationContainer = document.querySelector('.publication-scroll-container');
    const publicationItems = document.querySelectorAll('.publication-item');
    
    // Nombre de publications à afficher
    const visibleItemsInitial = 4;
    const visibleItemsExpanded = 7;

    // Fonction pour afficher/cacher les publications
    function updatePublicationsVisibility(showMore) {
        publicationItems.forEach((item, index) => {
            if (showMore) {
                // Mode étendu - affiche jusqu'à 7 publications
                item.style.display = index < visibleItemsExpanded ? 'flex' : 'none';
            } else {
                // Mode réduit - affiche seulement 4 publications
                item.style.display = index < visibleItemsInitial ? 'flex' : 'none';
            }
        });
    }

    // Initialisation - affiche 4 publications par défaut
    updatePublicationsVisibility(false);
    publicationContainer.classList.remove('expanded');

    // Gestion du clic sur "Voir plus/moins"
    if (toggleButton && publicationContainer) {
        toggleButton.addEventListener('click', function(e) {
            e.preventDefault();
            
            const isExpanded = !publicationContainer.classList.contains('expanded');
            publicationContainer.classList.toggle('expanded');
            
            // Met à jour l'affichage des publications
            updatePublicationsVisibility(isExpanded);
            
            // Animation de l'icône
            const icon = this.querySelector('img');
            if (icon) {
                icon.style.transform = isExpanded ? 'rotate(180deg)' : 'rotate(0deg)';
            }
            
            // Changement du texte
            this.innerHTML = isExpanded 
                ? 'Voir moins <img src="../../image/voirplus.svg" alt="Icône Voir Moins" class="toggle-icon">' 
                : 'Voir plus <img src="../../image/voirplus.svg" alt="Icône Voir Plus" class="toggle-icon">';
        });
    }

    

   
});