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
                    console.log("userch",userch);
                    let photo="../../image/profile_default.png";
                    if(userch){
                    photo = userch.photo || "../../image/profile_default.png";    
                    } 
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
    function afficherOuNonDisponible(valeur, libelleParDefaut = "non disponible") {
        return valeur && valeur.trim() !== "" && valeur !== "non disponible" ? valeur : libelleParDefaut;
      }
      
      document.getElementById("chercheur-nom").innerText = afficherOuNonDisponible(chercheur.nom_complet);
      document.getElementById("chercheur-email").innerText = afficherOuNonDisponible(chercheur.mail);
      document.getElementById("chercheur-grade").innerText = afficherOuNonDisponible(chercheur.grade_recherche);
      document.getElementById("chercheur-qualite").innerText = afficherOuNonDisponible(chercheur.qualite);
      document.getElementById("chercheur-diplome").innerText = afficherOuNonDisponible(chercheur.diplome);
      document.getElementById("chercheur-etablissement").innerText = afficherOuNonDisponible(chercheur.etablissement_origine);
      document.getElementById("chercheur-hindex").innerText = afficherOuNonDisponible(chercheur.hindex);
      document.getElementById("chercheur-equipe").innerText = afficherOuNonDisponible(chercheur.equipe);
      document.getElementById("chercheur-tel").innerText = afficherOuNonDisponible(chercheur.tel);
    // Gestion des liens
    function isDisponible(valeur) {
        return valeur && valeur.trim() !== "" && valeur !== "non_disponible" && valeur !== "non disponible";
    }
    function updateLink(id, url) {
        const linkElement = document.getElementById(id);
        if (linkElement) {
            if (isDisponible(url)) {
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

    
    // Mise à jour des infos personnelles
        
         // Remplir les champs texte
         document.getElementById("nom_complet").value = chercheur.nom_complet || "non disponible";
         document.getElementById("email").value = chercheur.mail || "non disponible";
         document.getElementById("phone").value = chercheur.tel || "non disponible";
         document.getElementById("degree").value = chercheur.diplome || "non disponible";
         document.getElementById("university").value = chercheur.etablissement_origine || "non disponible";
         document.getElementById("quality").value = chercheur.qualite || "non disponible";
         document.getElementById("grade").value = chercheur.grade || "non disponible";
         document.getElementById("status").value = chercheur.statut || "non disponible";
         document.getElementById("team").value = chercheur.equipe || "non disponible";
         document.getElementById("dblpM").value = chercheur.url_dblp || "non disponible";
         document.getElementById("gsM").value = chercheur.url_scholar || "non disponible";
         document.getElementById("rgM").value = chercheur.url_researchgate || "non disponible";
         document.getElementById("personnelM").value = chercheur.url_personnel || "non disponible";
         // Remplir les champs numériques avec 0 si invalide
         document.getElementById("hindex").value = !isNaN(parseFloat(chercheur.hindex)) ? parseFloat(chercheur.hindex) : 0;

}



function voirDetailsPublication(publicationId) {
    // Stocker l'ID de la publication dans le localStorage
    localStorage.setItem("publication_id", publicationId);
    
    // Rediriger vers la page "click_pub"
    window.location.href = `../click_pub/index.html?id=${encodeURIComponent(publicationId)}`;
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
document.addEventListener("DOMContentLoaded", function () {
    const token = localStorage.getItem("accessToken");
    function sanitizeField(value) {
        if (!value) return "non_disponible";
      
        const cleaned = value
          .toLowerCase()
          .normalize("NFD").replace(/[\u0300-\u036f]/g, "") // supprime les accents
          .replace(/[^a-z]/g, ""); // garde que les lettres (supprime espaces, : , - etc.)
      
        return cleaned === "nondisponible" ? "non_disponible" : value.trim();
      }
    const modal = document.getElementById("profileModal");
    const openModalBtn = document.getElementById("edit-button");
    const closeModalBtn = document.querySelector(".close");

    // Fonction pour ouvrir la popup
    async function openModal() {
      modal.classList.add("active");
      document.body.classList.add("modal-open"); // Ajoute l'effet de flou
        
        
    }

    // Fonction pour fermer la popup
    function closeModal() {
      
        modal.classList.remove("active");
        document.body.classList.remove("modal-open"); // Enlève l'effet de flou
    }

    // Événements
    openModalBtn.addEventListener("click", openModal);
    closeModalBtn.addEventListener("click", closeModal);

    // Fermer la popup en cliquant en dehors du contenu
    window.addEventListener("click", function (event) {
        if (event.target === modal) {
            closeModal();
        }
    });

    // ▶️ 2. Gérer la popup de confirmation avant modification
  const saveButton = document.getElementById("saveProfile");
  const confirmationPopup = document.getElementById("confirmation-popup");
  const confirmYes = document.getElementById("confirm-yes");
  const confirmNo = document.getElementById("confirm-no");

  // Ouverture de la popup
 saveButton.addEventListener("click", function () {
    confirmationPopup.classList.remove("hidden", "popup-animate-out");
    confirmationPopup.classList.add("popup-animate-in");
  });
  
  // Fermeture sans confirmation
  confirmNo.addEventListener("click", function () {
    confirmationPopup.classList.remove("popup-animate-in");
    confirmationPopup.classList.add("popup-animate-out");
  
    // Attendre la fin de l’animation avant de cacher
    setTimeout(() => {
      confirmationPopup.classList.add("hidden");
    }, 300);
  });

  // Fermeture après confirmation
  confirmYes.addEventListener("click", async function () {
    confirmationPopup.classList.remove("popup-animate-in");
    confirmationPopup.classList.add("popup-animate-out");
  
    setTimeout(() => {
      confirmationPopup.classList.add("hidden");
    }, 300);
  
   
  
   const chercheurId=localStorage.getItem("chercheurId");
    const formData = {
      chercheur_id: chercheurId,
      nom_complet: sanitizeField(document.getElementById("nom_complet").value),
      mail: sanitizeField(document.getElementById("email").value),
      tel: sanitizeField(document.getElementById("phone").value),
      diplome: sanitizeField(document.getElementById("degree").value),
      etablissement_origine: sanitizeField(document.getElementById("university").value),
      qualite: sanitizeField(document.getElementById("quality").value),
      grade_recherche: sanitizeField(document.getElementById("grade").value),
      statut: sanitizeField(document.getElementById("status").value),
      hindex: sanitizeField(document.getElementById("hindex").value),
      equipe: sanitizeField(document.getElementById("team").value),
      url_dblp: sanitizeField(document.getElementById("dblpM").value),
      url_scholar: sanitizeField(document.getElementById("gsM").value),
      url_researchgate: sanitizeField(document.getElementById("rgM").value),
      url_personnel: sanitizeField(document.getElementById("personnelM").value)
    
    };

    try {
      const response = await fetch(`http://127.0.0.1:8000/api/chercheurs/${chercheurId}/edit/`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`
        },
        body: JSON.stringify(formData)
      });

      if (response.ok) {
        showToast("Modifications enregistrées avec succés ! ✅", "success");
        
        

      setTimeout(() => window.location.reload(), 1100);
 
      } else {
        const errorData = await response.json();
        console.error("Erreur de mise à jour :", errorData);
        showToast("Echec de l'enregistrement des modifications ❌", "error");      }
    } catch (error) {
      console.error("Erreur réseau :", error);
      showToast("Erreur réseau.Veuillez verifier votre connexion 😕", "warning");
    }

    
    
  });

});

function showToast(message, type = "info") {
    const toast = document.createElement("div");
    toast.classList.add("toast");

    // Style dynamique selon le type
    if (type === "success") toast.style.backgroundColor = "#28a745";
    if (type === "error") toast.style.backgroundColor = "#dc3545";
    if (type === "warning") toast.style.backgroundColor = "#ffc107";
    
    toast.innerText = message;

    const container = document.getElementById("toastContainer");
    container.appendChild(toast);

    // Auto remove après animation
    setTimeout(() => {
        toast.remove();
    }, 3000);
}