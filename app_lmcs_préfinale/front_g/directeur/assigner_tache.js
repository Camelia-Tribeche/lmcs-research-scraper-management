document.addEventListener("DOMContentLoaded", function () {
    const assignBtn = document.getElementById("assignTaskBtn");
    const titleInput = document.getElementById("taskTitle");
    const descriptionInput = document.getElementById("taskDescription");
    const deadlineInput = document.getElementById("taskDeadline");
    const popup = document.getElementById("popupTache");
    const tachesList = document.getElementById("taches-list");

    assignBtn.addEventListener("click", async () => {
        const title = titleInput.value.trim();
        const description = descriptionInput.value.trim();

        const deadline = new Date(deadlineInput.value);
        const formattedDeadline = deadline.toISOString(); 
        const deadlineWithTimezone = formattedDeadline.slice(0, 19).replace("T", " ");

        const assistantId = popup.dataset.assistantId;
        const nomComplet = document.getElementById("assistantName").textContent.replace("Tâche pour ", "");

        if (!title || !description || !deadline || !assistantId) {
            alert("Merci de remplir tous les champs.");
            return;
        }

        try {
            const token = localStorage.getItem("accessToken");

            const response = await fetch("http://127.0.0.1:8000/api/tasks/create/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${token}`
                },
                body: JSON.stringify({
                    title: title,
                    description: description,
                    deadline: deadlineWithTimezone,  // format attendu par le backend
                    assigned_to_id: parseInt(assistantId)
                })
            });

            if (!response.ok) {
                const err = await response.json();
                throw new Error(err.error || "Erreur lors de l'envoi de la tâche");
            }

            const nouvelleTache = await response.json();

            // Ajouter dans la table des tâches
            const newRow = document.createElement("tr");
            newRow.innerHTML = `
                <td>${title}</td>
                <td>${nomComplet}</td>
                <td>${nouvelleTache.status || "Non commencée"}</td>
            `;
            tachesList.appendChild(newRow);

            // Réinitialiser et fermer
            titleInput.value = "";
            descriptionInput.value = "";
            deadlineInput.value = "";
            popup.style.display = "none";

        } catch (error) {
            console.error("Erreur lors de l'ajout de la tâche :", error);
            alert("Impossible d’assigner la tâche.");
        }
    });
});
