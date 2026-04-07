// Interactions des cartes - pour les cartes de livres et les cartes de catégories

// Effets de survol des cartes de livres et navigation
function initBookCards() {
  document.querySelectorAll('.book-card').forEach(card => {
    card.addEventListener('click', function() {
      const url = this.getAttribute('data-url');
      if (url) navigateTo(url);
    });
    card.addEventListener('mouseenter', function() {
      this.style.transform = 'translateY(-8px)';
      this.style.boxShadow = '0 8px 25px rgba(0,0,0,0.15)';
    });
    card.addEventListener('mouseleave', function() {
      this.style.transform = 'translateY(0)';
      this.style.boxShadow = '0 4px 15px rgba(0,0,0,0.1)';
    });
  });
}

// Effets de survol des cartes de catégories
function initCategoryCards() {
  document.querySelectorAll('.categoryCard').forEach(card => {
    if (card.onclick) {
      card.addEventListener('mouseenter', function() {
        this.style.transform = 'translateY(-8px)';
        this.style.boxShadow = '0 8px 25px rgba(0,0,0,0.15)';
      });
      card.addEventListener('mouseleave', function() {
        this.style.transform = 'translateY(0)';
        this.style.boxShadow = 'none';
      });
    }
  });
}

// Initialiser au chargement du DOM
document.addEventListener('DOMContentLoaded', function() {
  initBookCards();
  initCategoryCards();
});
