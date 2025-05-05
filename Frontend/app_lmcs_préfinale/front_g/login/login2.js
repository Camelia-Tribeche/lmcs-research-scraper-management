document.getElementById("login-form").addEventListener("submit", async function (event) {
    event.preventDefault();

    let email = document.getElementById("email").value.trim();
    let password = document.getElementById("password").value.trim();
    let errorMessage = document.getElementById("error-message");
    let loginButton = document.getElementById("login-btn");

    errorMessage.textContent = ""; // Réinitialiser les erreurs
    loginButton.disabled = true; // Désactiver le bouton pendant la requête
    loginButton.textContent = "Connexion..."; // Indiquer que la requête est en cours

    if (!email || !password) {
        errorMessage.textContent = "⚠️ Veuillez remplir tous les champs.";
        loginButton.disabled = false;
        loginButton.textContent = "Se connecter";
        return;
    }

    try {
        let response = await fetch("http://127.0.0.1:8000/api/token/", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email, password })
        });

        let data = await response.json();

        if (!response.ok) {
            throw new Error(data.detail || "⚠️ Identifiants incorrects.");
        }

        

        // ✅ Stocker les tokens
        localStorage.setItem("accessToken", data.access);
        localStorage.setItem("refreshToken", data.refresh);
    
        // 🔹 Fonction pour décoder le JWT
        function parseJwt(token) {
            try {
                return JSON.parse(atob(token.split(".")[1]));
            } catch (e) {
                return null;
            }
        }

        let decodedToken = parseJwt(data.access);
        let userId = decodedToken ? decodedToken.utilisateur_id || decodedToken.user_id || decodedToken.id : null;

        if (!userId) {
            throw new Error("❌ Impossible de récupérer l'ID utilisateur depuis le token.");
        }

        // ✅ Récupérer les informations utilisateur
        let userResponse = await fetch(`http://127.0.0.1:8000/api/users/${userId}/`, {
            method: "GET",
            headers: {
                "Authorization": "Bearer " + data.access
            }
        });

        let userData = await userResponse.json();

        if (!userResponse.ok) {
            throw new Error("❌ Erreur lors de la récupération des infos utilisateur.");
        }

        console.log("Données utilisateur récupérées :", userData);
        // ✅ Stocker les informations de l'utilisateur
        localStorage.setItem("userNom", userData.last_name);
        localStorage.setItem("userId", userData.utilisateur_id);  // Stocker l'ID de l'utilisateur dans localStorage
        localStorage.setItem("userPrenom", userData.first_name);
        localStorage.setItem("userEmail", userData.email);
        localStorage.setItem("userRole", userData.role);
        localStorage.setItem("userTel", userData.num_tel);
        localStorage.setItem("chercheurId", userData.chercheur_id);
        
        // Récupération de la photo ou image par défaut si null
       const photoUrl = userData.photo ? userData.photo : "../pics/profil_user.jpg";
       localStorage.setItem(`userPhoto_${userData.utilisateur_id}`, photoUrl);

        localStorage.setItem("chercheurDetails", JSON.stringify(userData.chercheur_details));
        // ✅ Redirection après récupération des données

      if (userData.role === "administrateur") {
              window.location.href = "../admin/profil_admin.html"; // 🔹 Page admin
        } else if (userData.role === "directeur") {
              window.location.href = "../directeur/director.html"; // 🔹 Page directeur
        } else if (userData.role === "chercheur") {
              window.location.href = "../chercheur/index.html"; // 🔹 Page chercheur
        } else  if (userData.role === "assistant_niveau_1" || userData.role === "assistant_niveau_2") {
            window.location.href = "../profil_assistante/index.html"; // 🔹 Page assistant
        } else {
            alert("❌ Rôle inconnu !");
       }


    } catch (error) {
        console.error("❌ Erreur de connexion :", error);
        errorMessage.textContent = error.message;
    } finally {
        loginButton.disabled = false; // Réactiver le bouton après la requête
        loginButton.textContent = "Se connecter";
    }
});
