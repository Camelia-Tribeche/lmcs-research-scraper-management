document.addEventListener("DOMContentLoaded", function() {
    const userRole = localStorage.getItem("userRole");
    const profileLink = document.getElementById("profileLink");

    if (userRole) {
        // Redirection dynamique selon le rôle
        switch (userRole) {
            case "directeur":
                profileLink.href = "../directeur/director.html";
                break;
                case "assistant_niveau_1":
                case "assistant_niveau_2":
                profileLink.href = "../profil_assistante/index.html";
                break;
            case "administrateur":
                profileLink.href = "../admin/profil_admin.html";
                break;
            default:
                profileLink.href = "../page_accueil/acceuil.html"; // En cas de rôle inconnu
        }
    } else {
        console.log("Rôle de l'utilisateur non trouvé dans le localStorage.");
    }
});
