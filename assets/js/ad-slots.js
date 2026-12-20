(() => {
  // A copied production build must not mount slots or initialize ads on a mirror.
  if (window.location.origin !== 'https://perkgo.github.io') return;

  for (const slot of document.querySelectorAll('template[data-perkgo-ad-slot]')) {
    slot.replaceWith(slot.content.cloneNode(true));
  }
  // Any future ad-network initialization must stay behind the same origin check.
})();
