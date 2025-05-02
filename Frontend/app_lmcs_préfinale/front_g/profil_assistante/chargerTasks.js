document.addEventListener("DOMContentLoaded", async function () {
    
 
   
 const userId = localStorage.getItem("userId");
 const token = localStorage.getItem("accessToken");
 const role = localStorage.getItem("userRole") || "Role inconnu";
    const taskContainer = document.querySelector(".task-list");
    const refreshBtn = document.getElementById("refreshTasks");

    async function loadTasks() {
        try {
            const response = await fetch("http://127.0.0.1:8000/api/tasks/list/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify({}) // on peut ajouter "status": "en_cours" par exemple
            });

            const data = await response.json();
            taskContainer.innerHTML = ""; // Vider avant de recharger
            console.log("tasks",data);
            if (!data.tâches || data.tâches.length === 0) {
                taskContainer.innerHTML = "<p>Aucune tâche pour le moment.</p>";
                return;
            }

            data.tâches.forEach(task => {
                const taskDiv = document.createElement("div");
                taskDiv.className = "task-item";

                const statusText = task.status === "en_cours" ? "en cours" :
                                   task.status === "termine" ? "terminée" : "en attente";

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
                // Quand on clique sur la tâche (mais PAS le bouton)
               taskDiv.querySelector(".task-info").addEventListener("click", () => {
               openDetailsModal(task);
               });

                taskContainer.appendChild(taskDiv);
            });

            const resphoto = await fetch(`http://127.0.0.1:8000/api/users/${userId}/`, {
                headers: {
                  "Authorization": `Bearer ${token}`
                }
              });
                if (!resphoto.ok) throw new Error("Erreur lors de la récupération du profil");
        
                const user = await resphoto.json();     
                document.getElementById("user-photo").src = user.photo || "../../image/profile_default.png";
                     
                const nomUser = user.last_name;
                const prenomUser=user.first_name;
                const emailUser = user.email;
                const nomComplet=`${nomUser} ${prenomUser}`;           
                document.getElementById("user-name").textContent = nomComplet;
                document.getElementById("user-email").textContent = emailUser;

        } catch (error) {
            console.error("Erreur lors du chargement des tâches :", error);
            taskContainer.innerHTML = "<p>Erreur de chargement des tâches.</p>";
        }
    }
    function openDetailsModal(task) {
        document.getElementById("detailTitle").innerText = task.title;
        document.getElementById("detailDescription").innerText = task.description;
        document.getElementById("created_at").innerText = task.created_at;
        document.getElementById("detailDeadline").innerText = task.deadline;
        document.getElementById("detailStatus").innerText = task.status.replace("_", " ");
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
        } else {
            showToast("Erreur : " + (result.error || "inconnue"), "error");
        }

    } catch (error) {
        console.error("Erreur lors de la mise à jour du statut :", error);
        alert("Erreur réseau.");
    }
});

    // === ACTIVITÉS RÉCENTES === //
    const activityContainer = document.querySelector(".activity-list");

    async function loadRecentActivities() {
        try {
            const response = await fetch("http://127.0.0.1:8000/api/tasks/latest-finished/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                }
            });
    
            const data = await response.json();
            activityContainer.innerHTML = "";
    
            if (!data["dernières_tâches_terminées"] || data["dernières_tâches_terminées"].length === 0) {
                activityContainer.innerHTML = "<p>Aucune tâche terminée récemment.</p>";
                return;
            }
    
            data["dernières_tâches_terminées"].forEach(task => {
                const item = document.createElement("div");
                item.className = "activity-item";
                item.innerHTML = `
                    <div class="activity-info">
                        <div class="activity-circle"></div>
                        <div class="activity-text">
                            <h4>${task.titre}</h4>
                            
                        </div>
                    </div>
                    <span class="activity-time">${task.durée_depuis_la_création}</span>
                `;
                activityContainer.appendChild(item);
            });
    
        } catch (error) {
            console.error("Erreur lors du chargement des activités :", error);
            activityContainer.innerHTML = "<p>Erreur lors du chargement.</p>";
        }
    }
    

    // Chargement initial
    loadTasks();
    loadRecentActivities();

    // Bouton de rafraîchissement
    if (refreshBtn) {
        refreshBtn.addEventListener("click", () => {
            loadTasks();
            loadRecentActivities();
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