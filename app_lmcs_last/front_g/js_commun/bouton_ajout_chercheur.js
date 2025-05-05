document.addEventListener("DOMContentLoaded", function () {
    // Sélection du bouton "Ajouter Chercheur" et de la modale
    const addResearcherBtn = document.getElementById("addChercheurBtn");
    const addChercheurModal = document.getElementById("addChercheurModal");
    const chercheurForm = document.getElementById("chercheurForm");
    const cancelBtn = document.querySelector(".btn-cancel");

    // Ouvrir la modale
    addResearcherBtn.addEventListener("click", function () {
        openModal(addChercheurModal);
    });

    cancelBtn.addEventListener("click", function () {
        closeModal();
    });
    // Fermer la modale
    function closeModal() {
        addChercheurModal.classList.add('hidden');
    }

    // Ouvrir la modale
    function openModal(modal) {
        modal.classList.remove('hidden');
    }

    // Gérer la soumission du formulaire
    chercheurForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const token = localStorage.getItem("accessToken");

        // Récupérer les valeurs du formulaire
        const nom = document.getElementById("nom").value.trim();
        const prenom = document.getElementById("prenom").value.trim();
        const emailPro = document.getElementById("email").value.trim();
        const numTel = document.getElementById("telephone").value.trim();
        const grade = document.getElementById("grade").value.trim();
        const diplome = document.getElementById("diplome").value.trim();
        const etablissement = document.getElementById("etablissement").value.trim();
        const equipe = document.getElementById("equipe").value.trim();

        // Validation des champs obligatoires
        if (!nom || !prenom || !emailPro  || !grade || !diplome || !etablissement) {
            showModal("Veuillez remplir tous les champs obligatoires.")
            return;
          }
        
          try {
            // Récupération des chercheurs existants
            const checkResponse = await fetch(`http://127.0.0.1:8000/api/chercheurs/`, {
              method: "GET",
              headers: { "Authorization": "Bearer " + token }
            });
        
            const chercheurs = await checkResponse.json();
            console.log("chercheurs",chercheurs);
            // Fonction utilitaire pour normaliser une chaîne (supprimer les caractères spéciaux et mettre en minuscule)
            function normalize(str) {
              return str.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f\s\W_]+/g, "");
            }
        
            const nomPrenomConcat1 = normalize(prenom + nom);
            const nomPrenomConcat2 = normalize(nom + prenom);
        
            // Chercheur existant ?
            const chercheurExist = chercheurs.find(c => {
              const fullNameNormalized = normalize(c.nom_complet);
              return fullNameNormalized === nomPrenomConcat1 || fullNameNormalized === nomPrenomConcat2;
            });
        
            if (chercheurExist) {
              showModal("ℹ️ Ce chercheur existe déjà .");
              setTimeout(hideModal, 5000); 
              console.log("ℹ️ Chercheur déjà existant :", chercheurExist);
              return;
            }
            showModal("Veuillez patienter, scraping en cours...");
      
            // Ajout du nouveau chercheur
            const createResponse = await fetch("http://127.0.0.1:8000/api/chercheurs/create/", {
              method: "POST",
              headers: {
                "Content-Type": "application/json",
                "Authorization": "Bearer " + token
              },
              body: JSON.stringify({
                nom_complet: `${prenom} ${nom}`,
                mail: emailPro,
                tel: numTel,
                diplome: diplome,
                etablissement_origine: etablissement,
                grade_recherche: grade,
                equipe: equipe
              })
            });
        
            if (!createResponse.ok) {
              showModal("Une erreur est survenue.");
              setTimeout(hideModal, 2000); 
              console.error("❌ Erreur API Chercheur :", createResponse.status, await createResponse.text());
              return;
            }
        
            const newChercheur = await createResponse.json();
            showModal("✅ Chercheur créé avec succès !");
            setTimeout(hideModal,5000); 
            console.log("✅ Chercheur ajouté :", newChercheur);
        
          } catch (error) {
            console.error("❌ Erreur :", error);
            alert(error.message);
          }
    });

    // Affichage de la modale
    function showModal(message) {
        document.getElementById("modalMessage").textContent = message;
        document.getElementById("loadingModal").style.display = "block";
    }

    // Cacher la modale
    function hideModal() {
        document.getElementById("loadingModal").style.display = "none";
    }
    function normalize(str) {
      return str.normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/\s+/g, "").toLowerCase();
    }
    
});
