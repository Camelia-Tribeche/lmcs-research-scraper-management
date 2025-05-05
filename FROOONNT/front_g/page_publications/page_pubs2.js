document.addEventListener("DOMContentLoaded", () => {
    const publicationsGrid = document.querySelector(".publications-grid");
    let publications = []; // Stocke les publications globalement

    // --- Pop-up Elements ---
    const editPublicationPopup = document.getElementById("editPublicationPopup");
    const editPublicationForm = document.getElementById("editPublicationForm");

    // --- Pop-up Functions ---
    window.openEditPublicationPopup = async (publicationId) => {
        if (!editPublicationPopup || !editPublicationForm) return;

        try {
            // Fetch publication details to populate the form
            const response = await fetch(`http://127.0.0.1:8000/api/publications/${publicationId}/`);
            if (!response.ok) throw new Error("Impossible de charger les détails de la publication.");
            const pubData = await response.json();

            // Populate the form
            editPublicationForm.querySelector("#edit-publication-id").value = pubData.publication_id;
            editPublicationForm.querySelector("#edit-titre").value = pubData.titre_publication || "";
            editPublicationForm.querySelector("#edit-co-authors").value = pubData.co_auteurs || "";
            editPublicationForm.querySelector("#edit-type").value = pubData.type || "";
            editPublicationForm.querySelector("#edit-year").value = pubData.annee || "";
            editPublicationForm.querySelector("#edit-pages").value = pubData.nombre_pages || "";
            editPublicationForm.querySelector("#edit-volume").value = pubData.volume || "";
            editPublicationForm.querySelector("#edit-issue").value = pubData.numero_parution || "";
            editPublicationForm.querySelector("#edit-publisher").value = pubData.editeur || "";
            editPublicationForm.querySelector("#edit-source").value = pubData.source_link || "";
            editPublicationForm.querySelector("#edit-link").value = pubData.lien || "";
            editPublicationForm.querySelector("#edit-citations").value = pubData.nombre_citations || "";

            editPublicationPopup.classList.remove("hidden");
        } catch (error) {
            console.error("Erreur lors de l'ouverture du pop-up publication:", error);
            showToast("Erreur: Impossible de charger les données de la publication.", "error");
        }
    };

    window.closeEditPopup = (popupId) => {
        const popup = document.getElementById(popupId);
        if (popup) {
            popup.classList.add("hidden");
        }
    };

    // Handle Form Submission
    if (editPublicationForm) {
        editPublicationForm.addEventListener("submit", async (event) => {
            event.preventDefault();
            const formData = new FormData(editPublicationForm);
            const publicationId = formData.get("publication_id");
            const data = Object.fromEntries(formData.entries());

            // Convert numbers if necessary
            if (data.annee) data.annee = parseInt(data.annee, 10);
            if (data.nombre_citations) data.nombre_citations = parseInt(data.nombre_citations, 10);

            // Ensure keys match API expectations (adjust if needed)
            // Example: data.title = data.titre_publication; delete data.titre_publication;

            console.log("Submitting publication data:", data);

            try {
                const accessToken = localStorage.getItem("accessToken");
                if (!accessToken) {
                    showToast("Erreur: Vous devez être connecté pour modifier.", "error");
                    return;
                }

                const response = await fetch(`http://127.0.0.1:8000/api/publications/${publicationId}/`, {
                    method: "PUT", // Or PATCH
                    headers: {
                        "Content-Type": "application/json",
                        "Authorization": `Bearer ${accessToken}`
                    },
                    body: JSON.stringify(data)
                });

                if (!response.ok) {
                    const errorData = await response.json();
                    console.error("API Error:", errorData);
                    throw new Error(`Erreur API: ${response.statusText}`);
                }

                showToast("Publication mise à jour avec succès!", "success");
                closeEditPopup('editPublicationPopup');
                fetchPublications(); // Refresh the list
            } catch (error) {
                console.error("Erreur lors de la mise à jour de la publication:", error);
                showToast(`Erreur lors de la mise à jour: ${error.message}`, "error");
            }
        });
    }

    // --- Existing Functions ---

    async function fetchPublications() {
        try {
            const response = await fetch("http://127.0.0.1:8000/api/publications/", {
                method: "GET",
                headers: {
                    "Content-Type": "application/json"
                }
            });

            if (!response.ok) {
                throw new Error(`Erreur lors de la récupération des publications: ${response.statusText}`);
            }

            publications = await response.json();
            console.log("Données reçues :", publications);
            displayPublications(publications);
        } catch (error) {
            console.error("Erreur:", error);
            publicationsGrid.innerHTML = `<p class="error-message">Impossible de charger les publications. Veuillez réessayer plus tard.</p>`;
        }
    }

    function displayPublications(pubsToDisplay) {
        publicationsGrid.innerHTML = ""; // Clear grid

        if (!pubsToDisplay || pubsToDisplay.length === 0) {
            publicationsGrid.innerHTML = `<p class="no-results-message">Aucune publication trouvée.</p>`;
            return;
        }

        // Check user role for edit button display
        const userRole = localStorage.getItem("userRole"); // Assuming role is stored
        const userId = localStorage.getItem("userId"); // Assuming user ID is stored
        // Define roles allowed to edit ANY publication
        const canEditAny = userRole === 'assistant' || userRole === 'admin' || userRole === 'directeur';

        pubsToDisplay.forEach(pub => {
            const pubCard = document.createElement("article");
            pubCard.classList.add("publication-card-new");
            pubCard.dataset.id = pub.publication_id;

            // --- Data Formatting ---
            const authors = pub.co_auteurs || "Non renseigné";
            const year = pub.annee || "N/A";
            const pages = pub.nombre_pages ? pub.nombre_pages.replace(" | ", " / ") : "N/A";
            const title = pub.titre_publication || "Titre non disponible";
            const type = pub.type || "Type non spécifié";

            // Source Link
            let sourceElement = `<span class="info-unavailable">Source non disponible</span>`;
            if (pub.source_link && pub.source_link !== "non_disponible") {
                let sourceName = "Lien Source";
                try {
                    const url = new URL(pub.source_link);
                    sourceName = url.hostname;
                } catch (e) { /* Ignore invalid URLs */ }
                sourceElement = `<a href="${pub.source_link}" target="_blank" class="pub-link source-link" title="${pub.source_link}">
                                   <i data-lucide="book-open"></i> ${sourceName}
                               </a>`;
            }

            // Other Links
            let linksElement = `<span class="info-unavailable">Aucun lien supplémentaire</span>`;
            if (pub.lien && pub.lien !== "non_disponible") {
                const linksArray = pub.lien.split(" | ");
                linksElement = linksArray.map(link => {
                    let linkName = "Lien";
                    let icon = "link";
                    try {
                        const url = new URL(link);
                        linkName = url.hostname;
                        if (link.toLowerCase().endsWith(".pdf")) {
                            icon = "file-text";
                            linkName = "PDF";
                        }
                    } catch (e) { /* Ignore invalid URLs */ }
                    return `<a href="${link}" target="_blank" class="pub-link other-link" title="${link}">
                              <i data-lucide="${icon}"></i> ${linkName}
                            </a>`;
                }).join("");
            }

            // --- Edit Button Logic ---
            // Check if the current user is one of the authors (assuming pub.auteurs_ids is an array of IDs)
            const isAuthor = Array.isArray(pub.auteurs_ids) && pub.auteurs_ids.includes(parseInt(userId));
            const canEditThis = canEditAny || (userRole === 'chercheur' && isAuthor);

            const editButtonHtml = canEditThis ? `
                <button class="edit-pub-btn" onclick="openEditPublicationPopup(\'${pub.publication_id}\')">
                    <i data-lucide="edit"></i> Modifier
                </button>
            ` : '';

            // --- Card HTML Structure ---
            pubCard.innerHTML = `
                <div class="card-header-new">
                    <span class="pub-type">${type}</span>
                    <span class="pub-year"><i data-lucide="calendar"></i> ${year}</span>
                </div>
                <h3 class="card-title-new">${title}</h3>
                <div class="card-content-new">
                    <p class="authors"><i data-lucide="users"></i> ${authors}</p>
                    <div class="pub-meta">
                         <span class="pages"><i data-lucide="file-stack"></i> ${pages} pages</span>
                         ${sourceElement}
                    </div>
                    <div class="pub-links">
                        ${linksElement}
                    </div>
                </div>
                <div class="card-footer-new">
                    <button class="button-details" onclick="voirDetailsPublication(\'${pub.publication_id}\')">
                        Voir Détails <i data-lucide="arrow-right"></i>
                    </button>
                    ${editButtonHtml} 
                </div>
            `;

            publicationsGrid.appendChild(pubCard);
        });

        // Initialize Lucide icons
        lucide.createIcons();
    }

    // Initial fetch
    fetchPublications();

    // Expose functions globally if needed
    window.displayPublications = displayPublications;
    window.getAllPublications = () => publications;

});

