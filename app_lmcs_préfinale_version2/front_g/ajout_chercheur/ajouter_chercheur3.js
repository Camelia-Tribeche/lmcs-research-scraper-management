document.querySelector(".form").addEventListener("submit", async function (event) {
    event.preventDefault();
  
    const token = localStorage.getItem("accessToken");
  
    // Récupération des valeurs formulaire
    const nom = document.getElementById("nom").value.trim();
    const prenom = document.getElementById("prenom").value.trim();
    const emailPro = document.getElementById("email").value.trim();
    const numTel = document.querySelector("input[name='Numéro']").value.trim();
    const grade = document.getElementById("Grade").value.trim();
    const diplome = document.getElementById("diplome").value.trim();
    const etablissement = document.getElementById("etablissement").value.trim();
    const equipe = document.querySelector("input[name='Equipe']").value.trim();
  
    if (!nom || !prenom || !emailPro || !numTel || !grade || !diplome || !etablissement) {
      alert("⚠️ Veuillez remplir tous les champs obligatoires.");
      return;
    }
  
    try {
      // Récupération des chercheurs existants
      const checkResponse = await fetch(`http://127.0.0.1:8000/api/chercheurs/`, {
        method: "GET",
        headers: { "Authorization": "Bearer " + token }
      });
  
      const chercheurs = await checkResponse.json();
      console.log("chercheurs",chercheurs);
      // Fonction utilitaire pour normaliser une chaîne (supprimer les caractères spéciaux et mettre en minuscule)
      function normalize(str) {
        return str.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f\s\W_]+/g, "");
      }
  
      const nomPrenomConcat1 = normalize(prenom + nom);
      const nomPrenomConcat2 = normalize(nom + prenom);
  
      // Chercheur existant ?
      const chercheurExist = chercheurs.find(c => {
        const fullNameNormalized = normalize(c.nom_complet);
        return fullNameNormalized === nomPrenomConcat1 || fullNameNormalized === nomPrenomConcat2;
      });
  
      if (chercheurExist) {
        console.log("ℹ️ Chercheur déjà existant :", chercheurExist);
        alert("⚠️ Ce chercheur existe déjà.");
        return;
      }
      showModal("Veuillez patienter, scraping en cours...");

      // Ajout du nouveau chercheur
      const createResponse = await fetch("http://127.0.0.1:8000/api/chercheurs/create/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": "Bearer " + token
        },
        body: JSON.stringify({
          nom_complet: `${prenom} ${nom}`,
          mail: emailPro,
          tel: numTel,
          diplome: diplome,
          etablissement_origine: etablissement,
          grade_recherche: grade,
          equipe: equipe
        })
      });
  
      if (!createResponse.ok) {
        console.error("❌ Erreur API Chercheur :", createResponse.status, await createResponse.text());
        alert("❌ Erreur lors de l'ajout du chercheur !");
        return;
      }
  
      const newChercheur = await createResponse.json();
      showModal("✅ Chercheur créé avec succès !");
      setTimeout(hideModal, 2000); 
      console.log("✅ Chercheur ajouté :", newChercheur);
      alert("✅ Chercheur ajouté avec succès !");
  
    } catch (error) {
      console.error("❌ Erreur :", error);
      alert(error.message);
    }
    function showModal(message) {
        document.getElementById("modalMessage").textContent = message;
        document.getElementById("loadingModal").style.display = "block";
      }
      
      function hideModal() {
        document.getElementById("loadingModal").style.display = "none";
      }
      
  });
  