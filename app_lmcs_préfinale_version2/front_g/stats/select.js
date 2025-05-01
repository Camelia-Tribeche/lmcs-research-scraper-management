/**
 * LMCS Research Platform - Statistics Selection Page
 * Handles form interactions and stores selections in localStorage
 */

document.addEventListener("DOMContentLoaded", () => {
    console.log("Selection page loaded");
  
    // Initialize Lucide icons
    if (window.lucide) {
      window.lucide.createIcons();
    }
  
    // DOM Elements
    const criterion1Select = document.getElementById("criterion1");
    const criterion2Select = document.getElementById("criterion2");
    const startDateInput = document.getElementById("startDate");
    const endDateInput = document.getElementById("endDate");
    const submitBtn = document.getElementById("submitBtn");
  
    // Log DOM elements to check if they exist
    console.log("Form elements:", {
      criterion1Select,
      criterion2Select,
      startDateInput,
      endDateInput,
      submitBtn,
    });
  
    if (!criterion1Select || !criterion2Select || !submitBtn) {
      console.error("Required form elements not found!");
      alert("Required form elements not found. Please check your HTML.");
      return;
    }
  
    // Criterion 2 options based on Criterion 1 selection
    const criterion2Options = {
      chercheur: [
        { value: "total", text: "Nombre total de chercheurs" },
        { value: "actifs", text: "Nombre de chercheurs actifs" },
        { value: "inactifs", text: "Nombre de chercheurs inactifs" },
        { value: "quality", text: "Répartition des chercheurs par qualité" },
        { value: "grade", text: "Répartition des chercheurs par grade" },
        { value: "top-hindex", text: "Top 5 chercheurs avec le plus grand H-index" },
        { value: "top-publications", text: "Top 5 chercheurs avec le plus de publications" },
        { value: "internes", text: "Nombre de chercheurs internes" },
        { value: "externes", text: "Nombre de chercheurs externes" },
      ],
      publication: [
        { value: "total", text: "Nombre total de publications" },
        { value: "yearly", text: "Nombre de publications par année" },
        { value: "top_editeurs", text: "Top 5 éditeurs" },
        { value: "total_citations", text: "Total des citations" },
        { value: "moyenne_citations", text: "Moyenne des citations par publication" },
        { value: "top_citations", text: "Top 5 publications avec le plus de citations" },
        { value: "top_numero_parution", text: "Top numéros de parution" },
        { value: "top_volumes", text: "Top volumes" },
        { value: "type", text: "Répartition des publications par type" },
        { value: "ranking", text: "Classement des publications" },
      ],
      "journal/conf": [
        { value: "par_type", text: "Répartition par type (Conférence/Journal)" },
        { value: "top", text: "Top conférences/journaux les plus publiés" },
        { value: "frequency", text: "Répartition des publications par périodicité" },
        { value: "internes", text: "Nombre de conférences/journaux internes" },
        { value: "externes", text: "Nombre de conférences/journaux externes" },
      ],
      utilisateur: [
        { value: "total", text: "Total des utilisateurs" },
        { value: "par_role", text: "Répartition des utilisateurs par rôle" },
        { value: "actifs", text: "Utilisateurs actifs" },
        { value: "inactifs", text: "Utilisateurs inactifs" },
        { value: "top_connexions", text: "Top 5 dernières connexions" },
        { value: "ajoutés_entre_les_dates", text: "Utilisateurs ajoutés entre les dates" },
      ],
      classement: [
        { value: "source_classements", text: "Nombre de classements par source" },
        { value: "classements", text: "Nombre de publications par classement" },
      ],
    };
  
    // Update Criterion 2 options when Criterion 1 changes
    criterion1Select.addEventListener("change", () => {
      console.log("Criterion 1 changed:", criterion1Select.value);
  
      // Clear existing options
      criterion2Select.innerHTML = '<option value="" disabled selected>Critère 02</option>';
  
      if (criterion1Select.value) {
        // Enable the select
        criterion2Select.disabled = false;
  
        // Add new options
        const options = criterion2Options[criterion1Select.value] || [];
        options.forEach((option) => {
          const optionElement = document.createElement("option");
          optionElement.value = option.value;
          optionElement.textContent = option.text;
          criterion2Select.appendChild(optionElement);
        });
      } else {
        criterion2Select.disabled = true;
      }
    });
  
    // Date validation functions
    const isValidDateFormat = (dateString) => {
      // Check if the date matches DD/MM/YYYY format
      const regex = /^(\d{2})\/(\d{2})\/(\d{4})$/;
      return regex.test(dateString);
    };
  
    const parseDate = (dateString) => {
      // Parse date from DD/MM/YYYY format to a Date object
      const [day, month, year] = dateString.split("/").map(Number);
      return new Date(year, month - 1, day); // month is 0-indexed in JS Date
    };
  
    const isValidDate = (dateString) => {
      if (!isValidDateFormat(dateString)) {
        return false;
      }
  
      const date = parseDate(dateString);
  
      // Extract components from the parsed date
      const [day, month, year] = dateString.split("/").map(Number);
  
      // Check if the date is valid by comparing original values with parsed date values
      return (
        date.getDate() === day &&
        date.getMonth() === month - 1 && // month is 0-indexed in JS Date
        date.getFullYear() === year &&
        !isNaN(date.getTime()) // Check if date is not Invalid Date
      );
    };
  
    // Handle form submission
    submitBtn.addEventListener("click", (e) => {
      e.preventDefault();
      console.log("Form submitted");
  
      // Basic validation
      if (!criterion1Select.value) {
        alert("Veuillez sélectionner le Critère 01");
        return;
      }
  
      if (!criterion2Select.value) {
        alert("Veuillez sélectionner le Critère 02");
        return;
      }
  
      const criterion1 = criterion1Select.value;
      const criterion1Text = criterion1Select.options[criterion1Select.selectedIndex].text;
      const criterion2 = criterion2Select.value;
      const criterion2Text = criterion2Select.options[criterion2Select.selectedIndex].text;
      const startDate = startDateInput.value;
      const endDate = endDateInput.value;
  
      // Validate dates for publications and utilisateurs
      if (criterion1 === "publication" || criterion1 === "utilisateur") {
        if (criterion2 === "yearly" || criterion2 === "total_citations" || criterion2 === "moyenne_citations" || criterion2 === "top_citations" || criterion2 === "top_editeurs" || criterion2 === "top_numero_parution" || criterion2 === "top_volumes" || criterion2 === "ajoutés_entre_les_dates") {
          if (!startDate || !endDate) {
            alert(`Les dates de début et de fin sont requises pour les statistiques de ${criterion1}`);
            return;
          }
  
          if (!isValidDateFormat(startDate) || !isValidDate(startDate)) {
            alert("Format de date de début invalide. Utilisez jj/mm/aaaa");
            return;
          }
  
          if (!isValidDateFormat(endDate) || !isValidDate(endDate)) {
            alert("Format de date de fin invalide. Utilisez jj/mm/aaaa");
            return;
          }
  
          const startDateObj = parseDate(startDate);
          const endDateObj = parseDate(endDate);
  
          if (startDateObj > endDateObj) {
            alert("La date de fin doit être postérieure à la date de début");
            return;
          }
        }
      }
  
      // Store selections in localStorage
      localStorage.setItem("criterion1", criterion1);
      localStorage.setItem("criterion1Text", criterion1Text);
      localStorage.setItem("criterion2", criterion2);
      localStorage.setItem("criterion2Text", criterion2Text);
  
      if (startDate) {
        localStorage.setItem("startDate", startDate);
      }
  
      if (endDate) {
        localStorage.setItem("endDate", endDate);
      }
  
      console.log("Stored in localStorage:", {
        criterion1,
        criterion1Text,
        criterion2,
        criterion2Text,
        startDate,
        endDate,
      });
  
      // Navigate to results page
      window.location.href = "stat-result.html";
    });
  });