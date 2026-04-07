// Fonctionnalité du panier (panier d'achat)

function addTopanier(livreId, titreLivre) {
  // Remarque: La vérification de l'authentification de l'utilisateur doit être effectuée côté serveur
  // Ceci est une fonction AJAX basique d'ajout au panier
  
  console.log('Ajout au panier du livre:', livreId);
  
  // Effectuer la requête AJAX
  fetch('/ajouter_panier_ajax', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ livre_id: livreId })
  })
  .then(response => {
    if (response.status === 401) {
      return response.json().then(data => {
        showPopup(data.message || 'Veuillez vous connecter', 'info');
        setTimeout(function() {
          window.location.href = '/connexion';
        }, 2000);
        throw new Error('Non authentifié');
      });
    }
    if (response.status === 403) {
      return response.json().then(data => {
        showPopup(data.message || 'Accès refusé', 'error');
        throw new Error('Accès refusé');
      });
    }
    return response.json();
  })
  .then(data => {
    if (data.success) {
      showPopup(data.message, 'success');
      
      // Mettre à jour l'affichage du stock s'il existe
      const stockElement = document.getElementById('stock-' + livreId);
      if (stockElement && data.new_stock !== undefined) {
        if (data.new_stock > 0) {
          stockElement.textContent = 'Stock: ' + data.new_stock;
          stockElement.style.color = 'yellowgreen';
        } else {
          stockElement.textContent = 'Rupture de stock';
          stockElement.style.color = '#ef4444';
        }
      }

      // Mettre à jour la disponibilité du bouton s'il existe
      const buyBtn = document.getElementById('buy-btn-' + livreId);
      if (buyBtn && data.new_stock <= 0) {
        buyBtn.disabled = true;
      }
    } else {
      showPopup(data.message || 'Erreur lors de l\'ajout au panier', 'error');
    }
  })
  .catch(error => {
    console.error('Erreur:', error);
    if (error.message !== 'Non authentifié' && error.message !== 'Accès refusé') {
      showPopup('Erreur lors de l\'ajout au panier', 'error');
    }
  });
}

// Fonction de suppression du panier
function removeFrompanier(livreId) {
  if (!confirm('Voulez-vous supprimer ce livre du panier?')) return;

  fetch('/supprimer_panier_ajax', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ livre_id: livreId })
  })
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      showPopup(data.message, 'success');
      setTimeout(function() {
        location.reload();
      }, 1000);
    } else {
      showPopup(data.message || 'Erreur lors de la suppression', 'error');
    }
  })
  .catch(error => {
    console.error('Erreur:', error);
    showPopup('Erreur lors de la suppression', 'error');
  });
}
