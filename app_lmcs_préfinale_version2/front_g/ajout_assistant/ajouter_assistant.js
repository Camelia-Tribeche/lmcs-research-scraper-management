document.querySelector(".form").addEventListener("submit", async function (event) {
    event.preventDefault(); // Empêche la soumission classique du formulaire

    // Récupération des valeurs du formulaire
    const nom = document.getElementById("nom").value.trim();
    const prenom = document.getElementById("prenom").value.trim();
    const numero = document.querySelector("input[name='numero']").value.trim();
    const niveau = document.getElementById("niveau").value;

    // Convertir le niveau en valeur attendue par l'API
    let role = "";
    if (niveau === "Assistant(e) Niveau 1") {
        role = "assistant_niveau_1";
    } else if (niveau === "Assistant(e) Niveau 2") {
        role = "assistant_niveau_2";
    }

    // Vérifier si le rôle est valide
    if (!role) {
        alert("Veuillez sélectionner un niveau d'assistance valide.");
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
            alert("Assistant ajouté avec succès !");
        } else {
            console.error("Erreur :", result);
            alert("Erreur : " + JSON.stringify(result));
        }
    } catch (error) {
        console.error("Erreur réseau :", error);
        alert("Erreur de connexion au serveur.");
    }
});
document.addEventListener("DOMContentLoaded", function () { 
    // ✅ Récupérer les infos de l'utilisateur depuis localStorage
    const nom = localStorage.getItem("userNom") || "userNom";
    const prenom = localStorage.getItem("userPrenom") || "userPrenom";    
    const email = localStorage.getItem("userEmail") || "Email inconnu";

    // ✅ Sélectionner les éléments HTML et mettre à jour leur contenu
    document.querySelector(".user-name").textContent = `${prenom} ${nom}`;
    document.querySelector(".user-email").textContent = email;
});


