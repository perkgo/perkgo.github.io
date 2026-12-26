(() => {
  'use strict';
  const toc = document.querySelector('.article-toc');
  if (!toc) return;
  const links = new Map();
  const sections = [];
  toc.querySelectorAll('a[href^="#"]').forEach(link => {
    const target = document.getElementById(decodeURIComponent(link.hash.slice(1)));
    if (!target) return;
    if (!links.has(target)) {
      links.set(target, []);
      sections.push(target);
    }
    links.get(target).push(link);
  });
  if (!sections.length) return;
  let active;
  let pending = false;

  function update() {
    pending = false;
    let next = sections[0];
    for (const section of sections) {
      if (section.getBoundingClientRect().top > 96) break;
      next = section;
    }
    if (window.scrollY + window.innerHeight >= document.documentElement.scrollHeight - 2) {
      next = sections[sections.length - 1];
    }
    if (next === active) return;
    if (active) links.get(active).forEach(link => link.removeAttribute('aria-current'));
    links.get(next).forEach(link => link.setAttribute('aria-current', 'location'));
    active = next;
  }

  function schedule() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(update);
  }
  window.addEventListener('scroll', schedule, {passive: true});
  window.addEventListener('resize', schedule);
  window.addEventListener('hashchange', schedule);
  window.addEventListener('load', schedule);
  schedule();
})();
