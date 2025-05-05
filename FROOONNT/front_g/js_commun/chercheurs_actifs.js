document.addEventListener("DOMContentLoaded", function () {
    const chercheursTableBody = document.getElementById("chercheurs-list");

    async function fetchChercheursActifs() {
        try {
            // 🔑 Récupérer le token depuis le stockage local (assure-toi qu'il est stocké après la connexion)
            const token = localStorage.getItem("accessToken");

            if (!token) {
                throw new Error("Aucun jeton d'authentification trouvé. Veuillez vous connecter.");
            }

            // 1️⃣ Récupérer tous les utilisateurs avec le token dans l'en-tête
            const response = await fetch("http://127.0.0.1:8000/api/users/", {
                method: "GET",
                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                }
            });

            if (!response.ok) {
                throw new Error("Erreur lors de la récupération des chercheurs");
            }

            const users = await response.json();
            console.log("Utilisateurs reçus :", users);
            console.log("Structure d’un utilisateur :", users[0]);


            // 2️⃣ Filtrer les chercheurs
            const chercheurs = users.filter(user => user.role === "chercheur" && user.is_active === true);


            console.log("Chercheurs actifs trouvés :", chercheurs);
            afficherChercheurs(chercheurs);

        } catch (error) {
            console.error("Erreur :", error);
        }
    }

    async function afficherChercheurs(chercheurs) {
        chercheursTableBody.innerHTML = "";  
    
        for (const chercheur of chercheurs) {
            try {
                // Appel à l'API pour récupérer la photo via chercheur_id
                const resphoto = await fetch(`http://127.0.0.1:8000/api/users/?chercheur_id=${chercheur.chercheur_id}`);
                if (!resphoto.ok) {
                    throw new Error(`Erreur fetch user chercheur_id=${chercheur.chercheur_id}`);
                }
                
                const userchercheur = await resphoto.json();
                const userch = userchercheur[0];
                const photo = userch?.photo || "../../image/profile_default.png";
    
                const row = document.createElement("tr");
                row.dataset.utilisateur_id = chercheur.utilisateur_id;
                row.dataset.role = "chercheur";
                row.innerHTML = `
                    <td>
                        <img src="${photo}" alt="Photo de profil" class="chercheur-picture-table">
                        ${chercheur.first_name} ${chercheur.last_name}
                    </td>
                    <td>${chercheur.num_tel|| "Non spécifié"}</td>
                `;
                chercheursTableBody.appendChild(row);
            } catch (error) {
                console.error("Erreur lors du chargement du chercheur :", error);
            }
        }
    }
    
    fetchChercheursActifs();
});



