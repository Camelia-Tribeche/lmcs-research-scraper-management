document.addEventListener("DOMContentLoaded", () => {
    // Initialize Lucide icons
    if (window.lucide) {
        window.lucide.createIcons();
    }
    
    // Mobile menu toggle functionality
    const menuToggle = document.querySelector('.mobile-menu-toggle');
    const navMenu = document.querySelector('.nav-menu');

    if (menuToggle && navMenu) {
        menuToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
        });
    }

    // Sélectionner l'élément du lien "statistiques" dans la navigation
    const accueilLink = document.querySelector('.nav-menu ul li:nth-child(1) a.nav-link');
    const statistiquesLink = document.querySelector('.nav-menu ul li:nth-child(2) a.nav-link');
    const aideLink = document.querySelector('.nav-menu ul li:nth-child(4) a.nav-link');
    const chercheursLink = document.querySelector('.nav-menu ul li:nth-child(5) a.nav-link'); // Sélection du lien "chercheurs"

    



    // DOM Elements
    const totalPublicationsElement = document.getElementById("total-publications");
    const totalResearchersElement = document.getElementById("total-researchers");
    // Suppression de la référence à activeResearchersElement car il n'existe pas dans l'HTML fourni
    const totalConferencesElement = document.getElementById("total-conferences");

    const researchersByQualityCanvas = document.getElementById("researchers-by-quality");
    const publicationsByYearCanvas = document.getElementById("publications-by-year");
    const publicationsByTypeCanvas = document.getElementById("publications-by-type"); // Utilisé pour le top des éditeurs
    const topConferencesCanvas = document.getElementById("top-researchers");

    // Chart colors
    const chartColors = [
        "#7b8af9", "#93c5fd", "#a78bfa", "#67e8f9", "#d8b4fe", "#334155",
        "#4CAF50", "#FF9800", "#F44336", "#9C27B0", "#00BCD4", "#607D8B"
    ];

    // Variable pour suivre si une requête est en cours
    let isRequestInProgress = false;

 
    const apiUrl = "http://127.0.0.1:8000/statistiques/"; // Adaptez l'URL si nécessaire

    async function fetchData(critere, params = {}) {
        if (isRequestInProgress) {
            console.log(`Requête déjà en cours pour ${critere}, ignorée.`);
            return null;
        }

        isRequestInProgress = true;
        console.log(`Début de la requête pour ${critere}: ${apiUrl}`, { critere: critere, ...params });

        const requestBody = { critere: critere, ...params };
        try {
            const response = await fetch(apiUrl, {
                method: "POST",
              
                body: JSON.stringify(requestBody),
            });
            if (!response.ok) {
                const errorData = await response.json();
                console.error(`Erreur lors de la récupération des données pour ${critere} (${response.status}):`, errorData);
                isRequestInProgress = false;
                return null;
            }
            const data = await response.json();
            console.log(`Données reçues pour ${critere}:`, data);
            isRequestInProgress = false;
            return data;
        } catch (error) {
            console.error(`Erreur de connexion pour ${critere}:`, error);
            isRequestInProgress = false;
            return null;
        }
    }

    async function fetchAndProcessGlobalStats() {
        if (isRequestInProgress) {
            console.log("Traitement des statistiques déjà en cours, ignoré.");
            return;
        }

        console.log("Début du traitement des statistiques globales");

        const chercheursData = await fetchData("chercheur");
        const publicationsData = await fetchData("publication", { date_debut: "2000", date_fin: new Date().getFullYear().toString() }); // Dates approximatives
        const conferencesData = await fetchData("journal/conf");

        if (chercheursData && publicationsData && conferencesData) {
            updateNumericalStats(chercheursData, publicationsData, conferencesData);
            createResearcherQualityChart(chercheursData.par_qualite);
            createPublicationsByYearChart(publicationsData.par_annee);
            createTopPublishersChart(publicationsData.top_editeurs); // Afficher le top des éditeurs
            createTopConferencesChart(conferencesData.top_conf_journaux);
            console.log("Traitement des statistiques terminé avec succès");
        } else {
            console.warn("Certaines données n'ont pas pu être récupérées");
        }
    }

    function updateNumericalStats(chercheursData, publicationsData, conferencesData) {
        if (totalPublicationsElement) {
            totalPublicationsElement.textContent = publicationsData?.total_publications !== undefined ? publicationsData.total_publications : "N/A";
        }
        if (totalResearchersElement) {
            totalResearchersElement.textContent = chercheursData?.total_chercheurs !== undefined ? chercheursData.total_chercheurs : "N/A";
        }
        // Suppression de la mise à jour pour activeResearchersElement
        if (totalConferencesElement) {
            totalConferencesElement.textContent = conferencesData?.top_conf_journaux?.length !== undefined ? conferencesData.top_conf_journaux.length : "N/A";
        }
    }

    function createResearcherQualityChart(data) {
        if (!researchersByQualityCanvas || !data || !Array.isArray(data) || data.length === 0) {
            console.warn("Impossible de créer le graphique de qualité des chercheurs : données manquantes ou incorrectes.", data);
            return;
        }
        const labels = data.map(item => item.qualite);
        const values = data.map(item => item.total);
        const backgroundColors = labels.map((_, index) => chartColors[index % chartColors.length]);

        new Chart(researchersByQualityCanvas, {
            type: 'bar',
            data: { labels, datasets: [{ label: "Répartition des Chercheurs par Qualité", data: values, backgroundColor: backgroundColors }] },
            options: { responsive: true, maintainAspectRatio: false, plugins: { title: { display: true, text: "Répartition des Chercheurs par Qualité", font: { size: 14, weight: 'bold' }, padding: { bottom: 10 } }, legend: { display: false } }, scales: { y: { beginAtZero: true } } }
        });
    }

    function createPublicationsByYearChart(data) {
        if (!publicationsByYearCanvas || !data || !Array.isArray(data) || data.length === 0) {
            console.warn("Impossible de créer le graphique des publications par année : données manquantes ou incorrectes.", data);
            return;
        }
        const labels = data.map(item => item.annee);
        const values = data.map(item => item.total);
        const backgroundColors = labels.map((_, index) => chartColors[index % chartColors.length]);

        new Chart(publicationsByYearCanvas, {
            type: 'line',
            data: { labels, datasets: [{ label: "Publications par Année", data: values, backgroundColor: backgroundColors, borderColor: backgroundColors[0], borderWidth: 2, fill: false }] },
            options: { responsive: true, maintainAspectRatio: false, plugins: { title: { display: true, text: "Publications par Année", font: { size: 14, weight: 'bold' }, padding: { bottom: 10 } }, legend: { display: false } }, scales: { y: { beginAtZero: true } } }
        });
    }

    function createTopPublishersChart(data) {
        if (!publicationsByTypeCanvas || !data || !Array.isArray(data) || data.length === 0) {
            console.warn("Impossible de créer le graphique des top éditeurs : données manquantes ou incorrectes.", data);
            return;
        }
        const labels = data.map(item => item.editeur);
        const values = data.map(item => item.total);
        const backgroundColors = labels.map((_, index) => chartColors[index % chartColors.length]);

        new Chart(publicationsByTypeCanvas, { // Utilisez publicationsByTypeCanvas
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: "Top Éditeurs de Publications",
                    data: values,
                    backgroundColor: backgroundColors
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: {
                        display: true,
                        title: {
                            display: true,
                            text: 'Éditeur'
                        }
                    },
                    y: {
                        beginAtZero: true,
                        title: {
                            display: true,
                            text: 'Nombre de Publications'
                        }
                    }
                },
                plugins: {
                    title: {
                        display: true,
                        text: "Top Éditeurs de Publications",
                        font: {
                            size: 14,
                            weight: 'bold'
                        },
                        padding: {
                            bottom: 10
                        }
                    },
                    legend: {
                        display: false
                    }
                }
            }
        });
    }

    function createTopConferencesChart(data) {
        if (!topConferencesCanvas || !data || !Array.isArray(data) || data.length === 0) {
            console.warn("Impossible de créer le graphique des top conférences/journaux : données manquantes ou incorrectes.", data);
            return;
        }
        const labels = data.map(item => item.nom);
        const values = data.map(item => item.total);
        const backgroundColors = labels.map((_, index) => chartColors[index % chartColors.length]);

        new Chart(topConferencesCanvas, {
            type: 'bar',
            data: {
                labels: labels,
                datasets: [{
                    label: "Top Conférences/Journaux",
                    data: values,
                    backgroundColor: backgroundColors
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    x: {
                        display: false
                    },
                    y: {
                        beginAtZero: true
                    }
                },
                plugins: {
                    title: {
                        display: true,
                        text: "Top Conférences/Journaux",
                        font: {
                            size: 14,
                            weight: 'bold'
                        },
                        padding: {
                            bottom: 5
                        }
                    },
                    legend: {
                        display: false
                    }
                }
            }
        });
    }

    fetchAndProcessGlobalStats();

    if (window.LiveReload) {
        console.log("Désactivation de Live Reload");
        window.LiveReload.disable();
    }
 // Ajouter la fonctionnalité de retour à la page précédente
 const retourButton = document.querySelector('.back-button a.back-link');
 if (retourButton) {
     retourButton.addEventListener('click', (event) => {
         event.preventDefault(); // Empêche le lien de naviguer
         window.history.back();
     });
 } else {
     console.warn("Le bouton 'Retour' avec la structure de classe spécifiée n'a pas été trouvé.");
 }

  

});