// Fonction de suppression du panier (panier d'achat) avec animations
// Décrémente la quantité par 1 au lieu de supprimer tout l'article

function removeFrompanier(livreId, titreLivre) {
  if (!confirm(`Voulez-vous vraiment retirer un exemplaire de "${titreLivre}" du panier ?`)) {
    return;
  }

  fetch('/retirer_panier_ajax', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ 
      livre_id: livreId,
      decrement: true
    })
  })
  .then(response => response.json())
  .then(data => {
    if (data.success) {
      showPopup(data.message, 'success');
      
      const panierItem = document.getElementById('panier-item-' + livreId);
      if (!panierItem) return;
      
      // Si la quantité est 0, supprimer l'article avec animation
      if (data.remaining_quantity === 0) {
        panierItem.style.transition = 'opacity 0.3s ease, transform 0.3s ease';
        panierItem.style.opacity = '0';
        panierItem.style.transform = 'translateX(-20px)';
        
        setTimeout(() => {
          panierItem.remove();
          
          // Mettre à jour le total général
          const totalElement = document.getElementById('panierTotal');
          if (totalElement) {
            totalElement.textContent = data.new_total.toFixed(2) + ' DH';
          }
          
          // Afficher le message du panier vide si nécessaire
          if (data.panier_count === 0) {
            const panierContainer = document.getElementById('panierContainer');
            if (panierContainer) {
              panierContainer.innerHTML = `
                <div style="text-align: center; padding: 80px 20px;">
                  <h2 style="color: #777; font-size: 28px; margin-bottom: 15px;">Votre panier est vide</h2>
                  <p style="color: #999; font-size: 16px; margin-bottom: 30px;">Commencez à ajouter des livres à votre panier !</p>
                  <button class="btn" onclick="window.location.href='/'" style="padding: 12px 30px; font-size: 16px;">
                    Continuer les achats
                  </button>
                </div>
              `;
            }
          }
        }, 300);
      } 
      // Sinon, mettre à jour la quantité et les prix sans supprimer
      else if (data.remaining_quantity > 0) {
        // Mettre à jour le texte de la quantité dans le paragraphe
        const quantityParagraph = panierItem.querySelector('p[style*="var(--primary)"]');
        if (quantityParagraph) {
          // Recréer le contenu HTML avec la nouvelle quantité
          let newHTML = quantityParagraph.innerHTML;
          // Remplacer le nombre après le "×"
          newHTML = newHTML.replace(/×\s*\d+/g, '× ' + data.remaining_quantity);
          quantityParagraph.innerHTML = newHTML;
        }
        
        // Mettre à jour le sous-total de l'article (le gros nombre à droite)
        const itemTotalElement = panierItem.querySelector('.item-total');
        if (itemTotalElement) {
          itemTotalElement.textContent = data.item_subtotal.toFixed(2) + ' DH';
        }
        
        // Mettre à jour le total général
        const totalElement = document.getElementById('panierTotal');
        if (totalElement) {
          totalElement.textContent = data.new_total.toFixed(2) + ' DH';
        }
      }
    } else {
      showPopup(data.message, 'error');
    }
  })
  .catch(error => {
    console.error('Erreur:', error);
    showPopup('Une erreur est survenue lors de la suppression', 'error');
  });
}
