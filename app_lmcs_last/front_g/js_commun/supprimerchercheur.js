document.addEventListener("DOMContentLoaded", () => {
// Fonction pour afficher/masquer la colonne "Sélectionner" et les cases à cocher
function toggleCheckboxes(type) {
    const listContainer = type === 'chercheur' ? document.getElementById("chercheurs-list") : document.getElementById("assistans-list");
    const selectionHeader = listContainer.parentElement.querySelector("thead .selection-header");
    // La colonne "Sélectionner"
    const rows = listContainer.querySelectorAll("tr");

    // Si la colonne "Sélectionner" est cachée, on l'affiche
    if (selectionHeader.style.display === "none") {
        selectionHeader.style.display = "table-cell"; // On affiche la colonne
        // Ajout des cases à cocher pour chaque ligne de la table
        rows.forEach(row => {
            const checkboxCell = row.insertCell(0); // Insertion d'une cellule pour la case à cocher
            const checkbox = document.createElement("input");
            checkbox.type = "checkbox";
            checkbox.classList.add("checkbox");
            checkboxCell.appendChild(checkbox);
        });
        
        // Afficher le bouton de confirmation
        console.log("Bouton de confirmation affiché pour le type : " + type); // Pour déboguer
        document.getElementById(`confirm-${type}`).style.display = "inline-block";  // Utiliser inline-block au lieu de block
        
    } else {
        // Si la colonne "Sélectionner" est visible, on la cache et on supprime les cases à cocher
        selectionHeader.style.display = "none"; // Masquer la colonne
        rows.forEach(row => {
            row.deleteCell(0); // Supprimer la cellule contenant la case à cocher
        });
        
        // Masquer le bouton de confirmation
        document.getElementById(`confirm-${type}`).style.display = "none";
    }
}

function confirmDeletion(type) {
    const listContainer = type === 'chercheur' ? document.getElementById("chercheurs-list") : document.getElementById("assistans-list");
    const checkboxes = listContainer.querySelectorAll("input[type='checkbox']:checked");

    // Vérifier si des éléments sont sélectionnés
    if (checkboxes.length === 0) {
        alert("Veuillez sélectionner au moins un élément à supprimer.");
        return;
    }

    const accessToken = localStorage.getItem("accessToken");
    console.log("AccessToken:", accessToken);

    checkboxes.forEach(checkbox => {
        const row = checkbox.closest("tr");
        const userId = row.dataset.utilisateur_id;
        const role = row.dataset.role;


    
        console.log("userId:", userId);  // Pour vérifier si l'ID est correct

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
            row.remove();  // Optionnel : supprime la ligne du DOM
        })
        .catch(error => {
            console.error(error);
        });
    });

    // Masquer le bouton "Confirmer"
    document.getElementById(`confirm-${type}`).style.display = "none";
    alert(`${checkboxes.length} élément(s) supprimé(s) avec succès.`);
}


    // Event listener pour "Supprimer chercheur"
    document.querySelector(".remove-researcher").addEventListener("click", () => {
        toggleCheckboxes('chercheur');
    });

    // Event listener pour "Supprimer assistant"
    document.querySelector(".remove-assist").addEventListener("click", () => {
        toggleCheckboxes('assistant');
    });
    // Event listener pour confirmer la suppression des chercheurs
    document.getElementById("confirm-chercheur").addEventListener("click", () => {
        confirmDeletion('chercheur');
    });

    // Event listener pour confirmer la suppression des assistants
    document.getElementById("confirm-assistant").addEventListener("click", () => {
        confirmDeletion('assistant');
    });
})



