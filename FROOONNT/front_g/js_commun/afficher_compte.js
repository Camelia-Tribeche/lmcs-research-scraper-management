document.addEventListener("DOMContentLoaded", function () { 
    // ✅ Récupérer les infos de l'utilisateur depuis localStorage
    const nom = localStorage.getItem("userNom") || "userNom";
    const prenom = localStorage.getItem("userPrenom") || "userPrenom";    
    const email = localStorage.getItem("userEmail") || "Email inconnu";
    const userId = localStorage.getItem("userId") || "Email inconnu";
    const photo = localStorage.getItem(`userPhoto_${userId}`) || "profil_user.jpg";
    

    // ✅ Sélectionner les éléments HTML et mettre à jour leur contenu
    document.querySelector(".user-name").textContent = `${prenom} ${nom}`;
    document.querySelector(".user-email").textContent = email;
    const avatarImg = document.getElementById("header-avatar-image");
    if (avatarImg) {
    avatarImg.src = photo;
   }
});