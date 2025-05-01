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
      //  "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzQ1NDQ1NjI1LCJpYXQiOjE3NDU0NDIwMjUsImp0aSI6IjUyNGM3NjY5ZmExMTRhMmE4M2E3NDEyNGIyZTI2NDk5IiwidXNlcl9pZCI6IjEifQ.W-uY2nBjshaZTAnYMwDWkTlNIvz14l0NSIt6h3Fy4EE";
  
      
  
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
          /*headers: {
            "Content-Type": "application/json",
            Authorization: `Bearer ${jwtToken}`,
            // 'X-CSRFToken': getCookie('csrftoken'),
          },*/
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
        },
      });
    }
  
    function updateUI(data, critere, critere2) {
      graphBox.style.display = "none"; // Hide graph box by default
  
      if (critere === "chercheur") {
        updateTotalCount(data.total_chercheurs || 0, "Chercheurs");
        if (critere2 === "quality" && data.par_qualite) {
          createMainChart(data.par_qualite, "Distribution des chercheurs par qualité", "doughnut", "qualite", "total");
        } else if (critere2 === "grade" && data.par_grade) {
          createMainChart(data.par_grade, "Répartition des chercheurs par grade", "bar", "grade_recherche", "total");
        } else if (critere2 === "top-publications" && data.top_publications) {
          createMainChart(data.top_publications, "Top 5 chercheurs par publications", "bar", "nom_complet", "nb_pub");
        } else if (critere2 === "top-hindex" && data.top_hindex) {
          createMainChart(data.top_hindex, "Top 5 chercheurs par H-index", "bar", "nom_complet", "hindex");
        } else if (critere2 === "actifs") {
          updateNumericalStats({ "Chercheurs actifs": data.actifs });
        } else if (critere2 === "inactifs") {
          updateNumericalStats({ "Chercheurs inactifs": data.inactifs });
        } else if (critere2 === "internes") {
          updateNumericalStats({ "Chercheurs internes": data.chercheurs_internes });
        } else if (critere2 === "externes") {
          updateNumericalStats({ "Chercheurs externes": data.chercheurs_externes });
        }
      } else if (critere === "publication") {
        updateTotalCount(data.total_publications || 0, "Publications");
        if (critere2 === "yearly" && data.par_annee) {
          createMainChart(data.par_annee, "Nombre de publications par année", "line", "annee", "total");
        } else if (critere2 === "type" && data.par_type) {
          createMainChart(data.par_type, "Répartition des publications par type", "pie", "type", "total");
        } else if (critere2 === "ranking" && data.classements) {
          createMainChart(data.classements, "Classement des publications", "bar", "classement", "total");
        } else if (critere2 === "total_citations") {
          updateNumericalStats({ "Total des citations": data.total_citations });
        } else if (critere2 === "moyenne_citations") {
          updateNumericalStats({ "Moyenne des citations": data.moyenne_citations?.toFixed(2) });
        } else if (critere2 === "top_citations") {
          createMainChart(data.top_citations, "Top 5 publications par citations", "bar", "titre_publication", "nombre_citations");
        } else if (critere2 === "top_editeurs") {
          createMainChart(data.top_editeurs, "Top 5 éditeurs", "bar", "editeur", "total");
        } else if (critere2 === "top_numero_parution") {
          createMainChart(data.top_numero_parution, "Top numéros de parution", "bar", "numero_parution", "total");
        } else if (critere2 === "top_volumes") {
          createMainChart(data.top_volumes, "Top volumes", "bar", "volume", "total");
        }
      } else if (critere === "journal/conf") {
        updateTotalCount(data.top_conf_journaux?.length || 0, "Journaux/Conférences");
        if (critere2 === "par_type" && data.par_type) {
          createMainChart(data.par_type, "Répartition par type (Conférence/Journal)", "doughnut", "type", "total");
        } else if (critere2 === "top" && data.top_conf_journaux) {
          createMainChart(data.top_conf_journaux, "Top conférences/journaux", "bar", "nom", "total");
        } else if (critere2 === "frequency" && data.par_periodicite) {
          createMainChart(data.par_periodicite, "Répartition par périodicité", "pie", "periodicite", "total");
        } else if (critere2 === "internes") {
          updateNumericalStats({ "Conférences/journaux internes": data.internes });
        } else if (critere2 === "externes") {
          updateNumericalStats({ "Conférences/journaux externes": data.externes });
        }
      } else if (critere === "utilisateur") {
        updateTotalCount(data.total_utilisateurs || 0, "Utilisateurs");
        if (critere2 === "par_role" && data.par_role) {
          createMainChart(data.par_role, "Répartition des utilisateurs par rôle", "doughnut", "role", "total");
        } else if (critere2 === "actifs") {
          updateNumericalStats({ "Utilisateurs actifs": data.actifs });
        } else if (critere2 === "inactifs") {
          updateNumericalStats({ "Utilisateurs inactifs": data.inactifs });
        } else if (critere2 === "top_connexions" && data.top_connexions) {
          // Display as numerical stats instead of a chart
          const formattedConnections = data.top_connexions.map(conn => `${conn.first_name} ${conn.last_name}: ${new Date(conn.last_login).toLocaleString()}`);
          updateNumericalStats(Object.fromEntries(formattedConnections.map((item, index) => [`Connexion #${index + 1}`, item])));
        } else if (critere2 === "ajoutés_entre_les_dates") {
          updateNumericalStats({ "Utilisateurs ajoutés": data.ajoutés_entre_les_dates });
        }
       } else if (critere === "classement") {
        updateTotalCount(data.total_publications_classees || 0, "Publications Classées");
        if (critere2 === "source_classements" && data.source_classements) {
          createMainChart(data.source_classements, "Nombre de classements par source", "bar", "nom", "total");
        } else if (critere2 === "classements" && data.classements) {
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
    }
    return cookieValue;
  }
  