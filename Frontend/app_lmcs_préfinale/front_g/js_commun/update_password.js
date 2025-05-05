document.getElementById('change-password-btn').addEventListener('click', () => {
    // Récupérer les valeurs des champs
    const oldPassword = document.getElementById('old-password').value;
    console.log('Ancien mot de passe:', oldPassword);
    const newPassword = document.getElementById('new-password').value;
    const confirmPassword = document.getElementById('confirm-password').value;
    const userEmail = document.getElementById('email').value;




    // Récupérer l'ID utilisateur et le token depuis le localStorage
    const userId = localStorage.getItem('userId');
    const token = localStorage.getItem('accessToken');

    // D'abord récupérer les infos existantes
    fetch(`http://127.0.0.1:8000/api/users/${userId}/`, {
        method: 'GET',
        headers: {
            'Authorization': 'Bearer ' + token
        }
    })
    .then(response => response.json())
    .then(userData => {
        console.log(userData);
        // Construire le body avec role obligatoire
        const updatedData = {
            role: userData.role
          };
          // si un email est fourni et différent de l’existant
        if (userEmail && userEmail !== userData.email) {
         updatedData.email = userEmail;
        }
        else {
            updatedData.email=userData.email;
        }

           // si un mot de passe est fourni et respecte les critères (déjà vérifié avant)
        if (newPassword) {
            if (newPassword !== confirmPassword) {
                alert('Les mots de passe ne correspondent pas.');
                return;
            }
        
            if (newPassword.length < 8) {
                alert('Le mot de passe doit contenir au moins 8 caractères.');
                return;
            }
        
            if (!/[A-Z]/.test(newPassword)) {
                alert('Le mot de passe doit contenir au moins une lettre majuscule.');
                return;
            }
        
            if (!/[a-z]/.test(newPassword)) {
                alert('Le mot de passe doit contenir au moins une lettre minuscule.');
                return;
            }
        
            if (!/[0-9]/.test(newPassword)) {
                alert('Le mot de passe doit contenir au moins un chiffre.');
                return;
            }
        
            if (!/[!@#$%^&*(),.?":{}|<>]/.test(newPassword)) {
                alert('Le mot de passe doit contenir au moins un caractère spécial.');
                return;
            }
         updatedData.password = newPassword;
        }
        else {
            updatedData.password= oldPassword;
        }
        console.log("user data ",userData); 
        console.log("updated data ",updatedData); 
        // Envoyer le PATCH avec toutes les infos à jour
        return fetch(`http://127.0.0.1:8000/api/users/${userId}/edit/`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': 'Bearer ' + token
            },
            body: JSON.stringify(updatedData),
            
        });
    })
    .then(async response => {
        const responseData = await response.json();
        if (!response.ok) {
            console.error('Erreur API:', responseData);
            alert('Erreur: ' + JSON.stringify(responseData));
            throw new Error('Erreur API: ' + JSON.stringify(responseData));
        }
        console.log('Réponse de l\'API:', responseData);
        alert('Votre mot de passe a été mis à jour avec succès.');
    })
    .then(data => {
        alert('Votre mot de passe a été mis à jour avec succès.');
        console.log('Mot de passe changé avec succès:', data);
        //window.location.href = 'login.html';
    })
    .catch(error => {
        console.error('Erreur lors du changement de mot de passe:', error);
        alert('Une erreur est survenue : ' + error.message);
    });
});
document.querySelectorAll('.toggle-password').forEach(button => {
    button.addEventListener('click', () => {
        const input = button.previousElementSibling;
        if (input.type === 'password') {
            input.type = 'text';
            button.innerHTML = '<i data-lucide="eye-off"></i>';
        } else {
            input.type = 'password';
            button.innerHTML = '<i data-lucide="eye"></i>';
        }
        lucide.createIcons(); // pour mettre à jour les icônes si tu utilises Lucide
    });
});
