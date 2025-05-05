document.addEventListener("DOMContentLoaded", function () { 
    const role = localStorage.getItem("userRole");
    const roleCompte = ["assistant_niveau_2", "assistant_niveau_1", "directeur", "chercheur", "administrateur"];
    const headerCompte = document.getElementById("header-compte");
    const headerVisiteur = document.getElementById("header-visiteur");
    const sidebarCompte = document.getElementById("sidebar-compte"); // Get sidebar element
    const mainContent = document.querySelector(".main-content"); // Get main content area

    if (roleCompte.includes(role)) {
        // Show logged-in header and sidebar
        if (headerCompte) headerCompte.style.display = "flex";
        if (headerVisiteur) headerVisiteur.style.display = "none";
        if (sidebarCompte) sidebarCompte.style.display = "flex"; // Show sidebar
        // Adjust main content margin if sidebar is shown
        if (mainContent && sidebarCompte) {
            // Check if sidebar is actually visible (might be hidden by other CSS)
            const sidebarStyle = window.getComputedStyle(sidebarCompte);
            if (sidebarStyle.display === 'flex' || sidebarStyle.display === 'block') {
                 // Adjust based on sidebar width (check CSS, e.g., 240px or 80px)
                 // This might need refinement based on responsive CSS
                 if (window.innerWidth > 768) { // Example breakpoint
                    mainContent.style.marginLeft = "240px";
                 } else {
                    mainContent.style.marginLeft = "80px";
                 }
            } else {
                 mainContent.style.marginLeft = "0";
            }
        }

        // Populate user info in header
        const nom = localStorage.getItem("userNom") || "userNom";
        const prenom = localStorage.getItem("userPrenom") || "userPrenom";
        const email = localStorage.getItem("userEmail") || "Email inconnu";
        const userId = localStorage.getItem("userId") || "Id inconnu";
        // Use a more robust way to get photo, maybe fetch from user profile endpoint if not in localStorage
        const photo = localStorage.getItem(`userPhoto_${userId}`) || "../../image/profile_default.png"; // Default image path

        const userNameElement = document.querySelector(".user-name");
        const userEmailElement = document.querySelector(".user-email");
        const avatarImg = document.getElementById("header-avatar-image");

        if (userNameElement) userNameElement.textContent = `${prenom} ${nom}`;
        if (userEmailElement) userEmailElement.textContent = email;
        if (avatarImg) {
            avatarImg.src = photo;
            avatarImg.onerror = () => { // Fallback if photo fails to load
                avatarImg.src = "../../image/profile_default.png";
            };
        }

    } else {
        // Show visitor header, hide sidebar
        if (headerCompte) headerCompte.style.display = "none";
        if (headerVisiteur) headerVisiteur.style.display = "block"; // Or 'flex' depending on its layout
        if (sidebarCompte) sidebarCompte.style.display = "none"; // Hide sidebar
        // Reset main content margin
        if (mainContent) {
            mainContent.style.marginLeft = "0";
        }
    }

    // Back button functionality
    const retourButton = document.querySelector(".back-button a.back-link");
    if (retourButton) {
        retourButton.addEventListener("click", (event) => {
            event.preventDefault(); // Prevent default link behavior
            window.history.back(); // Go back to the previous page in history
        });
    } 
    // No warning needed if button isn't present on all pages
});

