function handleFormSubmit(event) {
    // Empêcher la soumission par défaut du formulaire
    event.preventDefault();

    // Soumettre le formulaire manuellement (si nécessaire)
    const form = event.target;
    const formData = new FormData(form);

    // Exemple : Envoyer les données du formulaire via fetch
    fetch(form.action, {
        method: form.method,
        body: formData,
    })
    .then(response => {
        if (response.ok) {
            // Rediriger après une soumission réussie
            window.location.href = '../click_pub/index.html';
        } else {
            alert("Erreur lors de la soumission du formulaire.");
        }
    })
    .catch(error => {
        console.error("Erreur :", error);
    });
}