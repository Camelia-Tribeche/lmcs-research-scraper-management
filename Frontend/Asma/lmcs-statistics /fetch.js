const apiUrl = 'http://127.0.0.1:8000/statistiques/'; // Assurez-vous que le port est correct
const authToken = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzQzMjY0NjIxLCJpYXQiOjE3NDMyNjEwMjEsImp0aSI6IjA4ZjE5NWFmOTQ3ZDQwODI5NDA5NTEwOTVjZWRlZjE0IiwidXNlcl9pZCI6IiJ9.7mqwhuaSh2pRv0aAjQy5WJX2_Kw9X7fgWbVc2SqMmkckpXVCJ9.eyJ0b2tlbl90eXBlIjoiYWNjZXNzIiwiZXhwIjoxNzQzMjY0MjMzLCJpYXQiOjE3NDMyNjA2MzMsImp0aSI6IjFjOWM2YjlmOTFlOTQ4MGU5NDk1ZTY2OTJkNDEyM2E3IiwidXNlcl9pZCI6IiJ9.itbLodEwn_0lYnkNbn1GQrTCAn5IUZOfya0kB1vxRTg";
async function fetchLaboStatistics(critere, dateDebut, dateFin) {
    const data = {
        critere: critere,
        date_debut: dateDebut,
        date_fin: dateFin,
    };

    return fetch(apiUrl, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${authToken}`, // Inclure le token dans l'en-tête
        },
        body: JSON.stringify(data),
    })
    .then(response => {
        if (response.status === 401) {
            console.error('Authentification échouée : token invalide ou expiré.');
            throw new Error('Authentification requise.');
        }
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return response.json();
    });
}

async function fetchChercheurStats() {
    try {
        const stats = await fetchLaboStatistics('chercheur', null, null);
        document.getElementById('total-chercheurs').textContent = `Total: ${stats.total_chercheurs || 0}`;
        document.getElementById('chercheurs-actifs').textContent = `Actifs: ${stats.actifs || 0}`;
        document.getElementById('chercheurs-inactifs').textContent = `Inactifs: ${stats.inactifs || 0}`;

        const parQualiteList = document.getElementById('chercheurs-par-qualite');
        parQualiteList.innerHTML = '';
        (stats.par_qualite || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = `${item.qualite}: ${item.total}`;
            parQualiteList.appendChild(li);
        });

        const parGradeList = document.getElementById('chercheurs-par-grade');
        parGradeList.innerHTML = '';
        (stats.par_grade || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = `${item.grade_recherche}: ${item.total}`;
            parGradeList.appendChild(li);
        });

        const topHIndexList = document.getElementById('top-hindex');
        topHIndexList.innerHTML = '';
        (stats.top_hindex || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = `${item.nom_complet}: ${item.hindex}`;
            topHIndexList.appendChild(li);
        });

        const topPublicationsList = document.getElementById('top-publications');
        topPublicationsList.innerHTML = '';
        (stats.top_publications || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = `${item.nom_complet}: ${item.nb_pub}`;
            topPublicationsList.appendChild(li);
        });
    } catch (error) {
        console.error('Erreur lors de la récupération des statistiques des chercheurs:', error);
        // Gérez l'erreur (par exemple, afficher un message à l'utilisateur)
    }
}

async function fetchPublicationStats() {
    try {
        const debut = document.getElementById('publication-debut').value;
        const fin = document.getElementById('publication-fin').value;
        const stats = await fetchLaboStatistics('publication', debut, fin);
        document.getElementById('total-publications').textContent = `Total: ${stats.total_publications || 0}`;

        const parAnneeList = document.getElementById('publications-par-annee');
        parAnneeList.innerHTML = '';
        (stats.par_annee || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = `${item.annee}: ${item.total}`;
            parAnneeList.appendChild(li);
        });

        const parEditeurList = document.getElementById('publications-par-editeur');
        parEditeurList.innerHTML = '';
        (stats.par_editeur || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = `${item.editeur}: ${item.total}`;
            parEditeurList.appendChild(li);
        });

        const classementList = document.getElementById('publications-par-classement');
        classementList.innerHTML = '';
        (stats.classement || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = `${item.classement}: ${item.total}`;
            classementList.appendChild(li);
        });

        const parTypeList = document.getElementById('publications-par-type');
        parTypeList.innerHTML = '';
        (stats.par_type || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = `${item.type}: ${item.total}`;
            parTypeList.appendChild(li);
        });
    } catch (error) {
        console.error('Erreur statistiques publications:', error);
    }
}

async function fetchJournalConfStats() {
    try {
        const stats = await fetchLaboStatistics('journal/conf', null, null);
        const topConfJournauxList = document.getElementById('top-conf-journaux');
        topConfJournauxList.innerHTML = '';
        (stats.top_conf_journaux || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = `${item.nom}: ${item.total}`;
            topConfJournauxList.appendChild(li);
        });

        const parPeriodiciteList = document.getElementById('par-periodicite');
        parPeriodiciteList.innerHTML = '';
        (stats.par_periodicite || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = `${item.periodicite}: ${item.total}`;
            parPeriodiciteList.appendChild(li);
        });

        document.getElementById('internes').textContent = `Internes: ${stats.internes || 0}`;
        document.getElementById('externes').textContent = `Externes: ${stats.externes || 0}`;
    } catch (error) {
        console.error('Erreur statistiques journaux/conférences:', error);
    }
}

async function fetchUtilisateurStats() {
    try {
        const debut = document.getElementById('utilisateur-debut').value;
        const fin = document.getElementById('utilisateur-fin').value;
        const stats = await fetchLaboStatistics('utilisateur', debut, fin);
        document.getElementById('total-utilisateurs').textContent = `Total: ${stats.total_utilisateurs || 0}`;

        const parRoleList = document.getElementById('utilisateurs-par-role');
        parRoleList.innerHTML = '';
        (stats.par_role || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = `${item.role}: ${item.total}`;
            parRoleList.appendChild(li);
        });

        document.getElementById('utilisateurs-actifs').textContent = `Actifs: ${stats.actifs || 0}`;
        document.getElementById('utilisateurs-inactifs').textContent = `Inactifs: ${stats.inactifs || 0}`;

        const topConnexionsList = document.getElementById('top-connexions');
        topConnexionsList.innerHTML = '';
        (stats.top_connexions || []).forEach(item => {
            const li = document.createElement('li');
            li.textContent = `${item.first_name} ${item.last_name}: ${item.last_login}`;
            topConnexionsList.appendChild(li);
        });

        document.getElementById('utilisateurs-ajoutés').textContent = `Ajoutés entre ${debut} et ${fin}: ${stats.ajoutés_entre_les_dates || 0}`;
    } catch (error) {
        console.error('Erreur statistiques utilisateurs:', error);
    }
}

// Vous pouvez appeler ces fonctions au chargement de la page si vous le souhaitez
// document.addEventListener('DOMContentLoaded', fetchChercheurStats);