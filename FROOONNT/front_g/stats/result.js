/**
 * LMCS Research Platform - Statistics Results JavaScript
 * Handles data visualization and dynamic content
 */

document.addEventListener("DOMContentLoaded", () => {
  // Initialize Lucide icons
  if (window.lucide) {
    window.lucide.createIcons();
  }

  // DOM Elements
  const backToFormBtn = document.getElementById("backToForm");
  const numericalStatsContainer = document.getElementById("numerical-stats");
  const mainChart = document.getElementById("mainChart");
  const totalCountElement = document.getElementById("total-count");
  const countLabelElement = document.getElementById("count-label");
  const criterion1ValueElement = document.getElementById("criterion1-value");
  const criterion2ValueElement = document.getElementById("criterion2-value");
  const numericalLoading = document.getElementById("numerical-loading");
  const graphBox = document.querySelector(".graph-box"); // Added graph box

  // Chart colors for stat items
  const chartColors = [
    "#7b8af9", // blue
    "#93c5fd", // light blue
    "#a78bfa", // purple
    "#67e8f9", // teal
    "#d8b4fe", // pink
    "#334155", // dark blue
  ];

  // Retrieve selected criteria from localStorage
  const criterion1 = localStorage.getItem("criterion1");
  const criterion2 = localStorage.getItem("criterion2");
  const startDate = localStorage.getItem("startDate");
  const endDate = localStorage.getItem("endDate");

  // --- LOGS DE VÉRIFICATION (DÉJÀ PRÉSENTS) ---
  console.log("Critère 1 récupéré:", criterion1);
  console.log("Critère 2 récupéré:", criterion2);
  console.log("Date de début récupérée:", startDate);
  console.log("Date de fin récupérée:", endDate);
  // --- FIN DES LOGS ---

  // Update displayed criteria
  if (criterion1ValueElement && criterion2ValueElement) {
    criterion1ValueElement.textContent = criterion1;
    criterion2ValueElement.textContent = criterion2;
  }

  // Function to fetch statistics from the backend
  async function fetchStatistics(critere, startDate = null, endDate = null) {
    console.log("La fonction fetchStatistics a été appelée avec les arguments:", critere, startDate, endDate);

    // **MODIFICATION IMPORTANTE :** Utilisez directement le token (puisqu'il est hardcodé pour l'instant)
    //const jwtToken =
    //  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzQ1NDQ1NjI1LCJpYXQiOjE3NDU0NDIwMjUsImp0aSI6IjUyNGM3NjY5ZmExMTRhMmE4M2E3NDEyNGIyZTI2NDk5IiwidXNlcl9pZCI6IjF9.W-uY2nBjshaZTAnYMwDWkTlNIvz14l0NSIt6h3Fy4EE";



    const apiUrl = "http://127.0.0.1:8000/statistiques/"; // Assurez-vous que c'est le bon port
    const requestBody = { critere: critere };

    if (critere === "publication" || critere === "utilisateur") {
      const startYear = startDate ? startDate.split("/")[2] : null;
      const endYear = endDate ? endDate.split("/")[2] : null;
      requestBody.date_debut = startYear;
      requestBody.date_fin = endYear;
    }

    console.log("Préparation de la requête fetch vers:", apiUrl, "avec le corps:", requestBody);

    // Show loading indicator
    numericalLoading.style.display = "flex";
    numericalStatsContainer.innerHTML = "";
    graphBox.style.display = "none"; // Hide graph box initially

    try {
      const response = await fetch(apiUrl, {
        method: "POST",

        body: JSON.stringify(requestBody),
      });

      if (!response.ok) {
        const errorData = await response.json();
        console.error("Error fetching statistics:", errorData);
        numericalStatsContainer.innerHTML = `<div class="error-message">Erreur lors de la récupération des statistiques: ${errorData.error || response.statusText}</div>`;
        return;
      }

      const data = await response.json();
      console.log("Statistics data received:", data);
      updateUI(data, critere, criterion2);
    } catch (error) {
      console.error("Fetch error:", error);
      numericalStatsContainer.innerHTML = `<div class="error-message">Erreur de connexion au serveur.</div>`;
    } finally {
      // Hide loading indicator
      numericalLoading.style.display = "none";
    }
  }

  function updateTotalCount(count, label) {
    if (totalCountElement && countLabelElement) {
      totalCountElement.textContent = count;
      countLabelElement.textContent = label;
    }
  }

  function updateNumericalStats(data) {
    numericalStatsContainer.innerHTML = "";

    if (data && typeof data === "object" && !Array.isArray(data)) {
      for (const key in data) {
        if (data.hasOwnProperty(key)) {
          const statElement = document.createElement("div");
          statElement.classList.add("stat-item");
          statElement.innerHTML = `<strong>${key}</strong> <span>${data[key]}</span>`;
          numericalStatsContainer.appendChild(statElement);
        }
      }
    } else if (data && Array.isArray(data)) {
      data.forEach(item => {
        const statElement = document.createElement("div");
        statElement.classList.add("stat-item");
        const labelKey = Object.keys(item)[0];
        const valueKey = item[labelKey];
        statElement.innerHTML = `<strong>${labelKey}</strong> <span>${valueKey}</span>`;
        numericalStatsContainer.appendChild(statElement);
      });
    }
  }

  function createMainChart(data, title, type, labelKey = "label", valueKey = "count") {
    graphBox.style.display = "block";
    if (!mainChart) return;

    // Clear any existing chart
    if (window.mainChartInstance) {
      window.mainChartInstance.destroy();
    }

    // Prepare chart data
    const labels = data.map((d) => d[labelKey]);
    const values = data.map((d) => d[valueKey]);

    // Create chart colors array based on data length
    const backgroundColors = data.map((_, index) => chartColors[index % chartColors.length]);

    // Create chart
    window.mainChartInstance = new Chart(mainChart, {
      type: type,
      data: {
        labels: labels,
        datasets: [
          {
            label: title,
            data: values,
            backgroundColor: backgroundColors,
            borderWidth: 1,
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: {
            position: "bottom",
            labels: {
              font: {
                family: "Poppins",
                size: 14,
              },
            },
          },
          title: {
            display: true,
            text: title,
            font: {
              family: "Poppins",
              size: 18,
              weight: "bold",
            },
          },
        },
        scales: { // Add this scales object
          x: {     // Target the x-axis
            display: type !== 'bar', // Only show x-axis if the chart type is NOT 'bar'
            ticks: {
              display: type !== 'bar'
            }
          },
        },
      },
    });
  }

  function updateUI(data, critere, critere2) {
    graphBox.style.display = "none"; // Hide graph box by default

    if (critere === "chercheur") {
      updateTotalCount(data.total_chercheurs || 0, "Chercheurs");
      if (critere2 === "Répartition des chercheurs par qualité" && data.par_qualite) {
        if ( num) {
          num.style.display = "none";
        }
        createMainChart(data.par_qualite, "Distribution des chercheurs par qualité", "doughnut", "qualite", "total");
      } else if (critere2 === "Répartition des chercheurs par grade" && data.par_grade) {
        if ( num) {
          num.style.display = "none";
        }
        createMainChart(data.par_grade, "Répartition des chercheurs par grade", "bar", "grade_recherche", "total");
      } else if (critere2 === "Top 5 chercheurs avec le plus de publications" && data.top_publications) {
        createMainChart(data.top_publications, "Top 5 chercheurs par publications", "bar", "nom_complet", "nb_pub");
      } else if (critere2 === "Top 5 chercheurs avec le plus grand H-index" && data.top_hindex) {
        if ( graph) {
          graph.style.display = "none";
        }
        // Display as numerical stats
        updateNumericalStats(data.top_hindex.map(item => ({
          [item.nom_complet]: item.hindex
        })));
      } else if (critere2 === "Nombre de chercheurs actifs") {
        if ( graph) {
          graph.style.display = "none";
        }
        updateNumericalStats({ "Chercheurs actifs": data.actifs });
      } else if (critere2 === "Nombre de chercheurs inactifs") {
        if ( graph) {
          graph.style.display = "none";
        }
        updateNumericalStats({ "Nombre de chercheurs inactifs": data.inactifs });
      } else if (critere2 === "Nombre de chercheurs internes") {
        if ( graph) {
          graph.style.display = "none";
        }
        updateNumericalStats({ "Nombre de chercheurs internes": data.chercheurs_internes });
      } else if (critere2 === "Nombre de chercheurs externes") {
        if ( graph) {
          graph.style.display = "none";
        }
        updateNumericalStats({ "Nombre de chercheurs externes": data.chercheurs_externes });
      }
    } else if (critere === "publication") {
      updateTotalCount(data.total_publications || 0, "Publications");
      if (critere2 === "Nombre de publications par année" && data.par_annee) {
        if ( num) {
          num.style.display = "none";
        }
        createMainChart(data.par_annee, "Nombre de publications par année", "line", "annee", "total");
      } else if (critere2 === "Répartition des publications par type" && data.par_type) {
        createMainChart(data.par_type, "Répartition des publications par type", "pie", "type", "total");
      } else if (critere2 === "Classement des publications" && data.classements) {
        if ( num) {
          num.style.display = "none";
        }
        createMainChart(data.classements, "Classement des publications", "bar", "classement", "total");
      } else if (critere2 === "Moyenne des citations par publication") {
        if ( graph) {
          graph.style.display = "none";
        }
        updateNumericalStats({ "Moyenne des citations": data.moyenne_citations?.toFixed(2) });
      } else if (critere2 === "Top 5 publications avec le plus de citations") {
        createMainChart(data.top_citations, "Top 5 publications par citations", "bar", "titre_publication", "nombre_citations");
      } else if (critere2 === "Top 5 éditeurs") {
        if ( num) {
          num.style.display = "none";
        }
        createMainChart(data.top_editeurs, "Top 5 éditeurs", "bar", "editeur", "total");
      } else if (critere2 === "Top numéros de parution") {
        if ( num) {
          num.style.display = "none";
        }
        createMainChart(data.top_numero_parution, "Top numéros de parution", "bar", "numero_parution", "total");
      } else if (critere2 === "Top volumes") {
        if ( num) {
          num.style.display = "none";
        }
        createMainChart(data.top_volumes, "Top volumes", "bar", "volume", "total");
      }
      
    } else if (critere === "journal/conf") {
     
      updateTotalCount(data.total_conf_journaux || 0, "Journaux/Conférences");
      if (critere2 === "Répartition par type (Conférence/Journal)" && data.par_type) {
        if ( num) {
          num.style.display = "none";
        }
        createMainChart(data.par_type, "Répartition par type (Conférence/Journal)", "doughnut", "type", "total");
      } else if (critere2 === "Top conférences/journaux les plus publiés" && data.top_conf_journaux) {
        createMainChart(data.top_conf_journaux, "Top conférences/journaux", "bar", "nom", "total");
      } else if (critere2 === "Répartition des publications par périodicité" && data.par_periodicite) {
        if ( num) {
          num.style.display = "none";
        }
        createMainChart(data.par_periodicite, "Répartition par périodicité", "pie", "periodicite", "total");
      } else if (critere2 === "Nombre de conférences/journaux internes") {
        if ( graph) {
          graph.style.display = "none";
        }
        updateNumericalStats({ "Conférences/journaux internes": data.internes });
      } else if (critere2 === "Nombre de conférences/journaux externes") {
        if ( graph) {
          graph.style.display = "none";
        }
        updateNumericalStats({ "Conférences/journaux externes": data.externes });
      }
    } else if (critere === "utilisateur") {
      updateTotalCount(data.total_utilisateurs || 0, "Utilisateurs");
      if (critere2 === "Répartition des utilisateurs par rôle" && data.par_role) {
        if ( num) {
          num.style.display = "none";
        }
        createMainChart(data.par_role, "Répartition des utilisateurs par rôle", "doughnut", "role", "total");
      } else if (critere2 === "Utilisateurs actifs") {
        if ( graph) {
          graph.style.display = "none";
        }
        updateNumericalStats({ "Utilisateurs inactifs": data.actifs });
      } else if (critere2 === "inactifs") {
        if ( graph) {
          graph.style.display = "none";
        }
        updateNumericalStats({ "Utilisateurs inactifs": data.inactifs });
      } else if (critere2 === "Utilisateurs ajoutés entre les dates") {
        if ( graph) {
          graph.style.display = "none";
        }
        updateNumericalStats({ "Utilisateurs ajoutés": data.ajoutés_entre_les_dates });
      }
    } else if (critere === "classement") {
      if (total && num) {
        total.style.display = "none";
        num.style.display = "none";
      }
      if (data && data.source_classements) {
        updateTotalCount( "Publications_classees");
      }
      
      if (critere2 === "Nombre de classements par source" && data.source_classements) {
        createMainChart(data.source_classements, "Nombre de classements par source", "bar", "nom", "total");
      } else if (critere2 === "Nombre de publications par classement" && data.classements) {
        createMainChart(data.classements, "Nombre de publications par classement", "bar", "class_id__nom", "total");
      }
    }
  }

  // Call fetchStatistics with the selected criterion1 on page load
  if (criterion1) {
    fetchStatistics(criterion1, startDate, endDate);
  } else {
    numericalStatsContainer.innerHTML = `<div class="error-message">Aucun critère sélectionné. Veuillez retourner au formulaire.</div>`;
    numericalLoading.style.display = "none";
  }

  // Back to selection form
  backToFormBtn?.addEventListener("click", () => {
    window.location.href = "stat-select.html";
  });
});

// Helper function to get CSRF token (if needed)
function getCookie(name) {
  let cookieValue = null;
  if (document.cookie && document.cookie !== "") {
    const cookies = document.cookie.split(";");
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      // Does this cookie string begin with the name we want?
      if (cookie.startsWith(name + "=")) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
    return cookieValue;
  }
}

