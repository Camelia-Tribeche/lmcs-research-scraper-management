document.addEventListener("DOMContentLoaded", async function () {
    const role = localStorage.getItem("role") || "Role inconnu";
    const params = new URLSearchParams(window.location.search);
    const pubId = params.get("id");
    // Affiche le bouton si l'utilisateur est une assistante_n2
    const editIcon = document.getElementById("edit-button");
    const openModalBtn = document.getElementById("upload-button");


    // Liste des rôles autorisés
const rolesAutorisesModif = ["assistant_niveau_2", "directeur"];
const rolesAutorisesUpload = ["chercheur"];

if (rolesAutorisesModif.includes(role) && editIcon) {
        editIcon.style.display = "inline-block";
        editIcon.addEventListener("click", () => {
            window.location.href = `../modifier_info_pub/index.html?id=${pubId}`;
        });
    }
if (rolesAutorisesUpload.includes(role) && openModalBtn) {
    openModalBtn.style.display = "inline-block";
    
    }

    
    if (!pubId) {
        console.error("Aucun ID de publication trouvé dans l'URL");
        return;
    }
    

    console.log("ID de la pub récupéré :", pubId); // 🔍 Vérification
    
        //table publication
    try {
        const response = await fetch(`http://127.0.0.1:8000/api/publications/${pubId}/`);
        if (!response.ok) throw new Error("Erreur lors de la récupération des détails de la publication");

        const pub = await response.json();
        console.log("Données reçues :", pub);

        document.getElementById("publication-title").innerText = pub.titre_publication ;
        document.getElementById("volume").innerText = pub.volume !== "non_disponible" ? pub.volume : "Email non disponible";
        document.getElementById("nombre-pages").innerText = pub.nombre_pages !== "non_disponible" ? pub.nombre_pages : "non disponible";
        document.getElementById("numero-parution").innerText = pub.numero_parution !== "non_disponible" ? pub.numero_parution: "non disponible";
        document.getElementById("nombre-citations").innerText = pub.nombre_citations !== "non_disponible" ? pub.nombre_citations : "non disponible";
        document.getElementById("annee").innerText = pub.annee !== "non_disponible" ? pub.annee : "non disponible";
        document.getElementById("auteurs").innerText = pub.co_auteurs !== "non_disponible" ? pub.co_auteurs : "non disponible";
        document.getElementById("editeur").innerText = pub.editeur !== "non_disponible" ? pub.editeur : "non disponible";

          
        // Gestion des liens
        function updateLink(id, url) {
            const linkElement = document.getElementById(id);
            if (linkElement) {
                if (url && url !== "non_disponible" ) {
                    linkElement.href = url;
                    linkElement.style.color = ""; // Réinitialise la couleur
                    linkElement.style.pointerEvents = "auto"; // Active le clic
                    linkElement.style.opacity = "1"; // Remet l'opacité normale
                } else {
                    linkElement.href = "#"; // Évite un lien cassé
                    linkElement.style.color = "gray"; // Grise le texte
                    linkElement.style.pointerEvents = "none"; // Désactive le clic
                    linkElement.style.opacity = "0.5"; // Diminue la visibilité
                    linkElement.textContent="non disponible";
                }
            } else {
                console.warn(`⚠️ Élément non trouvé : ${id}`);
            }
        }
    
        updateLink("source-publication", pub.source_link);
        updateLink("lien-publication", pub.lien);
        updateLink("pdf-publication-link", pub.pub_pdf);
        
///////////////////////////////////////////CONFS_JOURNALS////////////////////////
console.log("Publication ID pour conf-journals :", pubId);
        const responseCF = await fetch(`http://127.0.0.1:8000/api/conf-journals/?pub_id=${pubId}`);
        if (!responseCF.ok) throw new Error("Erreur lors de la récupération des infos de la table conf_journal");

        const CFlist = await responseCF.json();
        console.log("Données reçues confjournal :", CFlist);
        
        if (CFlist.length === 0) {
            console.warn("Aucune source conf_journal trouvée pour cette publication.");
        } else {
            const CF = CFlist[0]; // 👈 Prend le premier objet du tableau
        
            document.getElementById("nomS").innerText = CF.nom !== "non_disponible" ? CF.nom : "non disponible";
            document.getElementById("typeS").innerText = CF.type !== "non_disponible" ? CF.type : "non disponible";
            document.getElementById("themeS").innerText = CF.thematique !== "non_disponible" ? CF.thematique : "non disponible";
            document.getElementById("scopeS").innerText = CF.scope !== "non_disponible" ? CF.scope : "non disponible";
            document.getElementById("lieuS").innerText = CF.lieu !== "non_disponible" ? CF.lieu : "non disponible";
            document.getElementById("periodeS").innerText = CF.periode !== "non_disponible" ? CF.periode : "non disponible";
            document.getElementById("periodiciteS").innerText = CF.periodicite !== "non_disponible" ? CF.periodicite : "non disponible";
        }
        
        
          
 ////////////////////////////////////////////////////////////////////////////////

       
 const responsePC = await fetch(`http://127.0.0.1:8000/api/pubclassement/?pub_id=${pubId}`);
    if (!responsePC.ok) throw new Error("Erreur lors de la récupération des infos de la table pub_classement");

    const pubClass = await responsePC.json();
    console.log("Données reçues pub_class :", pubClass);

    const container = document.getElementById("classements-container"); 

    if (!container) {
        console.warn("⚠️ Élément #classements-container non trouvé dans le HTML");
        return;
    }

    if (pubClass.length === 0) {
        container.innerHTML = `<p>Aucun classement disponible pour cette publication.</p>`;
    } else {
        pubClass.forEach(cl => {
            const div = document.createElement("div");
            div.className = "selon";
            div.innerHTML = `
                <h3>${cl.classement_nom}</h3>
                <div class="info-item">
                    <span class="info-label">${cl.classement_nom} :</span>
                    <span class="info-value">${cl.classement || "non disponible"}</span>
                </div>
                <div class="info-item">
                    <span class="info-label">Lien classement :</span>
                    <a href="${cl.lien_classement || "#"}" class="info-link" target="_blank">${cl.lien_classement ? "Voir" : "Lien indisponible"}</a>
                </div>
            `;
            container.appendChild(div);
        });
    }

} catch (error) {
    console.error("Erreur lors du chargement de la publication :", error);
    alert("Impossible de charger les informations de la publication.");
}
});


