document.addEventListener('DOMContentLoaded', function () {
    const syncButton = document.querySelector('.maj');
    function showModal(message) {
        document.getElementById("modalMessage").textContent = message;
        document.getElementById("loadingModal").style.display = "block";
      }
      
      function hideModal() {
        document.getElementById("loadingModal").style.display = "none";
      }
    syncButton.addEventListener('click', function () {
        const accessToken = localStorage.getItem('accessToken'); // ou sessionStorage selon où tu le stockes
        showModal("Veuillez patienter , mise à jour en cours ...");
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
            console.log('Résultat :', data);
            showModal("Mise à jour terminée .");
            setTimeout(hideModal, 5000); 
            // Appelle ici ta fonction pour recharger les publications si tu veux
        })
        .catch(error => {
            showModal("Échec de la mise à jour");
            setTimeout(hideModal,3000);
            alert('Échec de la mise à jour : ' + error.message);
            console.error(error);
        });
    }
);
});
