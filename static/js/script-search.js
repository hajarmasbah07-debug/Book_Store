// Fonctionnalité de recherche

function rechercher() {
  const searchInput = document.getElementById('searchInput');
  if (!searchInput) return;
  
  const terme = searchInput.value;
  if (terme.trim()) {
    window.location.href = '/recherche?q=' + encodeURIComponent(terme);
  }
}

// Initialiser la recherche quand le DOM est prêt
document.addEventListener('DOMContentLoaded', function() {
  const searchInput = document.getElementById('searchInput');
  if (searchInput) {
    // Rechercher en appuyant sur Entrée
    searchInput.addEventListener('keypress', function(e) {
      if (e.key === 'Enter') {
        rechercher();
      }
    });

    // Ajouter un écouteur d'événement de bouton de recherche s'il existe
    const searchBtn = document.querySelector('.searchBtn');
    if (searchBtn) {
      searchBtn.addEventListener('click', rechercher);
    }
  }
});
