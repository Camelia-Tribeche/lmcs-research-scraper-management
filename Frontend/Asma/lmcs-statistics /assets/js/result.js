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
  const qualityDistributionChart = document.getElementById("qualityDistributionChart");
  const gradeChart = document.getElementById("gradeChart");
  const totalCountElement = document.getElementById("total-count");
  const criterion1ValueElement = document.getElementById("criterion1-value");
  const criterion2ValueElement = document.getElementById("criterion2-value");
  const numericalLoading = document.getElementById("numerical-loading");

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
    const jwtToken = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzQzMjk1Mzc0LCJpYXQiOjE3NDMyOTE3NzQsImp0aSI6ImE0YTc1ODNkZTUwYTQ1YWM5MzAwZDU3NWQ5OTZmYTM1IiwidXNlcl9pZCI6IjMifQ.H4TuhidAfljWS-X164xP1ovjQIl9R4g4vWZ_N7S11F4";
  
    if (!jwtToken) {
      console.error("JWT token not found. User is likely not logged in.");
      numericalStatsContainer.innerHTML = `<div class="error-message">Vous n'êtes pas connecté.</div>`;
      return;
    }
  
    let apiUrl = 'http://127.0.0.1:8000/statistiques/'; // Assurez-vous que c'est le bon port
    const requestBody = { critere: critere };
  
    if (critere === 'publication' || critere === 'utilisateur') {
      const startYear = startDate ? startDate.split('/')[2] : null;
      const endYear = endDate ? endDate.split('/')[2] : null;
      requestBody.date_debut = startYear;
      requestBody.date_fin = endYear;
    }
  
    console.log("Préparation de la requête fetch vers:", apiUrl, "avec le corps:", requestBody);
  
    // Show loading indicator
    numericalLoading.style.display = "flex";
    numericalStatsContainer.innerHTML = "";
  
    try {
      const response = await fetch(apiUrl, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${jwtToken}`,
          // 'X-CSRFToken': getCookie('csrftoken'),
        },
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
    if (totalCountElement) {
      totalCountElement.textContent = count;
      document.querySelector(".count-label").textContent = label;
    }
  }

  function updateNumericalStats(data) {
    numericalStatsContainer.innerHTML = "";
    if (data && Array.isArray(data)) {
      data.forEach((item) => {
        const statElement = document.createElement("div");
        statElement.classList.add("stat-item");
        const labelKey = item.qualite || item.grade_recherche || item.annee || item.type || item.nom || item.periodicite || item.role || Object.keys(item)[0];
        const valueKey = item.total || item.nb_pub || item.hindex || Object.values(item)[0];
        statElement.innerHTML = `<strong>${labelKey}:</strong> <span>${valueKey}</span>`;
        numericalStatsContainer.appendChild(statElement);
      });
    } else if (data && typeof data === 'object') {
      for (const key in data) {
        const statElement = document.createElement("div");
        statElement.classList.add("stat-item");
        statElement.innerHTML = `<strong>${key}:</strong> <span>${data[key]}</span>`;
        numericalStatsContainer.appendChild(statElement);
      }
    }
  }

  function updateChart(ctx, data, title, type, labelKey = 'label', valueKey = 'count') {
    if (!ctx) return;
    new Chart(ctx, {
      type: type,
      data: {
        labels: data.map((d) => d[labelKey]),
        datasets: [
          {
            label: title,
            data: data.map((d) => d[valueKey]),
            backgroundColor: ["#7b8af9", "#d8b4fe", "#93c5fd", "#6A5ACD", "#7B68EE"],
            borderWidth: 1,
          },
        ],
      },
      options: { responsive: true },
    });
  }

  function updateUI(data, critere, critere2) {
    if (critere === "chercheur") {
      updateTotalCount(data.total_chercheurs || (data.actifs + data.inactifs) || 0, "Chercheurs");
      if (critere2 === "quality" && data.par_qualite) {
        updateNumericalStats(data.par_qualite);
        updateChart(qualityDistributionChart, data.par_qualite, "Distribution des chercheurs par qualité", "doughnut", 'qualite', 'total');
        document.getElementById('grade-chart-container').style.display = "none";
      } else if (critere2 === "grade" && data.par_grade) {
        updateNumericalStats(data.par_grade);
        updateChart(qualityDistributionChart, data.par_grade, "Répartition des chercheurs par grade", "bar", 'grade_recherche', 'total');
        document.getElementById('grade-chart-container').style.display = "block";
        updateChart(gradeChart, data.par_grade, "Répartition des chercheurs par grade", "bar", 'grade_recherche', 'total');
      } else if (critere2 === "top-publications" && data.top_publications) {
        updateNumericalStats(data.top_publications);
        updateChart(qualityDistributionChart, data.top_publications, "Top 5 chercheurs par publications", "bar", 'nom_complet', 'nb_pub');
        document.getElementById('grade-chart-container').style.display = "none";
      } else if (critere2 === "top-hindex" && data.top_hindex) {
        updateNumericalStats(data.top_hindex);
        updateChart(qualityDistributionChart, data.top_hindex, "Top 5 chercheurs par H-index", "bar", 'nom_complet', 'hindex');
        document.getElementById('grade-chart-container').style.display = "none";
      }
    } else if (critere === "publication") {
      updateTotalCount(data.total_publications || 0, "Publications");
      if (critere2 === "yearly" && data.par_annee) {
        updateNumericalStats(data.par_annee);
        updateChart(qualityDistributionChart, data.par_annee, "Nombre de publications par année", "line", 'annee', 'total');
        document.getElementById('grade-chart-container').style.display = "none";
      } else if (critere2 === "type" && data.par_type) {
        updateNumericalStats(data.par_type);
        updateChart(qualityDistributionChart, data.par_type, "Répartition des publications par type", "pie", 'type', 'total');
        document.getElementById('grade-chart-container').style.display = "none";
      } else if (critere2 === "ranking" && data.classement) {
        updateNumericalStats(data.classement);
        updateChart(qualityDistributionChart, data.classement, "Classement des publications", "bar", 'classement', 'total');
        document.getElementById('grade-chart-container').style.display = "none";
      }
    } else if (critere === "journal/conf") {
      updateTotalCount(data.top_conf_journaux?.length || 0, "Journaux/Conférences");
      if (critere2 === "top" && data.top_conf_journaux) {
        updateNumericalStats(data.top_conf_journaux);
        updateChart(qualityDistributionChart, data.top_conf_journaux, "Top conférences/journaux", "bar", 'nom', 'total');
        document.getElementById('grade-chart-container').style.display = "none";
      } else if (critere2 === "frequency" && data.par_periodicite) {
        updateNumericalStats(data.par_periodicite);
        updateChart(qualityDistributionChart, data.par_periodicite, "Répartition par périodicité", "pie", 'periodicite', 'total');
        document.getElementById('grade-chart-container').style.display = "none";
      }
    } else if (critere === "utilisateur") {
      updateTotalCount(data.total_utilisateurs || 0, "Utilisateurs");
      if (critere2 === "role" && data.par_role) {
        updateNumericalStats(data.par_role);
        updateChart(qualityDistributionChart, data.par_role, "Répartition des utilisateurs par rôle", "doughnut", 'role', 'total');
        document.getElementById('grade-chart-container').style.display = "none";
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
  if (document.cookie && document.cookie !== '') {
    const cookies = document.cookie.split(';');
    for (let i = 0; i < cookies.length; i++) {
      const cookie = cookies[i].trim();
      // Does this cookie string begin with the name we want?
      if (cookie.startsWith(name + '=')) {
        cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
        break;
      }
    }
  }
  return cookieValue;
}