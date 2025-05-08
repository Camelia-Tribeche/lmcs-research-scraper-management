document.addEventListener("DOMContentLoaded", async function () {
    
 
   
 const userId = localStorage.getItem("userId");
 const token = localStorage.getItem("accessToken");
 const role = localStorage.getItem("userRole") || "Role inconnu";
    const taskContainer = document.getElementById("task-list");
    const activityContainer = document.getElementById("activity-list");
    const refreshBtn = document.getElementById("refreshTasks");
    // Récupération des éléments HTML à remplir
    const totalPublicationsElement = document.getElementById("total-publication");
    const totalResearchersElement = document.getElementById("total-chercheur");
    const totalTachesElement = document.getElementById("total-taches");
    const tachesTermineesElement = document.getElementById("nbtaches-terminees");
    const assignedToId = localStorage.getItem("userId"); 
    // URLs des APIs
    const apiStatsTachesUrl = "http://127.0.0.1:8000/assistant/statistics/";
    const apiGeneralStatsUrl = "http://127.0.0.1:8000/statistiques/";
    async function fetchTacheStats() {
        try {
          const response = await fetch(apiStatsTachesUrl, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ assigned_to_id: assignedToId })
          });
          if (!response.ok) throw new Error(`Erreur HTTP ${response.status}`);
          return await response.json();
        } catch (error) {
          console.error("Erreur de récupération des statistiques de tâches :", error);
          return null;
        }
      }
    
      // 2. Récupération des statistiques générales (chercheurs, publications)
      async function fetchGeneralStat(critere, params = {}) {
        try {
          const response = await fetch(apiGeneralStatsUrl, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ critere, ...params })
          });
          if (!response.ok) throw new Error(`Erreur HTTP ${response.status}`);
          return await response.json();
        } catch (error) {
          console.error(`Erreur de récupération pour ${critere} :`, error);
          return null;
        }
      }
    
      // 3. Mettre à jour toutes les cards
      async function updateDashboard() {
        // taches
        const tacheData = await fetchTacheStats();
        if (tacheData) {
          // Tâches terminées
           const termine = tacheData.taches_par_statut.find(t => t.status === "termine");
           tachesTermineesElement.textContent = termine ? termine.total : "0";

          // Tâches à traiter = en cours + en attente
            const enCours = tacheData.taches_par_statut.find(t => t.status === "en_cours");
            const enAttente = tacheData.taches_par_statut.find(t => t.status === "en_attente");

            const totalTraiter = (enCours?.total || 0) + (enAttente?.total || 0);
            totalTachesElement.textContent = totalTraiter;
        }
    
        // Publications
        const pubData = await fetchGeneralStat("publication");
        if (pubData) {
          totalPublicationsElement.textContent = pubData.total_publications ?? "N/A";
        }
    
        // Chercheurs
        const chercheurData = await fetchGeneralStat("chercheur");
        if (chercheurData) {
          totalResearchersElement.textContent = chercheurData.total_chercheurs ?? "N/A";
        }
      }
    async function loadTasks() {
        try {
            const response = await fetch("http://127.0.0.1:8000/api/tasks/list/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify({})
            });
    
            const data = await response.json();
            taskContainer.innerHTML = ""; // Vider avant de recharger
            activityContainer.innerHTML = "";
    
            if (!data.tâches || data.tâches.length === 0) {
                taskContainer.innerHTML = "<p>Aucune tâche pour le moment.</p>";
                return;
            }
    
            // Séparer les tâches
            const terminees = data.tâches.filter(t => t.statut === "termine");
            const nonTerminees = data.tâches.filter(t => t.statut === "en_attente" || t.statut === "en_cours");
    
            // Tâches non terminées → .task-list
            if (nonTerminees.length === 0) {
                taskContainer.innerHTML = "<p>Aucune tâche pour le moment.</p>";
            } else {
            nonTerminees.forEach(task => {
                const taskDiv = document.createElement("div");
                taskDiv.className = "task-item";
    
                const statusText = task.statut.replace("_", " ");
    
                taskDiv.innerHTML = `
                    <div class="task-info">
                        <div class="task-circle ${task.statut}"></div>
                        <div class="task-text">
                            <h4>${task.titre}</h4>
                            <p class="status">${statusText}</p>
                        </div>
                    </div>
                    <button class="task-button" onclick="openModal(${task.id})">Traiter</button>
                `;
                taskDiv.querySelector(".task-info").addEventListener("click", () => {
                    openDetailsModal(task);
                });
    
                taskContainer.appendChild(taskDiv);
            });
        }
    
            // Tâches terminées → .activity-list
            if (terminees.length === 0) {
                activityContainer.innerHTML = "<p>Aucune tâche terminée pour le moment.</p>";
            } else {
            terminees.forEach(task => {
                
                //
                const item = document.createElement("div");
                item.className = "activity-item";
                   item.innerHTML = `
                       <div class="activity-info">
                           <div class="activity-circle"></div>
                           <div class="activity-text">
                               <h4>${task.titre}</h4>
                               
                           </div>
                       </div>
                      <span class="change-status" onclick="openModal(${task.id})">changer</span>
                   `;
                   activityContainer.appendChild(item);
                //
                item.querySelector(".activity-info").addEventListener("click", () => {
                    openDetailsModal(task);
                });
            
            });
        }
    
            // Chargement de l’utilisateur (comme avant)
            const resphoto = await fetch(`http://127.0.0.1:8000/api/users/${userId}/`, {
                headers: { "Authorization": `Bearer ${token}` }
            });
    
            if (!resphoto.ok) throw new Error("Erreur lors de la récupération du profil");
    
            const user = await resphoto.json();     
            document.getElementById("user-photo").src = user.photo || "../../image/profile_default.png";
            const nomComplet = `${user.last_name} ${user.first_name}`;           
            document.getElementById("user-name").textContent = nomComplet;
            document.getElementById("user-email").textContent = user.email;
    
        } catch (error) {
            console.error("Erreur lors du chargement des tâches :", error);
            taskContainer.innerHTML = "<p>Erreur de chargement des tâches.</p>";
        }
    }
    function openDetailsModal(task) {
        document.getElementById("detailTitle").innerText = task.titre;
        document.getElementById("detailDescription").innerText = task.description;
        document.getElementById("created_at").innerText = task.créée_le;
        document.getElementById("detailDeadline").innerText = task.deadline;
        document.getElementById("detailStatus").innerText = task.statut.replace("_", " ");
        document.getElementById("detailAssignedBy").innerText = "Directeur";
    
        document.getElementById("taskDetailsModal").style.display = "block";
    }
    document.querySelector(".close-details").addEventListener("click", () => {
        document.getElementById("taskDetailsModal").style.display = "none";
    });
    
    
    // Ouvrir la popup
