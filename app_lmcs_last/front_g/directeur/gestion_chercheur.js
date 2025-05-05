document.addEventListener("DOMContentLoaded", () => {
    function toggleCheckboxes(type) {
        const listContainer = document.getElementById("chercheurs-list");
        const selectionHeader = listContainer.parentElement.querySelector("thead .selection-header");
        const rows = listContainer.querySelectorAll("tr");

        if (selectionHeader.style.display === "none") {
            selectionHeader.style.display = "table-cell";
            rows.forEach(row => {
                const checkboxCell = row.insertCell(0);
                const checkbox = document.createElement("input");
                checkbox.type = "checkbox";
                checkbox.classList.add("checkbox");
                checkbox.addEventListener("change", () => handleCheckboxChange());
                checkboxCell.appendChild(checkbox);
            });
        } else {
            selectionHeader.style.display = "none";
            rows.forEach(row => {
                row.deleteCell(0);
            });
        }
    }

    function handleCheckboxChange() {
        const checkedCheckboxes = document.querySelectorAll("#chercheurs-list input[type='checkbox']:checked");
        if (checkedCheckboxes.length > 0) {
            document.getElementById("confirmModalchercheur").style.display = "block";
        }
    }

    function confirmDeletion() {
        const listContainer = document.getElementById("chercheurs-list");
        const checkboxes = listContainer.querySelectorAll("input[type='checkbox']:checked");

        if (checkboxes.length === 0) {
            showModal("Veuillez sélectionner au moins un chercheur à supprimer.");
            setTimeout(hideModal,3000);
            return;
        }

        const accessToken = localStorage.getItem("accessToken");

        checkboxes.forEach(checkbox => {
            const row = checkbox.closest("tr");
            const userId = row.dataset.utilisateur_id;
            const role = row.dataset.role;

            fetch(`http://127.0.0.1:8000/api/users/${userId}/edit/`, {
                method: "PATCH",
                headers: {
                    "Content-Type": "application/json",
                    "Authorization": `Bearer ${accessToken}`,
                },
                body: JSON.stringify({
                    is_active: false,
                    role: role
                }),
            })
            .then(response => {
                if (!response.ok) {
                    throw new Error(`Erreur lors de la suppression de l'utilisateur ${userId}`);
                }
                console.log(`Utilisateur ${userId} désactivé.`);
                row.remove();
            })
            .catch(error => {
                console.error(error);
            });
        });

        document.getElementById("confirmModalchercheur").style.display = "none";
        showModal(`${checkboxes.length} chercheur(s) supprimé(s) avec succès.`);
        setTimeout(hideModal,3000);
    }

    // Event listener pour ouvrir les cases à cocher
    const removeChercheurBtn = document.getElementById("removeChercheurBtn");
    if (removeChercheurBtn) {
        removeChercheurBtn.addEventListener("click", () => {
            toggleCheckboxes('chercheur');
        });
    }
    function showModal(message) {
        document.getElementById("modalMessage").textContent = message;
        document.getElementById("loadingModal").style.display = "block";
      }
      
      function hideModal() {
        document.getElementById("loadingModal").style.display = "none";
      }
    // Event listener bouton "Oui" dans la modale
    document.getElementById("confirmYesBtn").addEventListener("click", () => {
        confirmDeletion();
    });

    // Event listener bouton "Non" pour fermer la modale
    document.getElementById("confirmNoBtn").addEventListener("click", () => {
        document.getElementById("confirmModalchercheur").style.display = "none";
    });
});

