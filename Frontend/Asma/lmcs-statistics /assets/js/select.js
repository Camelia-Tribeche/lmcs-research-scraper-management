
/**
 * LMCS Research Platform - Statistics Selection Page
 * Handles form interactions and stores selections in localStorage
 */

document.addEventListener("DOMContentLoaded", () => {
  console.log("Selection page loaded")

  // Initialize Lucide icons
  if (window.lucide) {
    window.lucide.createIcons()
  }

  // DOM Elements
  const criterion1Select = document.getElementById("criterion1")
  const criterion2Select = document.getElementById("criterion2")
  const startDateInput = document.getElementById("startDate")
  const endDateInput = document.getElementById("endDate")
  const submitBtn = document.getElementById("submitBtn")

  // Log DOM elements to check if they exist
  console.log("Form elements:", {
    criterion1Select,
    criterion2Select,
    startDateInput,
    endDateInput,
    submitBtn,
  })

  if (!criterion1Select || !criterion2Select || !submitBtn) {
    console.error("Required form elements not found!")
    alert("Required form elements not found. Please check your HTML.")
    return
  }

  // Criterion 2 options based on Criterion 1 selection
  // FIXED: Keys now match the values in the HTML select element
  const criterion2Options = {
    chercheur: [
      { value: "quality", text: "Répartition des chercheurs par qualité" },
      { value: "grade", text: "Répartition des chercheurs par grade" },
      { value: "top-publications", text: "Top 5 chercheurs avec le plus de publications" },
      { value: "top-hindex", text: "Top 5 chercheurs avec le plus grand H-index" },
    ],
    publication: [
      { value: "total", text: "Nombre total de publications" },
      { value: "yearly", text: "Nombre de publications par année" },
      { value: "type", text: "Répartition des publications par type" },
      { value: "ranking", text: "Classement des publications" },
    ],
    "journal/conf": [
      { value: "top", text: "Top conférences/journaux les plus publiés" },
      { value: "frequency", text: "Répartition des publications par périodicité" },
    ],
  }

  // Update Criterion 2 options when Criterion 1 changes
  criterion1Select.addEventListener("change", () => {
    console.log("Criterion 1 changed:", criterion1Select.value)

    // Clear existing options
    criterion2Select.innerHTML = '<option value="" disabled selected>Critère 02</option>'

    if (criterion1Select.value) {
      // Enable the select
      criterion2Select.disabled = false

      // Add new options
      const options = criterion2Options[criterion1Select.value] || []
      options.forEach((option) => {
        const optionElement = document.createElement("option")
        optionElement.value = option.value
        optionElement.textContent = option.text
        criterion2Select.appendChild(optionElement)
      })
    } else {
      criterion2Select.disabled = true
    }
  })

  // Date validation functions
  const isValidDateFormat = (dateString) => {
    // Check if the date matches DD/MM/YYYY format
    const regex = /^(\d{2})\/(\d{2})\/(\d{4})$/
    return regex.test(dateString)
  }

  const parseDate = (dateString) => {
    // Parse date from DD/MM/YYYY format to a Date object
    const [day, month, year] = dateString.split("/").map(Number)
    return new Date(year, month - 1, day) // month is 0-indexed in JS Date
  }

  const isValidDate = (dateString) => {
    if (!isValidDateFormat(dateString)) {
      return false
    }

    const date = parseDate(dateString)

    // Extract components from the parsed date
    const [day, month, year] = dateString.split("/").map(Number)

    // Check if the date is valid by comparing original values with parsed date values
    return (
      date.getDate() === day &&
      date.getMonth() === month - 1 && // month is 0-indexed in JS Date
      date.getFullYear() === year &&
      !isNaN(date.getTime()) // Check if date is not Invalid Date
    )
  }

  // Handle form submission
  submitBtn.addEventListener("click", (e) => {
    e.preventDefault()
    console.log("Form submitted")

    // Basic validation
    if (!criterion1Select.value) {
      alert("Veuillez sélectionner le Critère 01")
      return
    }

    if (!criterion2Select.value) {
      alert("Veuillez sélectionner le Critère 02")
      return
    }

    const criterion1 = criterion1Select.value
    const criterion1Text = criterion1Select.options[criterion1Select.selectedIndex].text
    const criterion2 = criterion2Select.value
    const criterion2Text = criterion2Select.options[criterion2Select.selectedIndex].text
    const startDate = startDateInput.value
    const endDate = endDateInput.value

    // Validate dates for publications
    if (criterion1 === "publication") {
      if (!startDate || !endDate) {
        alert("Les dates de début et de fin sont requises pour les statistiques de publications")
        return
      }

      if (!isValidDateFormat(startDate) || !isValidDate(startDate)) {
        alert("Format de date de début invalide. Utilisez jj/mm/aaaa")
        return
      }

      if (!isValidDateFormat(endDate) || !isValidDate(endDate)) {
        alert("Format de date de fin invalide. Utilisez jj/mm/aaaa")
        return
      }

      const startDateObj = parseDate(startDate)
      const endDateObj = parseDate(endDate)

      if (startDateObj > endDateObj) {
        alert("La date de fin doit être postérieure à la date de début")
        return
      }
    }

    // Store selections in localStorage
    localStorage.setItem("criterion1", criterion1)
    localStorage.setItem("criterion1Text", criterion1Text)
    localStorage.setItem("criterion2", criterion2)
    localStorage.setItem("criterion2Text", criterion2Text)

    if (startDate) {
      localStorage.setItem("startDate", startDate)
    }

    if (endDate) {
      localStorage.setItem("endDate", endDate)
    }

    console.log("Stored in localStorage:", {
      criterion1,
      criterion1Text,
      criterion2,
      criterion2Text,
      startDate,
      endDate,
    })

    // Navigate to results page
    window.location.href = "stat-result.html"
  })
})

