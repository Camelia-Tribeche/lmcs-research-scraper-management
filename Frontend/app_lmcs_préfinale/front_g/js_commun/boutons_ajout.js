document.addEventListener("DOMContentLoaded", function () {
    // Sélection des boutons
    const addResearcherBtn = document.querySelector(".add-researcher-assist");
    const addAssistantBtn = document.querySelectorAll(".add-researcher-assist")[1];

    // Récupérer le rôle depuis le localStorage
    const userRole = localStorage.getItem("userRole");

    // Ajout des événements de redirection
    if (addResearcherBtn) {
        addResearcherBtn.addEventListener("click", function () {
            if (userRole === "administrateur") {
                window.location.href = "../ajout_chercheur/creer_compte_chercheur.html";
            } else if (userRole === "directeur") {
                window.location.href = "../ajout_chercheur/ajouter_chercheur.html";
            } else {
                alert("Vous n'avez pas l'autorisation pour cette action.");
            }
        });
    }

    if (addAssistantBtn) {
        addAssistantBtn.addEventListener("click", function () {
            if (userRole === "administrateur" || userRole=="directeur") {
                window.location.href = "../ajout_assistant/ajouter_assistant.html";
            }  else {
                alert("Vous n'avez pas l'autorisation pour cette action.");
            }
        });
    }
});

