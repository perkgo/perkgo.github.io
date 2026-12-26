(() => {
  'use strict';
  const section = document.querySelector('[data-archive-search]');
  if (!section) return;
  const form = section.querySelector('form');
  const input = section.querySelector('input');
  const status = section.querySelector('[role="status"]');
  const results = section.querySelector('.search-results');
  const limit = 10;
  let request = 0;
  let engine;

  function loadEngine() {
    if (!engine) {
      engine = import(section.dataset.pagefindModule).catch(error => {
        engine = undefined;
        throw error;
      });
    }
    return engine;
  }

  form.addEventListener('submit', async event => {
    event.preventDefault();
    const current = ++request;
    const query = input.value.trim();
    results.replaceChildren();
    results.hidden = true;
    if (!query) {
      status.textContent = 'Enter a name or topic to search.';
      return;
    }
    status.textContent = 'Searching…';
    try {
      const pagefind = await loadEngine();
      const { results: matches } = await pagefind.search(query);
      const pages = await Promise.all(matches.slice(0, limit).map(match => match.data()));
      if (current !== request) return;
      for (const page of pages) {
        const url = new URL(page.url, window.location.href);
        if (url.origin !== window.location.origin) continue;
        const row = document.createElement('li');
        const link = document.createElement('a');
        link.href = url.href;
        link.textContent = page.meta.title || url.pathname;
        row.append(link);
        results.append(row);
      }
      results.hidden = !results.childElementCount;
      status.textContent = !matches.length ? 'No articles found. Try another name or topic.' :
        matches.length > limit ? `Showing the first ${limit} of ${matches.length} results.` :
        `${matches.length} ${matches.length === 1 ? 'result' : 'results'}.`;
    } catch {
      if (current === request) status.textContent = 'Search is unavailable right now. Browse the scam archive for channels and scam types.';
    }
  });
  input.addEventListener('search', () => {
    if (!input.value) {
      request++;
      results.replaceChildren();
      results.hidden = true;
      status.textContent = '';
    }
  });
  section.querySelectorAll('[data-search-example]').forEach(button => {
    button.addEventListener('click', () => {
      input.value = button.textContent.trim();
      form.requestSubmit();
    });
  });
  section.querySelector('.search-no-js').hidden = true;
  form.hidden = false;

  function focusSearch() {
    if (location.hash === '#site-search') input.focus({preventScroll: true});
  }
  window.addEventListener('hashchange', focusSearch);
  document.querySelectorAll('.nav-search').forEach(link => {
    link.addEventListener('click', () => {
      if (new URL(link.href).pathname === location.pathname) requestAnimationFrame(focusSearch);
    });
  });
  window.addEventListener('pageshow', () => requestAnimationFrame(focusSearch));
})();
