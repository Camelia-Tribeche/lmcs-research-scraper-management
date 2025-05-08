document.addEventListener('DOMContentLoaded', () => {
    const fileInput = document.getElementById('profile-image');
    const avatarOverlay = document.querySelector('.avatar-overlay');
    const profileImage = document.getElementById('current-profile-image');
    const headerProfileImage = document.getElementById('header-profile-image');

    // Récupérer l'URL de la photo depuis le localStorage
    const userId = localStorage.getItem("userId");
    const storedPhotoUrl = localStorage.getItem(`userPhoto_${userId}`);
    
    if (storedPhotoUrl) {
        profileImage.src = storedPhotoUrl;
        headerProfileImage.src = storedPhotoUrl;
    } else {
        profileImage.src = '../../image/profile_default.png';
        headerProfileImage.src = '../../image/profile_default.png';
    }

    // Ouvrir la fenêtre de sélection de fichier lorsque l'overlay est cliqué
    avatarOverlay.addEventListener('click', () => {
        fileInput.click();
    });

    // Gérer l'événement de changement (fichier sélectionné)
    fileInput.addEventListener('change', () => {
        const file = fileInput.files[0];  // Assurez-vous de prendre le premier fichier sélectionné

        if (!file) {
            console.log('Aucun fichier sélectionné.');
            return;
        }

        const formData = new FormData();
        formData.append('photo', file);

        const token = localStorage.getItem('accessToken');
        
        fetch('http://127.0.0.1:8000/api/photo/', {
            method: 'POST',
            body: formData,
            headers: {
                'Authorization': 'Bearer ' + token
            }
        })
        .then(response => {
            if (!response.ok) throw new Error('Erreur lors de l\'upload');
            return response.json();
        })
        .then(data => {
            console.log(data);  // Afficher la réponse pour vérifier le contenu
            if (data && data.message === "Photo de profil mise à jour avec succès.") {
                // Maintenant, fais une requête pour récupérer l'URL de la photo
                const token = localStorage.getItem('accessToken');
                const userId = localStorage.getItem('userId'); 
                console.log("userId récupéré : ", userId); 
                fetch(`http://127.0.0.1:8000/api/users/${userId}/`, {  // Remplacer par l'endpoint qui retourne les détails de l'utilisateur
                    method: 'GET',
                    headers: {
                        'Authorization': 'Bearer ' + token
                    }
                })
                .then(response => response.json())
                .then(userData => {
                    console.log("Données utilisateur récupérées :", userData);
                    const newPhotoUrl = userData.photo;
                    profileImage.src = newPhotoUrl;
                    headerProfileImage.src = newPhotoUrl;
                
                    const userId = localStorage.getItem("userId"); // récupère l'id de l'utilisateur connecté
                    localStorage.setItem(`userPhoto_${userId}`, newPhotoUrl);
                
                })
                .catch(error => {
                    console.error("Erreur lors de la récupération de la photo : ", error);
                });
            } else {
                console.error("Erreur lors de la mise à jour de la photo");
            }
        })
        .catch(error => {
            console.error(error);
            alert('Erreur lors du téléversement de la photo');
        });
    });
});
