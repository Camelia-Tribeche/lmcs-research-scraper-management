document.addEventListener("DOMContentLoaded", () => {
    // Initialize Lucide icons
    if (window.lucide) {
        window.lucide.createIcons();
    }
  
    //recuperation de qlq donnée depuis le localStorage
    const token=localStorage.getItem("accessToken");
    // DOM Elements pour les statistiques numériques
    const firstPubYearElement = document.getElementById("first-pub-year");
    const lastPubYearElement = document.getElementById("last-pub-year");
    const hindexValueElement = document.getElementById("hindex-value");
    const totalPubsElement = document.getElementById("total-pubs");
  
    // DOM Elements pour les graphiques
    const publicationsByYearCanvas = document.getElementById("publications-by-year");
    const lastFiveYearsCanvas = document.getElementById("last-five-years");
    const publicationsByTypeCanvas = document.getElementById("publications-by-type");
  
    // Chart colors
    const chartColors = [
        "#7b8af9", "#93c5fd", "#a78bfa", "#67e8f9", "#d8b4fe", "#334155",
        "#4CAF50", "#FF9800", "#F44336", "#9C27B0", "#00BCD4", "#607D8B"
    ];
  
    // Récupérer l'ID du chercheur (vous devrez peut-être l'obtenir dynamiquement, par exemple depuis l'URL ou un élément caché)
    const chercheurId = localStorage.getItem("chercheurId"); // Exemple: Remplacez par la logique réelle pour obtenir l'ID
  
    const apiUrl = "http://127.0.0.1:8000/chercheur/statistiques/"; // URL de l'API pour les stats personnelles
  
    async function fetchResearcherStats() {
        try {
            const response = await fetch(apiUrl, {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`,
                },
                body: JSON.stringify({ chercheur_id: chercheurId }), // Envoyer l'ID du chercheur
            });
  
            if (!response.ok) {
                const errorData = await response.json();
                console.error("Erreur lors de la récupération des statistiques personnelles:", errorData);
                return null;
            }
  
            const data = await response.json();
            processResearcherStats(data);
  
        } catch (error) {
            console.error("Erreur de connexion lors de la récupération des statistiques personnelles:", error);
            return null;
        }
    }
  
    function processResearcherStats(data) {
        // Mise à jour des statistiques numériques
        if (firstPubYearElement) {
            firstPubYearElement.textContent = data?.premiere_annee || "N/A";
        }
        if (lastPubYearElement) {
            lastPubYearElement.textContent = data?.derniere_annee || "N/A";
        }
        if (hindexValueElement) {
            hindexValueElement.textContent = data?.hindex !== null ? data.hindex : "N/A";
        }
        if (totalPubsElement) {
            totalPubsElement.textContent = data?.total_publications || "0";
        }
  
        // Création des graphiques
        createPublicationsByYearChart(data?.publications_par_annee);
        createLastFiveYearsChart(data?.publications_5_dernieres_annees);
        createPublicationsByTypeChart(data?.publications_par_type);
    }
  
    function createPublicationsByYearChart(data) {
        if (!publicationsByYearCanvas || !data) return;
        const labels = data.map(item => item.annee);
        const values = data.map(item => item.total);
        const backgroundColors = labels.map((_, index) => chartColors[index % chartColors.length]);
  
        new Chart(publicationsByYearCanvas, {
            type: 'bar',
            data: { labels, datasets: [{ label: "Nombre de Publications par Année", data: values, backgroundColor: backgroundColors }] },
            options: { responsive: true, maintainAspectRatio: false, plugins: { title: { display: true, text: "Nombre de Publications par Année", font: { size: 14, weight: 'bold' }, padding: { bottom: 10 } }, legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } }
        });
    }
  
    function createLastFiveYearsChart(totalPublications) {
        if (!lastFiveYearsCanvas) return;
        new Chart(lastFiveYearsCanvas, {
            type: 'doughnut',
            data: {
                labels: ["Publications des 5 Dernières Années", "Publications Antérieures"],
                datasets: [{
                    label: "Répartition des Publications",
                    data: [totalPublications || 0, (parseInt(totalPubsElement?.textContent || "0") - (totalPublications || 0))],
                    backgroundColor: [chartColors[4], chartColors[5]],
                    borderWidth: 0
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    title: { display: true, text: "Répartition des Publications (5 Dernières Années)", font: { size: 14, weight: 'bold' }, padding: { bottom: 10 } },
                    legend: { position: 'bottom', labels: { boxWidth: 12 } }
                }
            }
        });
    }
  
    function createPublicationsByTypeChart(data) {
        if (!publicationsByTypeCanvas || !data) return;
        const labels = data.map(item => item.type);
        const values = data.map(item => item.total);
        const backgroundColors = labels.map((_, index) => chartColors[index % chartColors.length]);
  
        new Chart(publicationsByTypeCanvas, {
            type: 'pie',
            data: { labels, datasets: [{ label: "Répartition par Type (Conférence/Journal)", data: values, backgroundColor: backgroundColors }] },
            options: { responsive: true, maintainAspectRatio: false, plugins: { title: { display: true, text: "Répartition des Publications (Conférence/Journal)", font: { size: 14, weight: 'bold' }, padding: { bottom: 10 } }, legend: { position: 'bottom', labels: { boxWidth: 12 } } } }
        });
    }
  
    fetchResearcherStats();
  });