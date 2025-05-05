/* Intégration */
document.addEventListener("DOMContentLoaded", function () {
    const chercheursContainer = document.getElementById("chercheurList");
    const pageInfo = document.getElementById("pageInfo");
    const chercheursParPage = 6;
    let currentPage = 1;
    let chercheurs = [];
    let rechercheActive = false;

    // --- Pop-up Elements ---
    const editResearcherPopup = document.getElementById("editResearcherPopup");
    const editResearcherForm = document.getElementById("editResearcherForm");

    // --- Pop-up Functions ---
    window.openEditResearcherPopup = async (chercheurId) => {
        if (!editResearcherPopup || !editResearcherForm) return;

        try {
            // Fetch researcher details to populate the form
            const response = await fetch(`http://127.0.0.1:8000/api/chercheurs/${chercheurId}/`);
            if (!response.ok) throw new Error("Impossible de charger les détails du chercheur.");
            const chercheurData = await response.json();

            // Populate the form
            editResearcherForm.querySelector("#edit-chercheur-id").value = chercheurData.chercheur_id;
            editResearcherForm.querySelector("#edit-name").value = chercheurData.nom_complet || "";
            editResearcherForm.querySelector("#edit-email").value = chercheurData.mail || "";
            editResearcherForm.querySelector("#edit-phone").value = chercheurData.telephone || "";
            editResearcherForm.querySelector("#edit-diploma").value = chercheurData.diplome || "";
            editResearcherForm.querySelector("#edit-institution").value = chercheurData.etablissement_origine || "";
            editResearcherForm.querySelector("#edit-qualite").value = chercheurData.qualite || "";
            editResearcherForm.querySelector("#edit-grade").value = chercheurData.grade_recherche || "";
            editResearcherForm.querySelector("#edit-statut").value = chercheurData.statut || "";
            editResearcherForm.querySelector("#edit-hindex").value = chercheurData.hindex || "";
            editResearcherForm.querySelector("#edit-equipe").value = chercheurData.equipe || "";
            editResearcherForm.querySelector("#edit-dblp").value = chercheurData.url_dblp || "";
            editResearcherForm.querySelector("#edit-scholar").value = chercheurData.url_scholar || "";
            editResearcherForm.querySelector("#edit-researchgate").value = chercheurData.url_researchgate || "";
            editResearcherForm.querySelector("#edit-website").value = chercheurData.url_personnel || "";

            editResearcherPopup.classList.remove("hidden");
        } catch (error) {
            console.error("Erreur lors de l'ouverture du pop-up chercheur:", error);
            showToast("Erreur: Impossible de charger les données du chercheur.", "error");
        }
    };

    window.closeEditPopup = (popupId) => {
        const popup = document.getElementById(popupId);
        if (popup) {
            popup.classList.add("hidden");
        }
    };

    // Handle Form Submission
    if (editResearcherForm) {
        editResearcherForm.addEventListener("submit", async (event) => {
            event.preventDefault();
            const formData = new FormData(editResearcherForm);
            const chercheurId = formData.get("chercheur_id");
            const data = Object.fromEntries(formData.entries());

            // Convert hindex to number if present
            if (data.h_index) {
                data.h_index = parseInt(data.h_index, 10);
            }

            // Rename keys to match API expectations (adjust if needed based on your API)
            data.nom_complet = data.name;
            data.mail = data.email;
            data.telephone = data.phone;
            data.grade_recherche = data.grade;
            data.hindex = data.h_index; // Ensure correct key for API
            // Remove temporary keys
            delete data.name;
            delete data.email;
            delete data.phone;
            delete data.grade;
            delete data.h_index;

            console.log("Submitting data:", data);

            try {
                const accessToken = localStorage.getItem("accessToken"); // Needed for authenticated requests
                if (!accessToken) {
                    showToast("Erreur: Vous devez être connecté pour modifier.", "error");
                    return;
                }

                const response = await fetch(`http://127.0.0.1:8000/api/chercheurs/${chercheurId}/`, {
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

                showToast("Chercheur mis à jour avec succès!", "success");
                closeEditPopup('editResearcherPopup');
                fetchChercheurs(); // Refresh the list
            } catch (error) {
                console.error("Erreur lors de la mise à jour du chercheur:", error);
                showToast(`Erreur lors de la mise à jour: ${error.message}`, "error");
            }
        });
    }

    // --- Existing Functions ---

    // Fonction pour récupérer les chercheurs depuis l'API Django
    async function fetchChercheurs(searchFilters = {}, globalKeywords = []) {
        try {
            let url = "http://127.0.0.1:8000/api/chercheurs/?";

            // Utilise d'abord les valeurs passées depuis la barre (searchFilters), sinon les inputs
            const getValue = (id, fallbackKey) => {
                const fallback = searchFilters[fallbackKey] || "";
                return document.getElementById(id)?.value.trim() || fallback;
            };

            // Préparer les filtres
            const etablissement = getValue("filterEtablissement", "etablissement");
            const qualite = getValue("filterQualite", "qualite");
            const grade = getValue("filterGrade", "grade");
            const hindex = getValue("filterHindex", "hindex");
            const equipe = getValue("filterEquipe", "equipe");

            if (etablissement) url += `etablissement_origine=${encodeURIComponent(etablissement)}&`;
            if (qualite) url += `qualite=${encodeURIComponent(qualite)}&`;
            if (grade) url += `grade_recherche=${encodeURIComponent(grade)}&`;
            if (hindex) url += `hindex=${encodeURIComponent(hindex)}&`;
            if (equipe) url += `equipe=${encodeURIComponent(equipe)}&`;

            // Ajouter les mots-clés libres (recherche globale)
            if (globalKeywords.length > 0) {
                const q = globalKeywords.join(" ");
                url += `search=${encodeURIComponent(q)}&`;
            }

            console.log("URL de requête API :", url); // Debug

            // Requête API
            const response = await fetch(url);
            if (!response.ok) throw new Error(`Erreur HTTP : ${response.status}`);

            chercheurs = await response.json();
            if (chercheurs.length === 0) {
                if (rechercheActive) showToast("Aucun chercheur trouvé 😕", "warning");
            } else {
                if (rechercheActive) showToast("Recherche terminée ✅", "success");
            }
            afficherPage(1);
            rechercheActive = false; // initialiser

        } catch (error) {
            console.error("Erreur lors du chargement des chercheurs :", error);
            showToast("Erreur lors du chargement ❌", "error");
        }
    }

    async function afficherPage(page) {
        const totalPages = Math.ceil(chercheurs.length / chercheursParPage);
        if (page < 1) page = 1;
        if (page > totalPages && totalPages > 0) page = totalPages;
        if (totalPages === 0) page = 1; // Handle case with no results

        chercheursContainer.classList.add("fade-out");

        setTimeout(async () => {
            chercheursContainer.innerHTML = "";

            const startIndex = (page - 1) * chercheursParPage;
            const endIndex = startIndex + chercheursParPage;
            const chercheursAffiches = chercheurs.slice(startIndex, endIndex);

            // Check user role for edit button display
            const userRole = localStorage.getItem("userRole"); // Assuming role is stored
            const canEdit = userRole === 'assistant' || userRole === 'admin' || userRole === 'directeur'; // Adjust roles as needed

            for (const chercheur of chercheursAffiches) {
                try {
                    const resphoto = await fetch(`http://127.0.0.1:8000/api/users/?chercheur_id=${chercheur.chercheur_id}`);
                    if (!resphoto.ok) {
                        console.warn(`Erreur fetch user chercheur_id=${chercheur.chercheur_id}`);
                        // Continue with default photo if user fetch fails
                    }
                    const userchercheur = resphoto.ok ? await resphoto.json() : [];
                    const userch = userchercheur[0];
                    const photo = userch?.photo || "../../image/profile_default.png";

                    const chercheurItem = document.createElement("div");
                    chercheurItem.classList.add("chercheur-item"); // Use existing class or create new one

                    // Add edit button conditionally
                    const editButtonHtml = canEdit ? `
                        <button class="edit-chercheur-btn" onclick="openEditResearcherPopup('${chercheur.chercheur_id}')">
                            <i data-lucide="edit"></i> Modifier
                        </button>
                    ` : '';

                    chercheurItem.innerHTML = `
                        <img src="${photo}" alt="Photo de profil" class="chercheur-picture">
                        <p class="chercheur-name">${chercheur.nom_complet}</p>
                        <p class="chercheur-email">${chercheur.mail !== "non disponible" ? chercheur.mail : "Email non disponible"}</p>
                        <div class="chercheur-actions">
                            <a href="#" class="chercheur-more" onclick="voirDetailsChercheur(\'${chercheur.chercheur_id}\')">
                                Voir plus
                                <img src="../../image/voirpluspub.svg" alt="Voir plus" class="icon">
                            </a>
                            ${editButtonHtml}
                        </div>
                    `;
                    chercheursContainer.appendChild(chercheurItem);
                } catch (error) {
                    console.error("Erreur lors du chargement du chercheur :", error);
                    // Optionally display placeholder or error message for this specific item
                }
            }

            // Initialize Lucide icons if edit buttons were added
            if (canEdit) {
                lucide.createIcons();
            }

            chercheursContainer.classList.remove("fade-out");
            chercheursContainer.classList.add("fade-in");

            setTimeout(() => {
                chercheursContainer.classList.remove("fade-in");
            }, 300);

            pageInfo.innerText = totalPages > 0 ? `${page} de ${totalPages}` : '0 de 0';
            currentPage = page;

            // Disable/Enable pagination buttons
            document.getElementById("prevBtn").disabled = (page <= 1);
            document.getElementById("nextBtn").disabled = (page >= totalPages);

        }, 150);
    }

    function prevPage() {
        if (currentPage > 1) {
            afficherPage(currentPage - 1);
        }
    }

    function nextPage() {
        const totalPages = Math.ceil(chercheurs.length / chercheursParPage);
        if (currentPage < totalPages) {
            afficherPage(currentPage + 1);
        }
    }

    // Écouteurs d'événements pour la pagination
    document.getElementById("prevBtn").addEventListener("click", prevPage);
    document.getElementById("nextBtn").addEventListener("click", nextPage);

    // Fonction de recherche
    document.getElementById("searchIcon").addEventListener("click", function () {
        rechercheActive = true;
        const input = document.getElementById("searchInput").value.trim();
        const searchFilters = {};
        const globalKeywords = [];

        input.split(/\s+/).forEach(part => {
            if (part.includes(":")) {
                const [key, ...rest] = part.split(":");
                const value = rest.join(":");
                searchFilters[key.toLowerCase()] = value;
            } else {
                globalKeywords.push(part);
            }
        });

        console.log("Filtres spécifiques :", searchFilters);
        console.log("Mots-clés globaux :", globalKeywords);

        fetchChercheurs(searchFilters, globalKeywords);
    });

    // Allow search on Enter key press in search input
    document.getElementById("searchInput").addEventListener("keypress", function(event) {
        if (event.key === "Enter") {
            document.getElementById("searchIcon").click();
        }
    });

    // Apply filters button
    document.getElementById("applyFiltersButton").addEventListener("click", function () {
        rechercheActive = true;
        fetchChercheurs();
    });

    // Toggle filters button
    document.getElementById("toggleFiltersBtn").addEventListener("click", function () {
        const filterContainer = document.getElementById("filterContainer");
        filterContainer.classList.toggle("active");
    });

    // Charger les chercheurs au démarrage
    fetchChercheurs();
});

// --- Global Helper Functions ---

function voirDetailsChercheur(chercheurId) {
    localStorage.setItem("selectedChercheurId", chercheurId); // Use specific key
    window.location.href = `../info_chercheur/index.html?id=${chercheurId}`;
}

function showToast(message, type = "info") {
    const container = document.getElementById("toastContainer");
    if (!container) return; // Exit if container not found

    const toast = document.createElement("div");
    toast.classList.add("toast", `toast-${type}`); // Add type class for styling
    toast.textContent = message;

    // Optional: Add icon based on type
    const iconMap = { success: 'check-circle', error: 'x-circle', warning: 'alert-triangle', info: 'info' };
    if (iconMap[type]) {
        const icon = document.createElement('i');
        icon.setAttribute('data-lucide', iconMap[type]);
        toast.prepend(icon, ' '); // Add icon before text
        lucide.createIcons(); // Render the icon
    }

    container.appendChild(toast);

    // Auto remove after animation
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.addEventListener('transitionend', () => toast.remove());
    }, 3000);
}

// Add basic CSS for toast transitions and types (can be moved to CSS file)
const styleSheet = document.createElement("style");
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
    .edit-chercheur-btn {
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
    .edit-chercheur-btn:hover {
        background-color: var(--light-blue);
    }
    .edit-chercheur-btn i {
        width: 14px;
        height: 14px;
    }
    .chercheur-actions {
        display: flex;
        align-items: center;
        gap: 10px; /* Space between 'Voir plus' and 'Modifier' */
        margin-top: 10px;
    }
    .chercheur-more {
        /* Adjust if needed */
    }

    /* Filter container active state */
    #filterContainer {
        display: none; /* Hidden by default */
        /* Add other filter styles */
    }
    #filterContainer.active {
        display: block; /* Show when active */
    }
`;
document.head.appendChild(styleSheet);