// --- Global Helper Functions ---

function voirDetailsPublication(publicationId) {
    localStorage.setItem("selectedPublicationId", publicationId);
    window.location.href = `../click_pub/index.html?id=${publicationId}`;
}

function showToast(message, type = "info") {
    const container = document.getElementById("toastContainer");
    if (!container) {
        console.warn("Toast container not found!");
        return;
    }

    const toast = document.createElement("div");
    toast.classList.add("toast", `toast-${type}`);
    toast.textContent = message;

    const iconMap = { success: 'check-circle', error: 'x-circle', warning: 'alert-triangle', info: 'info' };
    if (iconMap[type]) {
        const icon = document.createElement('i');
        icon.setAttribute('data-lucide', iconMap[type]);
        toast.prepend(icon, ' ');
        if (typeof lucide !== 'undefined') {
             lucide.createIcons();
        } else {
            console.warn("Lucide library not loaded for toast icon.");
        }
    }

    container.appendChild(toast);

    setTimeout(() => {
        toast.style.opacity = '0';
        toast.addEventListener('transitionend', () => toast.remove());
    }, 3000);
}

// Add basic CSS for toast transitions and types (can be moved to CSS file)
// Ensure this doesn't conflict if already added by another script
if (!document.getElementById("toast-styles")) {
    const styleSheet = document.createElement("style");
    styleSheet.id = "toast-styles";
    styleSheet.textContent = `
        .toast-container {
            position: fixed;
            bottom: 20px;
            right: 20px;
            z-index: 1100;
            display: flex;
            flex-direction: column;
            gap: 10px;
        }
        .toast {
            padding: 12px 18px;
            border-radius: 6px;
            color: white;
            font-size: 0.9rem;
            box-shadow: 0 3px 10px rgba(0,0,0,0.15);
            opacity: 1;
            transition: opacity 0.3s ease;
            display: flex;
            align-items: center;
            gap: 8px;
        }
        .toast i {
            width: 18px;
            height: 18px;
        }
        .toast-success { background-color: #28a745; }
        .toast-error { background-color: #dc3545; }
        .toast-warning { background-color: #ffc107; color: #333; }
        .toast-info { background-color: #17a2b8; }

        /* Style for edit button */
        .edit-pub-btn {
            background: none;
            border: 1px solid var(--primary-blue);
            color: var(--primary-blue);
            padding: 4px 8px;
            border-radius: 4px;
            cursor: pointer;
            display: inline-flex;
            align-items: center;
            gap: 4px;
            font-size: 0.8rem;
            margin-left: auto; /* Push to the right */
            transition: background-color 0.2s ease, color 0.2s ease;
        }
        .edit-pub-btn:hover {
            background-color: var(--light-blue);
        }
        .edit-pub-btn i {
            width: 14px;
            height: 14px;
        }
        .card-footer-new {
            display: flex;
            justify-content: space-between; /* Align items */
            align-items: center;
            margin-top: 1rem;
            padding-top: 0.75rem;
            border-top: 1px solid var(--border-gray);
        }
    `;
    document.head.appendChild(styleSheet);
}

