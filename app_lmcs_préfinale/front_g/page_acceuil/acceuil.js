
document.addEventListener("DOMContentLoaded", () => {
    // Initialize Lucide icons (si vous utilisez Lucide sur cette page)
    if (window.lucide) {
        window.lucide.createIcons();
    }
     localStorage.clear();
    // Mobile menu toggle functionality
    const menuToggle = document.querySelector('.mobile-menu-toggle');
    const navMenu = document.querySelector('.nav-menu');

    if (menuToggle && navMenu) {
        menuToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
        });
    }

    // Sélectionner l'élément du lien "statistiques" dans la navigation
    const statistiquesLink = document.querySelector('.nav-menu ul li:nth-child(2) a.nav-link');
    const aideLink = document.querySelector('.nav-menu ul li:nth-child(4) a.nav-link');
    const chercheursLink = document.querySelector('.nav-menu ul li:nth-child(5) a.nav-link'); // Sélection du lien "chercheurs"

    // Ajouter un écouteur d'événement au clic sur le lien "statistiques"
    


    // Sélectionner l'élément HTML où afficher le nombre total de publications
    const totalPublicationsElement = document.querySelector(".stat-card:nth-child(1) .stat-number");

    // Sélectionner l'élément HTML où afficher le nombre total de chercheurs
    const totalResearchersElement = document.querySelector(".stat-card:nth-child(2) .stat-number");


const apiUrl = "http://127.0.0.1:8000/statistiques/";

    async function fetchData(critere, params = {}) {
        const requestBody = { critere: critere, ...params };
        try {
            const response = await fetch(apiUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify(requestBody),
            });
            if (!response.ok) {
                const errorData = await response.json();
                console.error(`Erreur lors de la récupération des données pour ${critere}:`, errorData);
                return null;
            }
            return await response.json();
        } catch (error) {
            console.error(`Erreur de connexion pour ${critere}:`, error);
            return null;
        }
    }

    async function fetchAndDisplayCardData() {
        const publicationsData = await fetchData("publication", {
            date_debut: "2020",
            date_fin: new Date().getFullYear().toString()
        });
        const chercheursData = await fetchData("chercheur");

        if (publicationsData && totalPublicationsElement) {
            totalPublicationsElement.textContent = publicationsData.total_publications ? publicationsData.total_publications.toLocaleString() : "0";
        } else {
            console.error("Impossible de récupérer le nombre total de publications ou l'élément HTML correspondant.");
            if (totalPublicationsElement) {
                totalPublicationsElement.textContent = "Erreur";
            }
        }

        if (chercheursData && totalResearchersElement) {
            totalResearchersElement.textContent = chercheursData.total_chercheurs ? chercheursData.total_chercheurs.toLocaleString() : "0";
        } else {
            console.error("Impossible de récupérer le nombre total de chercheurs ou l'élément HTML correspondant.");
            if (totalResearchersElement) {
                totalResearchersElement.textContent = "Erreur";
            }
        }
    }

    fetchAndDisplayCardData();


    // Sélectionner l'élément HTML où afficher le chercheur le plus cité
    const mostCitedResearcherElement = document.querySelector(".stat-card:nth-child(3) .stat-number"); // Ajout de cette ligne
    const mostCitedResearcherLabelElement = document.querySelector(".stat-card:nth-child(3) .stat-label"); // Sélectionnez le label

    const apiUrl2 = "http://127.0.0.1:8000/most-cited-researcher/"; // Modification de l'URL

    async function fetchData2(url, isJson = true) {
        try {
            const response = await fetch(url, {
                method: "GET",
                headers: {
                    "Content-Type": isJson ? "application/json" : "text/plain",
                },
            });
            if (!response.ok) {
                const errorData = await (isJson ? response.json() : response.text());
                console.error(`Erreur lors de la récupération des données à l'URL ${url}:`, errorData);
                return null;
            }
            return isJson ? await response.json() : await response.text();
        } catch (error) {
            console.error(`Erreur de connexion à l'URL ${url}:`, error);
            return null;
        }
    }

    async function fetchAndDisplayMostCitedData() {

        const mostCitedData = await fetchData2(apiUrl2); // Récupère le chercheur le plus cité

        if (mostCitedData && mostCitedResearcherElement) {
            const researcherName = mostCitedData.nom_complet || "Aucun";
            mostCitedResearcherElement.textContent = researcherName;
            mostCitedResearcherLabelElement.textContent = "Chercheur le plus cité";
        } else {
            console.error("Impossible de récupérer le chercheur le plus cité ou l'élément HTML correspondant.");
            if (mostCitedResearcherElement) {
                mostCitedResearcherElement.textContent = "Erreur";
            }
            if (mostCitedResearcherLabelElement) {
                mostCitedResearcherLabelElement.textContent = "Chercheur le plus cité";
            }
        }

    }

    fetchAndDisplayMostCitedData();

        
    
});