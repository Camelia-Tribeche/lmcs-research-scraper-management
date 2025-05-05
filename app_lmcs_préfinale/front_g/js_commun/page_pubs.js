document.addEventListener("DOMContentLoaded", function () {
    const btnPublications = document.getElementById("btn-publications");

    btnPublications.addEventListener("click", function (event) {
        event.preventDefault(); // Empêche le lien de naviguer immédiatement

        // Retirer la classe 'active' de tous les éléments de navigation
        document.querySelectorAll(".nav-item").forEach(item => {
            item.classList.remove("active");
        });

        // Ajouter la classe 'active' à ce bouton
        btnPublications.classList.add("active");

        // Redirection vers publications.html après un petit délai
        setTimeout(() => {
            window.location.href = "../page_publications/page_pubs.html";
        }, 200);
    });
});
