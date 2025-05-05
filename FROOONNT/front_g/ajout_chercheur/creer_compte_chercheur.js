function normalize(str) {
    return str.toLowerCase().replace(/\s+/g, '');
}
document.querySelector(".form").addEventListener("submit", async function (event) {
    event.preventDefault();

    const token = localStorage.getItem("accessToken");

    const nom = document.getElementById("nom").value.trim();
    const prenom = document.getElementById("prenom").value.trim();
    const numTel = document.querySelector("input[name='Numéro']").value.trim();
    
    if (!nom || !prenom) {
        showModal("Veuillez remplir tous les champs obligatoires.")
        return;
    }

    // Affiche la modale de chargement
    const modal = document.getElementById("loadingModal");
    const modalMessage = document.getElementById("modalMessage");
    modal.style.display = "block";
    modalMessage.textContent = "Veuillez patienter, recherche du chercheur...";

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
            modalMessage.textContent = "❌ Chercheur introuvable, veuillez le créer d'abord.";
            return;
        }
        

        // Chercheur trouvé → création compte utilisateur
        modalMessage.textContent = "Chercheur trouvé, création du compte...";

        const loginEmail = `${nom}${prenom}@lmcs.dz`.toLowerCase();
        const password = `${nom}${prenom}_password`;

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
            modalMessage.textContent = "❌ Erreur lors de la création du compte.";
            return;
        }

        const newUser = await userResponse.json();
        console.log("✅ Utilisateur créé :", newUser);

        modalMessage.textContent = "✅ Compte chercheur créé avec succès !";
        setTimeout(hideModal, 5000);

    } catch (error) {
        console.error("❌ Erreur :", error);
        modalMessage.textContent = "❌ Une erreur est survenue : " + error.message;
    }

    function showModal(message) {
        document.getElementById("modalMessage").textContent = message;
        document.getElementById("loadingModal").style.display = "block";
      }
      
      function hideModal() {
        document.getElementById("loadingModal").style.display = "none";
      }
});
