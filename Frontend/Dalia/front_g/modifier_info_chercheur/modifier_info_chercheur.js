
document.addEventListener("DOMContentLoaded", function () {
    const profilePictureInput = document.getElementById("profilePicture");
    const imagePreview = document.getElementById("imagePreview");

    profilePictureInput.addEventListener("change", function () {
        const file = this.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = function (event) {
                imagePreview.src = event.target.result;
            };
            reader.readAsDataURL(file);
        }
    });
});
document.querySelector('form').addEventListener('submit', function(event) {
    event.preventDefault(); // Empêche la soumission par défaut du formulaire

    // Ici, vous pouvez ajouter du code pour envoyer les données du formulaire via AJAX ou autre

    // Redirection après la soumission
    window.location.href = '';
});