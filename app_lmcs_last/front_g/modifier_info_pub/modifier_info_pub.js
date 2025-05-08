//integration
document.addEventListener("DOMContentLoaded", async function () {
    function sanitizeField(value) {
        if (!value) return "non_disponible";
      
        const cleaned = value
          .toLowerCase()
          .normalize("NFD").replace(/[\u0300-\u036f]/g, "") // supprime les accents
          .replace(/[^a-z]/g, ""); // garde que les lettres (supprime espaces, : , - etc.)
      
        return cleaned === "nondisponible" ? "non_disponible" : value.trim();
      }
    const token = localStorage.getItem("accessToken");
    const role = localStorage.getItem("userRole");
    const params = new URLSearchParams(window.location.search);
    const publicationId = params.get("id");
    console.log("ID du chercheur récupéré :", publicationId);

    const rolesAutorises = ["assistant_niveau_2", "directeur"];

    if (!token || !rolesAutorises.includes(role)) {
        alert("Accès interdit.Veuilez vous connecter.");
        window.location.href = "../page_acceuil/acceuil.html"; 
        return;
    }
    if (!publicationId) {
        alert("ID de la publication manquant");
        return;
    }
  // 2️⃣ Charger les données de la publication
  
  let publication;
    try {
     const response = await fetch(`http://127.0.0.1:8000/api/publications/${publicationId}/`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (!response.ok) throw new Error("Erreur de chargement");
       publication = await response.json();
      console.log("ID du chercheur récupéré :", publication);

      // Remplir les champs du formulaire
      
      document.getElementById("pages").value = publication.nombre_pages || "non disponible";
      document.getElementById("volume").value = publication.volume || "non disponibe";
      document.getElementById("link").value = publication.lien || "non disponible";
      document.getElementById("year").value = publication.annee || "non disponible";
      document.getElementById("co-authors").value = publication.co_auteurs || "non disponible";
      document.getElementById("citations").value = publication.nombre_citations || "non disponible";
      document.getElementById("publisher").value = publication.editeur || "non disponible";
      document.getElementById("issue").value = publication.numero_parution || "non disponible";
      document.getElementById("source").value = publication.source_link || "non disponible";

    } catch (err) {
        console.error(err);
        alert("Impossible de charger les données.");
    }

  

 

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


    const formData = {
        chercheur_id: publication.chercheur_id,
        publication_id: publicationId,
        titre_publication: publication.titre_publication,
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
  
        const response = await fetch(`http://127.0.0.1:8000/api/publications/${publicationId}/`, {
            method: "PUT",
            headers: {
              "Content-Type": "application/json",
              "Authorization": `Bearer ${token}`,
            },
            body: JSON.stringify(formData),
          });

        if (response.ok) {
          showToast("Modifications enregistrées avec succés ! ✅", "success");
          setTimeout(() => {
            window.location.href = `../click_pub/index.html?id=${publicationId}`;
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
    window.location.href = `../click_pub/index.html?id=${publicationId}`;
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

//Fin integration

