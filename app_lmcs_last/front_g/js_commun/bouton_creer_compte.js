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
console.log("chercheurForm",chercheurForm);
    // Gérer la soumission du formulaire
    chercheurForm.addEventListener("submit", async function (event) {
        event.preventDefault();

        const token = localStorage.getItem("accessToken");

        // Récupérer les valeurs du formulaire
        const nom = document.getElementById("nom").value.trim();
        const prenom = document.getElementById("prenom").value.trim();
        const numTel = document.getElementById("telephone").value.trim();
    
        // Validation des champs obligatoires
        if (!nom || !prenom ) {
            showModal("Veuillez remplir tous les champs obligatoires.")
            return;
          }
        
          try {
            // Récupérer la liste des chercheurs
            const chercheursResponse = await fetch("http://127.0.0.1:8000/api/chercheurs/", {
                method: "GET",
                headers: { "Authorization": "Bearer " + token }
            });
    
            const chercheurs = await chercheursResponse.json();
            const nomPrenomConcat1 = normalize(prenom + nom);
            const nomPrenomConcat2 = normalize(nom + prenom);
            
            // Chercheur existant ?
            const chercheur = chercheurs.find(c => {
                const fullNameNormalized = normalize(c.nom_complet);
                return fullNameNormalized === nomPrenomConcat1 || fullNameNormalized === nomPrenomConcat2;
            });
            
            if (!chercheur) {
                showModal("❌ Chercheur introuvable, veuillez le créer d'abord.");
                return;
            }
            
    
            // Chercheur trouvé → création compte utilisateur
           showModal("Chercheur trouvé, création du compte...");
    
            const loginEmail = `${nom}${prenom}@lmcs.dz`.toLowerCase();
            const password = `${nom}${prenom}_password`.toLowerCase();
    
            const userResponse = await fetch("http://127.0.0.1:8000/api/users/create/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": "Bearer " + token
                },
                body: JSON.stringify({
                    first_name: prenom,
                    last_name: nom,
                    email: loginEmail,
                    num_tel: numTel,
                    role: "chercheur",
                    chercheur_id: chercheur.chercheur_id,
                    password: password
                })
            });
    
            if (!userResponse.ok) {
                console.error("❌ Erreur API :", userResponse.status, await userResponse.text());
                showModal( "❌ Erreur lors de la création du compte.");
                return;
            }
    
            const newUser = await userResponse.json();
            console.log("✅ Utilisateur créé :", newUser);
    
            showModal("✅ Compte chercheur créé avec succès !");
            setTimeout(hideModal, 5000);
    
        } catch (error) {
            console.error("❌ Erreur :", error);
            showModal("❌ Une erreur est survenue : " + error.message);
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
