document.querySelector(".form").addEventListener("submit", async function (event) {
    event.preventDefault();
  
    const token = localStorage.getItem("accessToken");
  
    // Récupération des valeurs formulaire
    const nom = document.getElementById("nom").value.trim();
    const prenom = document.getElementById("prenom").value.trim();
    const emailPro = document.getElementById("email").value.trim();
    const numTel = document.querySelector("input[name='Numéro']").value.trim();
    const grade = document.getElementById("Grade").value.trim();
    const diplome = document.getElementById("Diplome").value.trim();
    const etablissement = document.querySelector("input[name='Etablissement d\\'Origine']").value.trim();
    const equipe = document.querySelector("input[name='Equipe']").value.trim();
  
    if (!nom || !prenom || !emailPro || !numTel || !grade || !diplome || !etablissement) {
      alert("⚠️ Veuillez remplir tous les champs obligatoires.");
      return;
    }
  
    try {
      // Vérifie si le chercheur existe déjà (par mail professionnel)
      const checkResponse = await fetch(`http://127.0.0.1:8000/api/chercheurs/`, {
        method: "GET",
        headers: { "Authorization": "Bearer " + token }
      });
  
      const chercheurs = await checkResponse.json();
      const chercheurExist = chercheurs.find(c => c.mail === emailPro);
  
      let chercheurId = null;
  
      if (chercheurExist) {
        chercheurId = chercheurExist.chercheur_id;
        console.log("ℹ️ Chercheur déjà existant :", chercheurExist);
      } else {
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
        chercheurId = newChercheur.chercheur_id;
        console.log("✅ Chercheur ajouté :", newChercheur);
      }
  
      // Vérifie si l'utilisateur existe déjà (par email de connexion)
      const loginEmail = `${nom}${prenom}@lmcs.dz`.toLowerCase();
  
      const userResponse = await fetch(`http://127.0.0.1:8000/api/users/`, {
        method: "GET",
        headers: { "Authorization": "Bearer " + token }
      });
  
      const users = await userResponse.json();
      const userExist = users.find(u => u.email === loginEmail);
  
      if (!userExist) {
        // Générer un mot de passe basé sur nom et prénom
        const password = `${nom}${prenom}_password`;
  
        // Ajouter un nouvel utilisateur
        const createUserResponse = await fetch("http://127.0.0.1:8000/api/users/create/", {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "Authorization": "Bearer " + token
          },
          body: JSON.stringify({
            first_name: prenom,
            last_name: nom,
            email: loginEmail,
            num_tel: numTel,
            role: "chercheur",
            chercheur_id: chercheurId,
            password: password
          })
        });
  
        if (!createUserResponse.ok) {
          console.error("❌ Erreur API Utilisateur :", createUserResponse.status, await createUserResponse.text());
          alert("❌ Erreur lors de l'ajout de l'utilisateur !");
          return;
        }
  
        const newUser = await createUserResponse.json();
        console.log("✅ Utilisateur ajouté :", newUser);
      } else {
        console.log("ℹ️ Utilisateur déjà existant :", userExist);
      }
  
      alert("✅ Chercheur et utilisateur traités avec succès !");
      // window.location.href = "dashboard.html";
  
    } catch (error) {
      console.error("❌ Erreur :", error);
      alert(error.message);
    }
  });
  