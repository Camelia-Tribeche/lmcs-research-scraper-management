document.addEventListener('DOMContentLoaded', function () {
    const syncButton = document.querySelector('.maj');

    syncButton.addEventListener('click', function () {
        const accessToken = localStorage.getItem('accessToken'); // ou sessionStorage selon où tu le stockes

        fetch('http://127.0.0.1:8000/api/publications/synchronize/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': 'Bearer ' + accessToken
            }
        })
        .then(async response => {
            if (!response.ok) {
                const text = await response.text();
                throw new Error(`Erreur ${response.status} : ${text}`);
            }
            return response.json();
        })
        .then(data => {
            alert('Publications mises à jour avec succès !');
            console.log('Résultat :', data);
            // Appelle ici ta fonction pour recharger les publications si tu veux
        })
        .catch(error => {
            alert('Échec de la mise à jour : ' + error.message);
            console.error(error);
        });
    });
});
