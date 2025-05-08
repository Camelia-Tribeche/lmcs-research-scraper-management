let pub = null; // Variable pour stocker les détails de la publication
document.addEventListener("DOMContentLoaded", async function() {
    const token = localStorage.getItem("accessToken");
    const role = localStorage.getItem("userRole");

    // Afficher la sidebar appropriée
    showCorrectSidebar();

    
    const params = new URLSearchParams(window.location.search);
     const pubId = params.get("id");
    console.log("pubid=",pubId)
    const chercheurId=localStorage.getItem("chercheurId");
    // Affiche le bouton si l'utilisateur est une assistante_n2
    const editIcon = document.getElementById("edit-button");
    const openModalBtn = document.getElementById("upload-button");

    if (!pubId) {
        console.error("Aucun ID de publication trouvé dans l'URL");
        return;
    }
    

    console.log("ID de la pub récupéré :", pubId); // 🔍 Vérification

    const verif = await fetch(`http://127.0.0.1:8000/api/publications/${encodeURIComponent(pubId)}/`);
    if (!verif.ok) throw new Error("Erreur lors de la récupération des détails de la publication");

    const verifpub = await verif.json();
    // Liste des rôles autorisés
const rolesAutorisesModif = ["assistant_niveau_2", "directeur"];
const rolesAutorisesUpload = ["chercheur"];
console.log("Rôle:", role);
console.log("Chercheur ID LocalStorage:", chercheurId);
console.log("Chercheur ID Publication:", verifpub.chercheur_id);
console.log("Rôle autorisé modification:", rolesAutorisesModif.includes(role));
console.log("Rôle autorisé upload:", rolesAutorisesUpload.includes(role));
console.log("ID chercheur correspond:", verifpub.chercheur_id == chercheurId);

if (rolesAutorisesModif.includes(role) && editIcon) {
        editIcon.style.display = "inline-block";
        
    }
if (rolesAutorisesUpload.includes(role) && openModalBtn && verifpub.chercheur_id==chercheurId && chercheurId) {
    openModalBtn.style.display = "block";
    console.log("we found chercheurId");
    
    }


    // Charger les données de la publication
    try {
        const response = await fetch(`http://127.0.0.1:8000/api/publications/${pubId}/`);
        if(!response.ok) throw new Error("Erreur lors de la récupération des détails de la publication");

         pub = await response.json();

        console.log("Détails de la publication :", pub); // 🔍 Vérification
        
        // Mettre à jour les champs de la publication
        document.getElementById("publication-title").innerText = pub.titre_publication;
        document.getElementById("volume_display").innerText = pub.volume !== "non_disponible" ? pub.volume : "Non disponible";
        document.getElementById("nombre-pages").innerText = pub.nombre_pages !== "non_disponible" ? pub.nombre_pages : "Non disponible";
        document.getElementById("numero-parution").innerText = pub.numero_parution !== "non_disponible" ? pub.numero_parution : "Non disponible";
        document.getElementById("nombre-citations").innerText = pub.nombre_citations !== "non_disponible" ? pub.nombre_citations : "Non disponible";
        document.getElementById("annee").innerText = pub.annee !== "non_disponible" ? pub.annee : "Non disponible";
        document.getElementById("auteurs").innerText = pub.co_auteurs !== "non_disponible" ? pub.co_auteurs : "Non disponible";
        document.getElementById("editeur").innerText = pub.editeur !== "non_disponible" ? pub.editeur : "Non disponible";

        // Mettre à jour les liens
        function updateLink(id, url) {
            const linkElement = document.getElementById(id);
            if(linkElement) {
                if(url && url !== "non_disponible") {
                    linkElement.href = url;
                    linkElement.style.color = "";
                    linkElement.style.pointerEvents = "auto";
                    linkElement.style.opacity = "1";
                } else {
                    linkElement.href = "#";
                    linkElement.style.color = "gray";
                    linkElement.style.pointerEvents = "none";
                    linkElement.style.opacity = "0.5";
                    linkElement.textContent = "Non disponible";
                }
            }
        }

        updateLink("source-publication", pub.source_link);
        updateLink("lien-publication", pub.lien);
        updateLink("pdf-publication-link", pub.pub_pdf);

        // Afficher le bloc PDF si disponible
        if(pub.pub_pdf && pub.pub_pdf !== "non_disponible") {
            document.getElementById("pdf-publication-block").style.display = "block";
        }
        // Préremplir le formulaire
        document.getElementById("title").value = pub.titre_publication || "";
        document.getElementById("year").value = pub.annee !== "non_disponible" ? pub.annee : "";
        document.getElementById("co-authors").value = pub.co_auteurs !== "non_disponible" ? pub.co_auteurs : "";
        document.getElementById("pages").value = pub.nombre_pages !== "non_disponible" ? pub.nombre_pages : "";
        document.getElementById("volume").value = pub.volume !== "non_disponible" ? pub.volume : "";
        document.getElementById("link").value = pub.lien !== "non_disponible" ? pub.lien : "";
        document.getElementById("citations").value = pub.nombre_citations !== "non_disponible" ? pub.nombre_citations : "";
        document.getElementById("publisher").value = pub.editeur !== "non_disponible" ? pub.editeur : "";
        document.getElementById("issue").value = pub.numero_parution !== "non_disponible" ? pub.numero_parution : "";
        document.getElementById("source").value = pub.source_link !== "non_disponible" ? pub.source_link : "";

        // Charger les données de conf-journals
        const responseCF = await fetch(`http://127.0.0.1:8000/api/conf-journals/?pub_id=${pubId}`);
        if(responseCF.ok) {
            const CFlist = await responseCF.json();
            if(CFlist.length > 0) {
                const CF = CFlist[0];
                document.getElementById("nomS").innerText = CF.nom !== "non_disponible" ? CF.nom : "Non disponible";
                document.getElementById("typeS").innerText = CF.type !== "non_disponible" ? CF.type : "Non disponible";
                document.getElementById("themeS").innerText = CF.thematique !== "non_disponible" ? CF.thematique : "Non disponible";
                document.getElementById("scopeS").innerText = CF.scope !== "non_disponible" ? CF.scope : "Non disponible";
                document.getElementById("lieuS").innerText = CF.lieu !== "non_disponible" ? CF.lieu : "Non disponible";
                document.getElementById("periodeS").innerText = CF.periode !== "non_disponible" ? CF.periode : "Non disponible";
                document.getElementById("periodiciteS").innerText = CF.periodicite !== "non_disponible" ? CF.periodicite : "Non disponible";
            }
        }

        // Charger les classements
        const responsePC = await fetch(`http://127.0.0.1:8000/api/pubclassement/?pub_id=${pubId}`);
        if(responsePC.ok) {
            const pubClass = await responsePC.json();
            const container = document.getElementById("classements-container");
            
            if(container) {
                if(pubClass.length === 0) {
                    container.innerHTML = `<p>Aucun classement disponible pour cette publication.</p>`;
                } else {
                    container.innerHTML = "";
                    pubClass.forEach(cl => {
                        const div = document.createElement("div");
                        div.className = "selon";
                        div.innerHTML = `
                            <h3>${cl.classement_nom}</h3>
                            <div class="info-item">
                                <span class="info-label">${cl.classement_nom} :</span>
                                <span class="info-value">${cl.classement || "Non disponible"}</span>
                            </div>
                            <div class="info-item">
                                <span class="info-label">Lien classement :</span>
                                <a href="${cl.lien_classement || "#"}" class="info-link" target="_blank">${cl.lien_classement ? "Voir" : "Lien indisponible"}</a>
                            </div>
                        `;
                        container.appendChild(div);
                    });
                }
            }
        }
    } catch(error) {
        console.error("Erreur lors du chargement de la publication :", error);
        showToast("Impossible de charger les informations de la publication.", "error");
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
  
    const pubId = new URLSearchParams(window.location.search).get("id");
    
    const formData = {
        chercheur_id: pub.chercheur_id,
        publication_id: pubId,
        titre_publication: pub.titre_publication,
        annee: sanitizeField(document.getElementById("year").value),
        co_auteurs: sanitizeField(document.getElementById("co-authors").value),
        nombre_pages: sanitizeField(document.getElementById("pages").value),
        volume: sanitizeField(document.getElementById("volume").value),
        lien: sanitizeField(document.getElementById("link").value),
        nombre_citations: sanitizeField(document.getElementById("citations").value),
        editeur: sanitizeField(document.getElementById("publisher").value),
        numero_parution: sanitizeField(document.getElementById("issue").value),
        source_link: sanitizeField(document.getElementById("source").value)
    };

    try {
        const response = await fetch(`http://127.0.0.1:8000/api/publications/${pubId}/`, {
            method: "PUT",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },
            body: JSON.stringify(formData)
        });

        if (response.ok) {
            showToast("Modifications enregistrées avec succès ! ✅", "success");
            setTimeout(() => window.location.reload(), 1100);
        } else {
            const errorData = await response.json();
            console.error("Erreur de mise à jour :", errorData);
            showToast("Échec de l'enregistrement des modifications ❌", "error");
        }
    } catch (error) {
        console.error("Erreur réseau :", error);
        showToast("Erreur réseau. Veuillez vérifier votre connexion 😕", "warning");
    }
});
});

