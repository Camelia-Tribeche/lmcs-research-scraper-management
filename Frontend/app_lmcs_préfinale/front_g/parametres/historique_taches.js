document.addEventListener("DOMContentLoaded", () => {
    fetchTaskHistory();
  });
  const token = localStorage.getItem("accessToken");
  function fetchTaskHistory() {
    fetch("http://127.0.0.1:8000/api/tasks/historique/", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${token}`
      }
    })
    .then(response => response.json())
    .then(data => {
      const tableBody = document.getElementById("task-table-body");
      tableBody.innerHTML = ""; // on vide le tableau avant d’ajouter les lignes
        console.log("data recues par l'api:",data);
      data.historique_taches.forEach(task => {
        const row = document.createElement("tr");
  
        row.innerHTML = `
          <td>${task.titre}</td>
          <td>${(task.assignée_à && task.assignée_à.nom.trim()) ? task.assignée_à.nom : "Inconnu"}</td>
          <td><span class="status ${getStatusClass(task.statut)}">${formatStatus(task.statut)}</span></td>
          <td>${formatDate(task.échéance)}</td>
        `;
  
        tableBody.appendChild(row);
      });
    })
    .catch(error => {
      console.error("Erreur lors de la récupération des tâches :", error);
    });
  }
  
  function getStatusClass(status) {
    switch (status.toLowerCase()) {
      case "termine":
        return "completed";
      case "en_cours":
        return "in-progress";
      case "en_attente":
        return "pending";
      default:
        return "";
    }
  }
  
  function formatStatus(status) {
    switch (status.toLowerCase()) {
      case "termine":
        return "Terminée";
      case "en_cours":
        return "En cours";
      case "en_attente":
        return "En attente";
      default:
        return status;
    }
  }
  
  function formatDate(dateString) {
    const options = { day: "2-digit", month: "2-digit", year: "numeric" };
    return new Date(dateString).toLocaleDateString("fr-FR", options);
  }
  