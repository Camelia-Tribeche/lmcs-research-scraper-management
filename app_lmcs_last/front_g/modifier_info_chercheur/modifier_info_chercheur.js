document.addEventListener("DOMContentLoaded", async function () {
    function sanitizeField(value) {
        if (!value) return "non_disponible";
      
        const cleaned = value
          .toLowerCase()
          .normalize("NFD").replace(/[\u0300-\u036f]/g, "") // supprime les accents
          .replace(/[^a-z]/g, ""); // garde que les lettres (supprime espaces, : , - etc.)
      
        return cleaned === "nondisponible" ? "non_disponible" : value.trim();
      }
    const form = document.querySelector(".edit-form");
    const imageInput = document.getElementById("profilePicture");
    const imagePreview = document.getElementById("imagePreview");
    const token = localStorage.getItem("accessToken");
    const role = localStorage.getItem("userRole");
    
    const rolesAutorises = ["assistant_niveau_2", "directeur"];

    if (!token || !rolesAutorises.includes(role)) {
        alert("Accès interdit.Veuilez vous connecter.");
        window.location.href = "../page_acceuil/acceuil.html"; 
        return;
    }

   
    // 1️⃣ Récupérer l'ID du chercheur depuis l'URL
    const urlParams = new URLSearchParams(window.location.search);
    const chercheurId = urlParams.get("id");

    if (!chercheurId) {
        alert("Aucun chercheur sélectionné");
        window.location.href = "../info_chercheur/index.html";
        return;
    }

    // 2️⃣ Charger les données du chercheur
    async function chargerInfosChercheur() {
        try {
            const response = await fetch(`http://127.0.0.1:8000/api/chercheurs/${chercheurId}/`);

            if (!response.ok) throw new Error("Erreur lors du chargement des données");

            const chercheur = await response.json();

            // Remplir les champs texte avec "non disponible" si vide
            document.getElementById("name").value = chercheur.nom_complet || "non disponible";
            document.getElementById("institution").value = chercheur.etablissement_origine || "non disponible";
            document.getElementById("qualite").value = chercheur.qualite || "non disponible";
            document.getElementById("grade").value = chercheur.grade || "non disponible";
            document.getElementById("statut").value = chercheur.statut || "non disponible";
            document.getElementById("equipe").value = chercheur.equipe || "non disponible";
            document.getElementById("diploma").value = chercheur.diplome || "non disponible";

            // Remplir les champs numériques avec 0 si invalide
            document.getElementById("hindex").value = !isNaN(parseFloat(chercheur.hindex)) ? parseFloat(chercheur.hindex) : 0;

            // Remplir les champs email et URL avec "" si vide
            document.getElementById("email").value = chercheur.mail || "non disponible";
            document.getElementById("phone").value = chercheur.tel || "non disponible";
            document.getElementById("dblp").value = chercheur.url_dblp || "non disponible";
            document.getElementById("scholar").value = chercheur.url_scholar || "non disponible";
            document.getElementById("researchgate").value = chercheur.url_researchgate || "non disponible";
            document.getElementById("website").value = chercheur.url_personnel || "non disponible";

            const resphoto = await fetch(`http://127.0.0.1:8000/api/users/?chercheur_id=${chercheur.chercheur_id}`);
                    if (!resphoto.ok) {
                        throw new Error(`Erreur fetch user chercheur_id=${chercheur.chercheur_id}`);
                    }
    
                    const userchercheur = await resphoto.json();
                    const userch = userchercheur[0];
                    const photo = userch?.photo || "../../image/profile_default.png";     
            document.getElementById("photo-custom").src = photo;//custom

            // Mettre à jour l'image de profil
           // if (chercheur.photo_profil) {
             //   imagePreview.src = chercheur.photo_profil;
           // }

             
        } catch (error) {
            console.error(error);
            alert("Impossible de charger les informations du chercheur");
        }
    }

    await chargerInfosChercheur();

    // 3️⃣ Gérer l'affichage de la nouvelle image
    //imageInput.addEventListener("change", function (event) {
    //    const file = event.target.files[0];
     //   if (file) {
       //     const reader = new FileReader();
         //   reader.onload = function (e) {
           //     imagePreview.src = e.target.result;
          //  };
          //  reader.readAsDataURL(file);
       // }
    //});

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
  
   
    const formData = new FormData();
    formData.append("nom_complet", sanitizeField(document.getElementById("name").value));
        formData.append("mail", sanitizeField(document.getElementById("email").value));
        formData.append("tel", sanitizeField(document.getElementById("phone").value));
        formData.append("diplome", sanitizeField(document.getElementById("diploma").value));
        formData.append("etablissement_origine", sanitizeField(document.getElementById("institution").value));
        formData.append("qualite", sanitizeField(document.getElementById("qualite").value));
        formData.append("grade_recherche", sanitizeField(document.getElementById("grade").value));
        formData.append("statut", sanitizeField(document.getElementById("statut").value));
        formData.append("equipe", sanitizeField(document.getElementById("equipe").value));
        formData.append("hindex", sanitizeField(document.getElementById("hindex").value));
        
        formData.append("url_dblp", sanitizeField(document.getElementById("dblp").value));
        formData.append("url_scholar", sanitizeField(document.getElementById("scholar").value));
        formData.append("url_researchgate", sanitizeField(document.getElementById("researchgate").value));
        formData.append("url_personnel", sanitizeField(document.getElementById("website").value));
        formData.append("chercheur_id", chercheurId);

        // Ajouter la photo de profil si un fichier a été sélectionné
        //if (imageInput.files.length > 0) {
         //   formData.append("photo_profil", imageInput.files[0]);
        //}
    try {
      console.log("➡️ Données envoyées :", formData);
      console.log("➡️ URL cible :", `http://127.0.0.1:8000/api/chercheurs/${chercheurId}/edit/`);

      const response = await fetch(`http://127.0.0.1:8000/api/chercheurs/${chercheurId}/edit/`, {
        method: "PUT",
        headers: {
          "Authorization": `Bearer ${token}`,
        },
        body: formData
      });

      if (response.ok) {
        showToast("Modifications enregistrées avec succés ! ✅", "success");
        setTimeout(() => {
          window.location.href = `../info_chercheur/index.html?id=${chercheurId}`;
      }, 2000);
      } else {
        const errorData = await response.json();
        console.error("Erreur de mise à jour :", errorData);
        showToast("Echec de l'enregistrement des modifications ❌", "error");      }
    } catch (error) {
      console.error("Erreur réseau :", error);
      showToast("Erreur réseau.Veuillez verifier votre connexion 😕", "warning");
    }
  });

    // 🔹 5️⃣ Gestion du bouton annuler
    document.querySelector(".cancel-button").addEventListener("click", function () {
        window.location.href = `../info_chercheur/index.html?id=${chercheurId}`;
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