/**
 * LMCS Research Platform - Settings Page JavaScript
 * Handles form validation, tab switching, and UI interactions
 */

document.addEventListener("DOMContentLoaded", () => {
    // Initialize Lucide icons
    const lucide = window.lucide // Declare lucide variable
    if (lucide) {
      window.lucide.createIcons()
    }
  
    // DOM Elements
    const tabButtons = document.querySelectorAll(".tab-button")
    const tabContents = document.querySelectorAll(".tab-content")
  
    // Tab Switching
    tabButtons.forEach((button) => {
      button.addEventListener("click", () => {
        const tabName = button.getAttribute("data-tab")
  
        // Update active tab button
        tabButtons.forEach((btn) => btn.classList.remove("active"))
        button.classList.add("active")
  
        // Show selected tab content
        tabContents.forEach((content) => {
          content.classList.remove("active")
          if (content.id === `${tabName}-tab`) {
            content.classList.add("active")
          }
        })
      })
    })
  
  
    // Cancel Button (if element exists)
    const cancelBtn = document.getElementById("cancel-btn")
    if (cancelBtn) {
      cancelBtn.addEventListener("click", () => {
        // Confirm before canceling changes
        if (confirm("Êtes-vous sûr de vouloir annuler les modifications?")) {
          window.location.reload()
        }
      })
    }
  
    // Logout Button (if element exists)
    const logoutBtn = document.getElementById("logout-btn")
    if (logoutBtn) {
      logoutBtn.addEventListener("click", (e) => {
        e.preventDefault()
        // Confirm before logging out
        if (confirm("Êtes-vous sûr de vouloir vous déconnecter?")) {
          // Simulate logout
          if (typeof showToast === 'function') {
            showToast("info", "Déconnexion", "Vous avez été déconnecté avec succès.")
          }
          setTimeout(() => {
            window.location.href = "login.html"
          }, 2000)
        }
      })
    }
  
        
      })
    
  
  
