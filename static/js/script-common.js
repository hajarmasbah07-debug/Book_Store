// Common utility functions

// Navigation helper
function navigateTo(url) {
  window.location.href = url;
}

// Close popup notification
function closePopup() {
  const popup = document.getElementById('popupNotification');
  const overlay = document.getElementById('popupOverlay');
  if (popup) popup.remove();
  if (overlay) overlay.remove();
}

// Show popup notification (dynamic)
function showPopup(message, type = 'info') {
    // Supprimer les pop-ups existantes le cas échéant
  const existingPopup = document.getElementById('popupNotification');
  const existingOverlay = document.getElementById('popupOverlay');
  if (existingPopup) existingPopup.remove();
  if (existingOverlay) existingOverlay.remove();

  // Create overlay
  const overlay = document.createElement('div');
  overlay.className = 'popup-overlay';
  overlay.id = 'popupOverlay';
  document.body.appendChild(overlay);

  // Create popup
  const popup = document.createElement('div');
  popup.className = `popup-notification ${type}`;
  popup.id = 'popupNotification';
  popup.innerHTML = `
    <button class="close-btn" onclick="closePopup()">&times;</button>
    <p>${message}</p>
  `;
  document.body.appendChild(popup);

  // Auto-close after 3 seconds
  setTimeout(closePopup, 3000);

  // Close on overlay click
  overlay.addEventListener('click', closePopup);
}

// Prevent scroll to top when popup appears
if (window.location.hash === '') {
  history.scrollRestoration = 'manual';
}

// Auto-close popup on page load (for server-side flash messages)
document.addEventListener('DOMContentLoaded', function() {
  const popup = document.getElementById('popupNotification');
  if (popup) {
    setTimeout(closePopup, 1000);
  }

  // Close popup when clicking overlay
  const overlay = document.getElementById('popupOverlay');
  if (overlay) {
    overlay.addEventListener('click', closePopup);
  }
});