function openModal(taskId) {
    document.getElementById("modalTaskId").value = taskId;
    document.getElementById("statusModal").style.display = "block";
}
window.openModal = openModal;

// Fermer la popup
document.querySelector(".close-btn").addEventListener("click", () => {
    document.getElementById("statusModal").style.display = "none";
});

// Soumission du formulaire
document.getElementById("statusForm").addEventListener("submit", async function (e) {
    e.preventDefault();

    const taskId = document.getElementById("modalTaskId").value;
    const newStatus = document.querySelector('input[name="status"]:checked')?.value;

    if (!newStatus) {
        alert("Veuillez choisir un statut.");
        return;
    }

    try {
        const response = await fetch("http://127.0.0.1:8000/api/tasks/update-status/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${localStorage.getItem("accessToken")}`
            },
            body: JSON.stringify({
                task_id: taskId,
                new_status: newStatus
            })
        });

        const result = await response.json();
        if (response.ok) {
            showToast("Statut mis à jour avec succès ✅", "success");
            document.getElementById("statusModal").style.display = "none";
            loadTasks(); // Recharge les tâches
            updateDashboard();
        } else {
            showToast("Erreur : " + (result.error || "inconnue"), "error");
        }

    } catch (error) {
        console.error("Erreur lors de la mise à jour du statut :", error);
        alert("Erreur réseau.");
    }
});
    

    // Chargement initial
    loadTasks();
    updateDashboard();
    

    // Bouton de rafraîchissement
    if (refreshBtn) {
        refreshBtn.addEventListener("click", () => {
            loadTasks();
            updateDashboard();
            showToast("Liste actualisée", "info");
        });
    }
});

//toast//
function showToast(message, type = "info") {
    const toast = document.createElement("div");
    toast.classList.add("toast");

    // Style dynamique selon le type
    if (type === "success") toast.style.backgroundColor = "#28a745";
    if (type === "error") toast.style.backgroundColor = "#dc3545";
    if (type === "warning") toast.style.backgroundColor = "#ffc107";
    
    toast.innerText = message;

    const container = document.getElementById("toastContainer");
    container.appendChild(toast);

    // Auto remove après animation
    setTimeout(() => {
        toast.remove();
    }, 3000);
}