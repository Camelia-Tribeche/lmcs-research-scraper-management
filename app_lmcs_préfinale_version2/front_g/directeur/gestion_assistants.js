document.getElementById("assignTaskBtnOpen").addEventListener("click", () => {
    document.querySelectorAll(".assign-btn").forEach(btn => {
      btn.style.display = "inline-block";

    });
    document.getElementById("colonneTache").style.display = "table-cell";
    document.querySelectorAll(".colonne-tache-cell").forEach(cell => {
      cell.style.display = "table-cell";
    });
  });
  document.addEventListener("DOMContentLoaded", () => {
    const assistantsList = document.getElementById("assistans-list");
    const confirmModalassistant = document.getElementById("confirmModalassistant");
    const confirmYesBtn = document.getElementById("confirmYesBtnassist");
    const confirmNoBtn = document.getElementById("confirmNoBtnassist");
    let selectedAssistantRow = null;
  
    function toggleCheckboxes() {
      const selectionHeader = assistantsList.parentElement.querySelector("thead .selection-header");
      const rows = assistantsList.querySelectorAll("tr");
  
      if (selectionHeader.style.display === "none") {
        selectionHeader.style.display = "table-cell";
        rows.forEach(row => {
          const checkboxCell = row.insertCell(0);
          const checkbox = document.createElement("input");
          checkbox.type = "checkbox";
          checkbox.classList.add("checkbox");
          checkbox.addEventListener("change", (e) => {
            if (e.target.checked) {
              selectedAssistantRow = row;
              confirmModalassistant.style.display = "flex";
            }
          });
          checkboxCell.appendChild(checkbox);
        });
      } else {
        selectionHeader.style.display = "none";
        rows.forEach(row => {
          row.deleteCell(0);
        });
      }
    }
  
    function deleteSelectedAssistant() {
      if (!selectedAssistantRow) return;
      const userId = selectedAssistantRow.dataset.utilisateur_id;
      const role = selectedAssistantRow.dataset.role;
      const token = localStorage.getItem("accessToken");
  
      fetch(`http://127.0.0.1:8000/api/users/${userId}/edit/`, {
        method: "PATCH",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${token}`,
        },
        body: JSON.stringify({
          is_active: false,
          role: role
        }),
      })
      .then(response => {
        if (!response.ok) {
          throw new Error("Erreur lors de la suppression.");
        }
        selectedAssistantRow.remove();
        confirmModalassistant.style.display = "none";
        selectedAssistantRow = null;
      })
      .catch(error => {
        console.error(error);
        confirmModalassistant.style.display = "none";
        selectedAssistantRow = null;
      });
    }
  
    // Event assignation
    document.getElementById("removeAssistantBtn").addEventListener("click", () => {
      toggleCheckboxes();
    });
  
    confirmYesBtn.addEventListener("click", () => {
      deleteSelectedAssistant();
    });
  
    confirmNoBtn.addEventListener("click", () => {
      confirmModalassistant.style.display = "none";
      selectedAssistantRow.querySelector(".checkbox").checked = false;
      selectedAssistantRow = null;
    });

  });
  
  