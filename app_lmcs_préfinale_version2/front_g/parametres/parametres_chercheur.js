document.addEventListener('DOMContentLoaded', () => {
    const userId = localStorage.getItem('userId');
    const token = localStorage.getItem('accessToken');

    // Récupération des infos utilisateur depuis le localStorage
    const userRole = localStorage.getItem('userRole');
    const userTel = localStorage.getItem('userTel');
    const firstName = localStorage.getItem('userPrenom');
    const lastName = localStorage.getItem('userNom');
    const userEmail = localStorage.getItem('userEmail');

    const fullName = `${lastName} ${firstName}`;

    // Mise à jour dans la section Profil
    document.getElementById('display-name').innerText = fullName;
    document.getElementById('display-role').innerText = userRole;

    // Inputs infos personnelles et coordonnées
    document.getElementById('profile-name').value = fullName;
    document.querySelector('#security-tab .readonly-value').innerText = fullName;
    document.getElementById('contact-phone').value = userTel;
    document.getElementById('email').value = userEmail;
    // Infos chercheur si dispo
    const chercheurDetails = localStorage.getItem('chercheurDetails');
    if (chercheurDetails && chercheurDetails !== 'null') {
        const details = JSON.parse(chercheurDetails);
        document.getElementById('profile-title').value = details.grade_recherche || '';
        document.getElementById('contact-email').value = details.mail;
        document.getElementById('google-scholar').value = details.url_scholar || '';
        document.getElementById('dblp').value = details.url_dblp || '';
    }

    // Mise à jour du profil utilisateur
    document.getElementById('save-profile-btn').addEventListener('click', () => {
        const updatedData = {};

        // Champs obligatoires
        const email = document.getElementById('contact-email').value;
        const role = localStorage.getItem('userRole');
        const password = document.getElementById('new-password').value;
        
        updatedData.email = userEmail;
        updatedData.role = role;
        if (password) updatedData.password = password;
        
        // Champs facultatifs (à ajouter s'ils ont changé)
        const phone = document.getElementById('contact-phone').value;
        const newFullName = document.getElementById('profile-name').value;
        const [newLastName, ...newFirstNameParts] = newFullName.split(' ');
        const newFirstName = newFirstNameParts.join(' ');
        
        if (phone) updatedData.num_tel = phone;
        if (newFirstName) updatedData.first_name = newFirstName;
        if (newLastName) updatedData.last_name = newLastName;

        console.log("Données envoyées :", updatedData);

        fetch(`http://127.0.0.1:8000/api/users/${userId}/edit/`, {
            method: 'PATCH',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': 'Bearer ' + token
            },
            body: JSON.stringify(updatedData)
        })
        .then(response => {
            if (!response.ok) throw new Error('Erreur lors de la mise à jour utilisateur');
            return response.json();
        })
        .then(data => {
            console.log('Mise à jour utilisateur réussie:', data);
            alert('Profil utilisateur mis à jour');

            // Mise à jour chercheur si applicable
            if (chercheurDetails && chercheurDetails !== 'null') {
                const chercheurId = localStorage.getItem('chercheurId');
                const updatedChercheurData = {
                    grade_recherche: document.getElementById('profile-title').value,
                    mail :document.getElementById('contact-email').value,
                    tel :document.getElementById('contact-phone').value,
                    
                };

                fetch(`http://127.0.0.1:8000/api/chercheurs/${chercheurId}/edit/`, {
                    method: 'PATCH',
                    headers: {
                        'Content-Type': 'application/json',
                        'Authorization': 'Bearer ' + token
                    },
                    body: JSON.stringify(updatedChercheurData)
                })
                .then(resp => {
                    if (!resp.ok) throw new Error('Erreur lors de la mise à jour chercheur');
                    return resp.json();
                })
                .then(details => {
                    console.log('Mise à jour chercheur réussie:', details);
                    alert('Détails chercheur mis à jour');
                })
                .catch(error => console.error(error));
            }
        })
        .catch(error => {
            console.error("Erreur lors de la mise à jour utilisateur", error);
            alert('Erreur lors de la mise à jour');
        });
    });
});
