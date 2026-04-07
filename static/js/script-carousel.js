// Carrousel des avis clients

let currentAvisIndex = 0;
let avis_list = [];

function initCarousel(avisList) {
  avis_list = avisList;
  if (avis_list.length > 0) {
    updateAvis();
    // Rotation automatique toutes les 5 secondes
    setInterval(() => {
      if (avis_list.length > 0) {
        changeAvis(1);
      }
    }, 5000);
  }
}

function updateAvis() {
  if (avis_list.length === 0) return;
  
  const avis = avis_list[currentAvisIndex];
  const avisContent = document.getElementById('avisContent');
  
  // Générer les étoiles
  let stars = '';
  for (let i = 0; i < avis.note; i++) {
    stars += '⭐';
  }
  for (let i = avis.note; i < 5; i++) {
    stars += '☆';
  }
  
  avisContent.innerHTML = `
    <p style="font-size: 16px; color: #555; margin: 0 0 20px 0; line-height: 1.6; min-height: 80px;">
      « ${avis.commentaire || 'Excellent ouvrage!'} »
    </p>
    <div style="font-size: 24px; margin-bottom: 15px; letter-spacing: 2px;">
      ${stars}
    </div>
    <p style="font-size: 18px; font-weight: 600; color: #333; margin: 0;">${avis.nom_utilisateur}</p>
    <p style="font-size: 14px; color: #777; margin: 8px 0 0 0; font-style: italic;">À propos de: <strong>${avis.titre_livre}</strong></p>
  `;
  
  // Mettre à jour le compteur
  document.getElementById('avisCounter').textContent = currentAvisIndex + 1;
}

function changeAvis(direction) {
  if (avis_list.length === 0) return;
  currentAvisIndex += direction;
  
  if (currentAvisIndex < 0) {
    currentAvisIndex = avis_list.length - 1;
  } else if (currentAvisIndex >= avis_list.length) {
    currentAvisIndex = 0;
  }
  
  updateAvis();
}