document.addEventListener("DOMContentLoaded", function () {
    const token = localStorage.getItem("accessToken");
    const modal = document.getElementById("upload-modal"); // Changé de profileModal à upload-modal
    const openModalBtn = document.getElementById("upload-button");
    const closeModalBtn = document.querySelector(".close-upload"); // Changé de .close à .close-upload

    // Fonction pour ouvrir la popup
    async function openModal() {
        modal.classList.add("active");
        document.body.classList.add("modal-open");
    }

    // Fonction pour fermer la popup
    function closeModal() {
        modal.classList.remove("active");
        document.body.classList.remove("modal-open");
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
const confirmationPopup = document.getElementById("upload-confirmation-popup"); // Changé de confirmation-popup à upload-confirmation-popup
const confirmYes = document.getElementById("confirm-upload-yes"); // Changé de confirm-yes à confirm-upload-yes
const confirmNo = document.getElementById("confirm-upload-no"); // Changé de confirm-no à confirm-upload-no
const submitBtn = document.getElementById("submit-pdf");
// Ouverture de la popup
submitBtn.addEventListener("click", function () {
    confirmationPopup.classList.remove("hidden", "popup-animate-out");
    confirmationPopup.classList.add("popup-animate-in");
});

// Fermeture sans confirmation
confirmNo.addEventListener("click", function () {
    confirmationPopup.classList.remove("popup-animate-in");
    confirmationPopup.classList.add("popup-animate-out");
    setTimeout(() => {
        confirmationPopup.classList.add("hidden");
    }, 300);
});
let selectedPdf = null;
const pdfInput = document.getElementById("pdf-file");
const pdfFileName = document.getElementById("pdf-file-name");

pdfInput.addEventListener("change", function(e) {
    if (e.target.files.length > 0) {
        selectedPdf = e.target.files[0];
        pdfFileName.textContent = selectedPdf.name;
        submitBtn.disabled = false;
    } else {
        selectedPdf = null;
        pdfFileName.textContent = "Aucun fichier sélectionné";
        submitBtn.disabled = true;
    }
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
        const response = await fetch(`http://127.0.0.1:8000/api/publications/${encodeURIComponent(pub.publication_id)}/upload-pdf/`, {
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
            document.body.classList.remove("modal-open");

            setTimeout(() => {
                confirmationPopup.classList.add("hidden");
            }, 300);

            setTimeout(() => window.location.reload(), 700);
        } else {
            const err = await response.json();
            console.error(err);
            showToast(err.error || "Erreur lors de l'enregistrement ❌", "error");
        }
    } catch (err) {
        console.error("Erreur :", err);
        showToast("Erreur réseau 😕", "warning");
    }
});
});
      


function showToast(message, type = "info") {
    const toast = document.createElement("div");
    toast.classList.add("toast");

    if(type === "success") toast.style.backgroundColor = "#28a745";
    if(type === "error") toast.style.backgroundColor = "#dc3545";
    if(type === "warning") toast.style.backgroundColor = "#ffc107";
    
    toast.innerText = message;

    const container = document.getElementById("toastContainer");
    container.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 3000);
}

function showCorrectSidebar() {
    const role = localStorage.getItem("userRole");
    const token = localStorage.getItem("accessToken");
    const mainContent = document.querySelector('.main-content');
    const sidebars = {
        "chercheur": "sidebarchercheur",
        "assistant_niveau_2": "sidebar1", 
        "admin": "sidebaradmin",
        "directeur": "sidebardirecteur"
    };

    // Masquer toutes les sidebars par défaut
    document.querySelectorAll('.sidebar').forEach(sidebar => {
        sidebar.style.display = 'none';
    });

    // Si l'utilisateur a un rôle valide, afficher la sidebar correspondante
    if (!token){
        mainContent.style.marginLeft = '0';
    }
        else{
        const sidebar = document.getElementById(sidebars[role]);
        if (sidebar) {
            sidebar.style.display = 'flex';
        }
    }
    // Si pas de rôle (visiteur), aucune sidebar ne sera affichée
}