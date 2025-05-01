document.addEventListener("DOMContentLoaded", function() {
    const userRole = localStorage.getItem("userRole");
    const parametresLink = document.getElementById("parametresLink");

    if (userRole) {
        // Redirection dynamique selon le rôle
        switch (userRole) {
            case "directeur":
                parametresLink.href = "../parametres/parametres_directeur.html";
                break;
            case "assistant_niveau_1":
            case "assistant_niveau_2":
            case "administrateur":
                parametresLink.href = "../parametres/parametres_dir_adm_assist.html";
                break;
            default:
                parametresLink.href = "../page_accueil/acceuil.html"; // En cas de rôle inconnu
        }
    } else {
        console.log("Rôle de l'utilisateur non trouvé dans le localStorage.");
    }
});
