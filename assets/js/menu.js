(() => {
  const menu = document.querySelector('details.mobile-menu');
  if (!menu) return;

  const summary = menu.querySelector('summary');
  // Keep this in step with the desktop navigation breakpoint in site.css.
  const desktop = window.matchMedia('(min-width: 1100px)');
  const close = () => { menu.open = false; };
  const outside = (event) => !event.composedPath().includes(menu);

  document.addEventListener('click', (event) => {
    if (menu.open && (outside(event) || event.target.closest?.('nav a[href]'))) close();
  }, { capture: true });

  document.addEventListener('pointerdown', (event) => {
    if (menu.open && event.pointerType === 'touch' && outside(event)) close();
  }, { capture: true, passive: true });

  document.addEventListener('keydown', (event) => {
    if (!menu.open || event.key !== 'Escape' || event.defaultPrevented) return;
    close();
    summary.focus({ preventScroll: true });
  });

  desktop.addEventListener('change', (event) => {
    if (event.matches) close();
  });
  if (desktop.matches) close();
})();
