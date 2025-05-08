/* Intégration */
document.addEventListener("DOMContentLoaded", function () {
    const chercheursContainer = document.getElementById("chercheurList");
    const pageInfo = document.getElementById("pageInfo");
    const chercheursParPage = 6;
    let currentPage = 1;
    let chercheurs = [];
    let rechercheActive = false;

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
        if (page > totalPages) page = totalPages;
    
        chercheursContainer.classList.add("fade-out");
    
        setTimeout(async () => { 
            chercheursContainer.innerHTML = "";
    
            const startIndex = (page - 1) * chercheursParPage;
            const endIndex = startIndex + chercheursParPage;
            const chercheursAffiches = chercheurs.slice(startIndex, endIndex);
    
            for (const chercheur of chercheursAffiches) { 
                try {
                    const resphoto = await fetch(`http://127.0.0.1:8000/api/users/?chercheur_id=${chercheur.chercheur_id}`);
                    if (!resphoto.ok) {
                        throw new Error(`Erreur fetch user chercheur_id=${chercheur.chercheur_id}`);
                    }
    
                    const userchercheur = await resphoto.json();
                    const userch = userchercheur[0];
                    const photo = userch?.photo || "../../image/profile_default.png";
    
                    const chercheurItem = document.createElement("div");
                    chercheurItem.classList.add("chercheur-item");
                    chercheurItem.innerHTML = `
                        <img src="${photo}" alt="Photo de profil" class="chercheur-picture">
                        <p class="chercheur-name">${chercheur.nom_complet}</p> 
                        <p class="chercheur-email">${chercheur.mail !== "non disponible" ? chercheur.mail : "Email non disponible"}</p> 
                        <a href="#" class="chercheur-more" onclick="voirDetailsChercheur('${chercheur.chercheur_id}')" target="_blank">
                            Voir plus
                            <img src="../../image/voirpluspub.svg" alt="Voir plus" class="icon">
                        </a> 
                    `;
                    chercheursContainer.appendChild(chercheurItem);
                } catch (error) {
                    console.error("Erreur lors du chargement du chercheur :", error);
                }
            }
    
            chercheursContainer.classList.remove("fade-out");
            chercheursContainer.classList.add("fade-in");
    
            setTimeout(() => {
                chercheursContainer.classList.remove("fade-in");
            }, 300);
    
            pageInfo.innerText = `${page} de ${totalPages}`;
            currentPage = page;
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
    document.querySelector(".pagination .page-button:first-of-type").addEventListener("click", prevPage);
    document.querySelector(".pagination .page-button:last-of-type").addEventListener("click", nextPage);

    // Fonction de recherche (ajouter la logique si nécessaire)
    document.getElementById("searchIcon").addEventListener("click", function () {
        rechercheActive = true;
        const input = document.getElementById("searchInput").value.trim();
        const searchFilters = {};
        const globalKeywords = [];
    
        // Découper l'input en mots
        input.split(/\s+/).forEach(part => {
            if (part.includes(":")) {
                const [key, ...rest] = part.split(":");
                const value = rest.join(":"); // au cas où il y a un ":" dans la valeur
                searchFilters[key.toLowerCase()] = value;
            } else {
                globalKeywords.push(part);
            }
        });
    
        console.log("Filtres spécifiques :", searchFilters);
        console.log("Mots-clés globaux :", globalKeywords);
    
        // Appliquer la recherche
        fetchChercheurs(searchFilters, globalKeywords);
    });

    document.getElementById("applyFiltersButton").addEventListener("click", function () {
        rechercheActive = true;
        fetchChercheurs();
    });

    // Afficher / cacher les filtres 
    document.getElementById("toggleFiltersBtn").addEventListener("click", function () {
        const filterContainer = document.getElementById("filterContainer");
        filterContainer.classList.toggle("active"); // Ajoute ou enlève la classe 'active'
    });

    // Charger les chercheurs au démarrage
    fetchChercheurs();
});
///////////////////////////////////////////////////////////////////////////////////////////////////////////////////
function voirDetailsChercheur(chercheurId) {
    // Stocker l'ID de la publication dans le localStorage
    localStorage.setItem("chercheurId", chercheurId);
    
    // Rediriger vers la page "click_pub"
    window.location.href = `../info_chercheur/index.html?id=${chercheurId}`;
}

////////////////////////////////////////////////////////////////////////////////////////////////////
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


