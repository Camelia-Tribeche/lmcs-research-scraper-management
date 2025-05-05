document.addEventListener("DOMContentLoaded", function () {
    // Sélection du bouton "Ajouter Chercheur" et de la modale
    const addAssistantBtn= document.getElementById("addAssistantBtn");
    const addAssistantModal = document.getElementById("addAssistantModal");
    const assistantForm = document.getElementById("assistantForm");
    const cancelBtn = document.querySelector(".btn-cancelAs");

    // Ouvrir la modale
    addAssistantBtn.addEventListener("click", function () {
        openModal(addAssistantModal);
    });

    cancelBtn.addEventListener("click", function () {
        closeModal();
    });
    // Fermer la modale
    function closeModal() {
        addAssistantModal.classList.add('hidden');
    }

    // Ouvrir la modale
    function openModal(modal) {
        modal.classList.remove('hidden');
    }
    console.log("assistant form",assistantForm);
    // Gérer la soumission du formulaire
    assistantForm.addEventListener("submit", async function (event) {
        console.log("Formulaire soumis !");

        event.preventDefault();

        const token = localStorage.getItem("accessToken");

        // Récupérer les valeurs du formulaire
        const nom = document.getElementById("nomAssist").value.trim();
        const prenom = document.getElementById("prenomAssist").value.trim();
        const numero = document.getElementById("telephoneAssist").value.trim();
        const niveau = document.getElementById("niveau").value;

        // Validation des champs obligatoires
        if (!nom || !prenom || !niveau) {
            showModal("Veuillez remplir tous les champs obligatoires.")
            return;
          }
        
          // Convertir le niveau en valeur attendue par l'API
    let role = "";
    if (niveau === "Assistant(e) Niveau 1") {
        role = "assistant_niveau_1";
    } else if (niveau === "Assistant(e) Niveau 2") {
        role = "assistant_niveau_2";
    }

    // Vérifier si le rôle est valide
    if (!role) {
        showModal("Veuillez sélectionner un niveau d'assistance valide.");
        return;
    }

    // Ajouter un champ password temporaire (ex: un mot de passe par défaut)
    const password = `${nom}${prenom}_password`;
    const email = `${nom}${prenom}@lmcs.dz`;  // Génère l'email


    // Construction de l'objet à envoyer
    const formData = {
        last_name: nom,
        first_name: prenom,
        email: email,
        num_tel: numero,
        role: role,
        password: password
    };
showModal("Veuillez patienter , création en cours...");
    console.log("Données envoyées :", formData);

    try {
        const response = await fetch("http://127.0.0.1:8000/api/users/create/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": "Bearer " + localStorage.getItem("accessToken") // 🔴 Assure-toi que le token est stocké
            },
            body: JSON.stringify(formData)
        });

        const result = await response.json();
        if (response.ok) {
            showModal("✅Compte assistante créé avec succès.");
            setTimeout(hideModal,5000);
        } else {
            showModal("Une erreur est survenue .");
            setTimeout(hideModal,5000);
            console.error("Erreur :", result);
            alert("Erreur : " + JSON.stringify(result));
        }
    } catch (error) {
        console.error("Erreur réseau :", error);
        alert("Erreur de connexion au serveur.");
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
});
