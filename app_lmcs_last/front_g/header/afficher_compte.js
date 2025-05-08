document.addEventListener("DOMContentLoaded", async function () { 
    const role=localStorage.getItem("userRole");
    const roleCompte = ["assistant_niveau_2","assistant_niveau_1", "directeur","chercheur","administrateur"];
if (roleCompte.includes(role)) {

        document.getElementById('header-compte').style.display = 'flex';
        document.getElementById('header-visiteur').style.display = 'none';
    // ✅ Récupérer les infos de l'utilisateur depuis localStorage
    const nom = localStorage.getItem("userNom") || "userNom";
    const prenom = localStorage.getItem("userPrenom") || "userPrenom";    
    const email = localStorage.getItem("userEmail") || "Email inconnu";
    const userId = localStorage.getItem("userId") || "Id inconnu";
    const token = localStorage.getItem("accessToken");

    //
    const resphoto = await fetch(`http://127.0.0.1:8000/api/users/${userId}/`, {
        headers: {
          "Authorization": `Bearer ${token}`
        }
      });
        if (!resphoto.ok) throw new Error("Erreur lors de la récupération du profil");

         user = await resphoto.json();
         const photo = user.photo || "../../image/profile_default.png";//profile
    //const photo = localStorage.getItem(`userPhoto_${userId}`) || "";
    
    
    localStorage.setItem(`userPhoto_${userId}`, photo);

    // ✅ Sélectionner les éléments HTML et mettre à jour leur contenu
    document.querySelector(".user-name").textContent = `${prenom} ${nom}`;
    document.querySelector(".user-email").textContent = email;
    const avatarImg = document.getElementById("header-avatar-image");
    if (avatarImg) {
    avatarImg.src = photo;
   }
}else{
document.getElementById('header-compte').style.display = 'none';
        document.getElementById('header-visiteur').style.display = 'block';
}
});
// Ajouter la fonctionnalité de retour à la page précédente  zidi return btn 
const retourButton = document.querySelector('.back-button a.back-link');
if (retourButton) {
    retourButton.addEventListener('click', (event) => {
        event.preventDefault(); // Empêche le lien de naviguer
        window.history.back();
    });
} else {
    console.warn("Le bouton 'Retour' avec la structure de classe spécifiée n'a pas été trouvé.");
}