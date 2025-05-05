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
      { value: "Nombre de chercheurs actifs", text: "Nombre de chercheurs actifs" },
      { value: "Nombre de chercheurs inactifs", text: "Nombre de chercheurs inactifs" },
      { value: "Répartition des chercheurs par qualité", text: "Répartition des chercheurs par qualité" },
      { value: "Répartition des chercheurs par grade", text: "Répartition des chercheurs par grade" },
      { value: "Top 5 chercheurs avec le plus grand H-index", text: "Top 5 chercheurs avec le plus grand H-index" },
      { value: "Top 5 chercheurs avec le plus de publications", text: "Top 5 chercheurs avec le plus de publications" },
      { value: "Nombre de chercheurs internes", text: "Nombre de chercheurs internes" },
      { value: "Nombre de chercheurs externes", text: "Nombre de chercheurs externes" },
    ],
    publication: [
      { value: "Nombre de publications par année", text: "Nombre de publications par année" },
      { value: "Top 5 éditeurs", text: "Top 5 éditeurs" },
      { value: "Moyenne des citations par publication", text: "Moyenne des citations par publication" },
      { value: "Top 5 publications avec le plus de citations", text: "Top 5 publications avec le plus de citations" },
      { value: "Top numéros de parution", text: "Top numéros de parution" },
      { value: "Top volumes", text: "Top volumes" },
      
    ],
    "journal/conf": [
      { value: "Répartition par type (Conférence/Journal)", text: "Répartition par type (Conférence/Journal)" },
      { value: "Top conférences/journaux les plus publiés", text: "Top conférences/journaux les plus publiés" },
      { value: "Répartition des publications par périodicité", text: "Répartition des publications par périodicité" },
      { value: "Nombre de conférences/journaux internes", text: "Nombre de conférences/journaux internes" },
      { value: "Nombre de conférences/journaux externes", text: "Nombre de conférences/journaux externes" },
    ],
    utilisateur: [
      { value: "Répartition des utilisateurs par rôle", text: "Répartition des utilisateurs par rôle" },
      { value: "Utilisateurs actifs", text: "Utilisateurs actifs" },
      { value: "Utilisateurs inactifs", text: "Utilisateurs inactifs" },
      { value: "Utilisateurs ajoutés entre les dates", text: "Utilisateurs ajoutés entre les dates" },
    ],
    classement: [
      { value: "Nombre de classements par source", text: "Nombre de classements par source" },
      { value: "Nombre de publications par classement", text: "Nombre de publications par classement" },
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

    let dateError = false; // Flag to track date errors

    // Validate dates for publications and utilisateurs
    if (criterion1 === "publication" || criterion1 === "utilisateur") {
      if (
        criterion2 === "Nombre de publications par année" ||
        criterion2 === "Top 5 éditeurs" ||
        criterion2 === "Moyenne des citations par publication" ||
        criterion2 === "Top 5 publications avec le plus de citations" ||
        criterion2 === "Top numéros de parution" ||
        criterion2 === "Top volumes" ||
        criterion2 === "Répartition des publications par type" ||
        criterion2 === "Classement des publications" ||
        criterion2 === "Utilisateurs ajoutés entre les dates"
      ) {
        // Make date required for "Utilisateurs ajoutés entre les dates"
        if (criterion2 === "Utilisateurs ajoutés entre les dates") {
          if (!startDate || !endDate) {
            dateError = true;
            alert("Les dates de début et de fin sont requises pour cette sélection.");
          }
        }
        if (startDate || endDate) { // Vérifie si l'une des dates est renseignée
          if (!isValidDateFormat(startDate) || !isValidDate(startDate) || !isValidDateFormat(endDate) || !isValidDate(endDate)) {
            dateError = true;
            alert("Veuillez entrer une date valide au format jj/mm/aaaa.");
          } else {
            const startDateObj = parseDate(startDate);
            const endDateObj = parseDate(endDate);
            if (startDateObj > endDateObj) {
              dateError = true;
              alert("La date de fin doit être postérieure à la date de début");
            }
          }
        }
      }
    }

    if (dateError) {
      return; // Stop submission if there's a date error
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