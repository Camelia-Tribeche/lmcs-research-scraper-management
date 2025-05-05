document.addEventListener("DOMContentLoaded", function () {
    const userRole = localStorage.getItem("userRole");
    const statsLink = document.getElementById("statsLink");
    const modal = document.getElementById("statsModal");
    const statsPublicBtn = document.getElementById("statsPublicBtn");
    const statsCriteresBtn = document.getElementById("statsCriteresBtn");
    const closeModalBtn = document.getElementById("closeStatsModal");
  
    function setActiveItem() {
      document.querySelectorAll(".nav-item").forEach(item => {
        item.classList.remove("active");
      });
      statsLink.classList.add("active");
    }
  
    if (userRole === "directeur") {
      statsLink.addEventListener("click", function (e) {
        e.preventDefault();
        setActiveItem(); // active le bloc nav-item parent
        modal.style.display = "block";
      });
  
      statsPublicBtn.addEventListener("click", function () {
        window.location.href = "../stats/public.html";
      });
  
      statsCriteresBtn.addEventListener("click", function () {
        window.location.href = "../stats/stat-select-2.html";
      });
  
      closeModalBtn.addEventListener("click", function () {
        modal.style.display = "none";
      });
  
      // fermer la modale en cliquant en dehors du contenu
      window.addEventListener("click", function (event) {
        if (event.target === modal) {
          modal.style.display = "none";
        }
      });
  
    } else {
      statsLink.addEventListener("click", function () {
        window.location.href = "../stats/public.html";
      });
    }
  });
  