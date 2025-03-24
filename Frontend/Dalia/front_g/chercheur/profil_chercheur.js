document.addEventListener("DOMContentLoaded", function () {
    const toggleButton = document.getElementById("toggleButton");
    const publicationItems = document.querySelectorAll(".publication-item.hidden");
    const toggleIcon = toggleButton.querySelector(".toggle-icon");

    toggleButton.addEventListener("click", function (event) {
        event.preventDefault();

        publicationItems.forEach(item => {
            item.classList.toggle("hidden");
        });

        // Changer le texte et l'icône
        if (toggleButton.textContent.includes("Voir plus")) {
            toggleButton.innerHTML = `Voir moins<img src="../../image/voirmoins.svg" alt="Icône Voir Moins" class="toggle-icon"> `;
        } else {
            toggleButton.innerHTML = `Voir plus<img src="../../image/voirplus.svg" alt="Icône Voir Plus" class="toggle-icon"> `;
        }
    });
});


document.addEventListener("DOMContentLoaded", function () {
    const modal = document.getElementById("profileModal");
    const openModalBtn = document.getElementById("openModal");
    const closeModalBtn = document.querySelector(".close");

    // Fonction pour ouvrir la popup
    function openModal() {
        modal.classList.add("active");
        document.body.classList.add("modal-open"); // Ajoute l'effet de flou
    }

    // Fonction pour fermer la popup
    function closeModal() {
        modal.classList.remove("active");
        document.body.classList.remove("modal-open"); // Enlève l'effet de flou
    }

    // Événements
    openModalBtn.addEventListener("click", openModal);
    closeModalBtn.addEventListener("click", closeModal);

    // Fermer la popup en cliquant en dehors du contenu
    window.addEventListener("click", function (event) {
        if (event.target === modal) {
            closeModal();
        }
    });
});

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