document.addEventListener("DOMContentLoaded", function () {
    const modal = document.getElementById("profileModal");
    const openModalBtn = document.getElementById("upload-button");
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
});

document.addEventListener("DOMContentLoaded", () => {
    const role = localStorage.getItem("role") || "Role inconnu";
    const params = new URLSearchParams(window.location.search);
    const pubId = params.get("id");
    const token = localStorage.getItem("token");
    const pdfInput = document.getElementById("pdf-file");
    const pdfFileName = document.getElementById("pdf-file-name");
    const submitBtn = document.getElementById("submit-pdf");
    const modal = document.getElementById("profileModal");
  
    let selectedPdf = null;
  
    pdfInput.addEventListener("change", () => {
      const file = pdfInput.files[0];
      if (file) {
        selectedPdf = file;
        pdfFileName.textContent = file.name;
        submitBtn.disabled = false;
      }
    });

    // ▶️ 2. Gérer la popup de confirmation avant modification
  
  const confirmationPopup = document.getElementById("confirmation-popup");
  const confirmYes = document.getElementById("confirm-yes");
  const confirmNo = document.getElementById("confirm-no");

  // Ouverture de la popup
  submitBtn.addEventListener("click", function () {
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

    if (!selectedPdf) return;

    
    const formData = new FormData();
    formData.append("pub_pdf", selectedPdf);

    try {
        const response = await fetch(`http://127.0.0.1:8000/api/publications/${pubId}/upload-pdf/`, {
          method: "POST",
          headers: {
            "Authorization": `Bearer ${token}`
          },
          body: formData
        });
  
        if (response.ok) {
          showToast("PDF enregistré avec succès ✅", "success");
          pdfFileName.textContent = "Aucun fichier sélectionné";
          pdfInput.value = null;
          selectedPdf = null;
          submitBtn.disabled = true;
          confirmationPopup.classList.remove("popup-animate-in");
          confirmationPopup.classList.add("popup-animate-out");
          modal.classList.remove("active");
          document.body.classList.remove("modal-open"); // Enlève l'effet de flou
  
          // Attendre la fin de l’animation avant de cacher
          setTimeout(() => {
            confirmationPopup.classList.add("hidden");
         }, 300);

         setTimeout(() => window.location.reload(), 700);
        } else {
          const err = await response.json();
          console.error(err);
          showToast(err.error || "Erreur lors de l'enregistrement ❌", "error");
        }
      }catch (err) {
        console.error("Erreur :", err);
        showToast("Erreur réseau 😕", "warning");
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
  