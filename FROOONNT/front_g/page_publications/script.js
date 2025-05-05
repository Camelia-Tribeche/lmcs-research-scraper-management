const deleteModal = document.getElementById('deleteModal');
const detailsModal = document.getElementById('detailsModal');
const overlay = document.getElementById('overlay');

// Ouvrir une modale
function openModal(modal) {
  modal.classList.remove('hidden');
  overlay.classList.remove('hidden');
}

// Fermer toutes les modales
function closeModal() {
  deleteModal.classList.add('hidden');
  detailsModal.classList.add('hidden');
  overlay.classList.add('hidden');
}

// Boutons supprimer
document.querySelectorAll('.fa-xmark').forEach(btn => {
  btn.addEventListener('click', () => {
    openModal(deleteModal);
  });
});

// Boutons modifier
document.querySelectorAll('.fa-pen').forEach(btn => {
  btn.addEventListener('click', () => {
    openModal(detailsModal);
  });
});

// Fermer sur overlay
overlay.addEventListener('click', closeModal);

// Soumission du formulaire de modification
document.getElementById('detailsForm').addEventListener('submit', function (e) {
  e.preventDefault();
  const formData = new FormData(this);
  const data = Object.fromEntries(formData.entries());
  console.log("Données du formulaire :", data);
  // ici tu peux faire un fetch ou autre
  closeModal();
});
document.addEventListener("DOMContentLoaded", function() {
  const searchInput = document.getElementById("searchInput");
  const filters = document.querySelector(".filters"); // Utilise la classe .filters

  searchInput.addEventListener("focus", function() {
      filters.classList.add("active"); // Affiche les filtres
  });

  searchInput.addEventListener("input", function() {
      filters.classList.remove("active"); // Cache les filtres dès qu'on tape
  });

  document.addEventListener("click", function(event) {
      if (!searchInput.contains(event.target) && !filters.contains(event.target)) {
          filters.classList.remove("active"); // Cache si on clique ailleurs
      }
  });
});
