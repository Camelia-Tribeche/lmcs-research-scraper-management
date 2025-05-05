document.addEventListener("DOMContentLoaded", function () {
    const assistantsTableBody = document.getElementById("assistans-list");

    async function fetchAssistants() {
        try {
            const token = localStorage.getItem("accessToken");
            const response = await fetch("http://127.0.0.1:8000/api/users/", {
                method: "GET",
                headers: {
                    "Authorization": `Bearer ${token}`,
                    "Content-Type": "application/json"
                }
            });

            const users = await response.json();
            console.log("Utilisateurs reçus :", users);

            // Filtrer les assistants de niveau 1 et 2
            const assistants = users.filter(user => 
               ( user.role === "assistant_niveau_1"  || user.role === "assistant_niveau_2") && (user.is_active==true )
                        );

            console.log("Assistants trouvés :", assistants);
            afficherAssistants(assistants);

        } catch (error) {
            console.error("Erreur :", error);
        }
    }

    function afficherAssistants(assistants) {
        assistantsTableBody.innerHTML = "";  
        assistants.forEach(assistant => {
            const row = document.createElement("tr");
            row.dataset.utilisateur_id = assistant.utilisateur_id;
            row.dataset.role = assistant.role;
    
            row.innerHTML = `
                <td><img src=${assistant.photo ? assistant.photo : '../pics/Pdp_default.png'} alt="">${assistant.first_name} ${assistant.last_name}</td>
                <td>${assistant.role.replace("_", " ")}</td>

              <td class="colonne-tache-cell">
               <button class="assign-btn" data-id="${assistant.utilisateur_id}" data-nom="${assistant.first_name} ${assistant.last_name}" style="display: none;">+</button>
             </td>

            `;
    
            assistantsTableBody.appendChild(row);
        });
    
        // Ajout des écouteurs pour chaque bouton "+"
        document.querySelectorAll(".assign-btn").forEach(button => {
            button.addEventListener("click", () => {
                const nom = button.dataset.nom;
                const id = button.dataset.id;
                ouvrirPopup(nom, id);
            });
        });
    }
    
    function ouvrirPopup(nom, id) {
        const popup = document.getElementById("popupTache");
        const nameDisplay = document.getElementById("assistantName");
    
        nameDisplay.textContent = `Tâche pour ${nom}`;
        popup.dataset.assistantId = id;
        popup.style.display = "flex";
    }
    

    fetchAssistants();
});
document.addEventListener("DOMContentLoaded", function () {
    document.querySelector(".close-btn").addEventListener("click", function () {
        document.getElementById("popupTache").style.display = "none";
    });
});



