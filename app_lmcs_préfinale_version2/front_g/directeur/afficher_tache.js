document.addEventListener("DOMContentLoaded", async function () {
    const tachesList = document.getElementById("taches-list");

    async function chargerTaches() {
        try {
            const token = localStorage.getItem("accessToken");
            console.log(token);
            const response = await fetch("http://127.0.0.1:8000/api/tasks/list/", {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                }
            });

            if (!response.ok) {
                throw new Error("Erreur lors du chargement des tâches.");
            }

            const taches = await response.json();
            console.log("Tâches retournées par l'API :", taches);

            // Vider la liste actuelle
            tachesList.innerHTML = "";

            // Boucler sur les tâches et les afficher
            taches.tâches.forEach(tache => {
                if (!tache.est_supprime ) { // si la tâche n'est pas supprimée
                    const newRow = document.createElement("tr");
            
                    newRow.innerHTML = `
                        <td><input type="checkbox" class="delete-checkbox" data-task-id="${tache.id}" ${tache.statut === 'termine' ? '' : 'disabled'}></td>
                        <td>${tache.titre}</td>
                        <td>${(tache.assignée_à && tache.assignée_à.nom.trim()) ? tache.assignée_à.nom : "Inconnu"}</td>
                        <td><span class="statut ${tache.statut}">${tache.statut.replace('_', ' ')}</span></td>
                    `;
            
                    tachesList.appendChild(newRow);
                }
            
            });
        } catch (error) {
            console.error("Erreur lors de l'affichage des tâches :", error);
            alert("Impossible de charger les tâches.");
        }
    }

    // Appel initial
    chargerTaches();
    let selectedTaskId = null;

tachesList.addEventListener("change", function(e) {
    if (e.target.classList.contains("delete-checkbox") && e.target.checked) {
        selectedTaskId = e.target.getAttribute("data-task-id");
        document.getElementById("confirmDeleteModal").style.display = "block";
    }
});

// Confirmer suppression
document.getElementById("confirmDeleteBtn").addEventListener("click", async function () {
    try {
        console.log("selected id ",selectedTaskId);
        const token = localStorage.getItem("accessToken");
        const response = await fetch("http://127.0.0.1:8000/api/tasks/delete/", {
            method: "DELETE",
            headers: {
                "Authorization": `Bearer ${token}`,
                "Content-Type": "application/json"
            },
           
            body: JSON.stringify({ task_id: selectedTaskId })
        });

        if (!response.ok) {
            throw new Error("Erreur lors de la suppression de la tâche.");
        }

        // Fermer la modale et recharger la liste
        document.getElementById("confirmDeleteModal").style.display = "none";
        chargerTaches();

    } catch (error) {
        console.error(error);
        alert("Impossible de supprimer la tâche.");
    }
});

// Annuler suppression
document.getElementById("cancelDeleteBtn").addEventListener("click", function () {
    document.getElementById("confirmDeleteModal").style.display = "none";
});

});
