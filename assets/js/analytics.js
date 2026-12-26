(() => {
  'use strict';
  const settings = document.querySelector('[data-analytics-settings]');
  const control = document.querySelector('[data-analytics-control]');
  const off = document.querySelector('[data-analytics-off]');
  const decline = document.querySelector('[data-analytics-decline]');
  const allow = document.querySelector('[data-analytics-allow]');
  const status = document.querySelector('[data-analytics-status]');
  const dismiss = document.querySelector('[data-analytics-dismiss]');
  const title = document.getElementById('analytics-title');
  const main = document.getElementById('main');
  if (location.origin !== 'https://perkgo.github.io' || !settings || !control || !off || !decline || !allow || !status || !dismiss || !title || !main) return;

  const id = settings.dataset.analyticsSettings;
  const key = 'perkgo.analytics.v1';
  const fallbackKey = key + '.withdrawn';
  const probeKey = key + '.probe';
  const period = 180 * 24 * 60 * 60 * 1000;
  // EU/EEA (EU 27 + IS, LI, NO), plus GB, CH, CA, TR, RU.
  const regions = [
    'AT', 'BE', 'BG', 'CY', 'CZ', 'DE', 'DK', 'EE', 'ES', 'FI', 'FR', 'GR',
    'HR', 'HU', 'IE', 'IS', 'IT', 'LI', 'LT', 'LU', 'LV', 'MT', 'NL', 'NO',
    'PL', 'PT', 'RO', 'SE', 'SI', 'SK', 'GB', 'CH', 'CA', 'TR', 'RU'
  ];
  const ads = {ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied'};
  const denied = {analytics_storage: 'denied', ...ads};
  const granted = {analytics_storage: 'granted', ...ads};
  let choice = readChoice();
  let configured = false;
  let tag;
  let openedFromControl = false;
  const disable = 'ga-disable-' + id;

  window.dataLayer = window.dataLayer || [];
  window.gtag = window.gtag || function () { window.dataLayer.push(arguments); };
  window[disable] = choice === 'decline' || choice === 'unavailable';
  // Queue regional and global defaults before any measurement command or script request.
  window.gtag('consent', 'default', {...denied, region: regions});
  window.gtag('consent', 'default', granted);
  if (choice === 'allow') window.gtag('consent', 'update', granted);
  if (window[disable]) window.gtag('consent', 'update', denied);

  function readChoice() {
    try {
      if (localStorage.getItem(fallbackKey) === 'yes') return 'decline';
      const record = JSON.parse(localStorage.getItem(key) || 'null');
      // Honor existing refusals even after their old expiry so the new global default does not override them.
      if (record && record.choice === 'decline') return 'decline';
      // Without a writable choice store, do not start on a default or a previously saved Allow.
      if (localStorage.getItem(probeKey) !== null) localStorage.removeItem(probeKey);
      localStorage.setItem(probeKey, '1');
      if (localStorage.getItem(probeKey) !== '1') return 'unavailable';
      localStorage.removeItem(probeKey);
      if (record && record.choice !== 'allow') return 'unavailable';
      if (record && record.choice === 'allow' && record.until > Date.now()) return 'allow';
      return 'default';
    } catch (_) { return 'unavailable'; }
  }

  function saveChoice(value) {
    try {
      localStorage.setItem(key, JSON.stringify(value === 'allow' ? {choice: value, until: Date.now() + period} : {choice: value}));
      if (value === 'allow') localStorage.removeItem(fallbackKey);
      if (readChoice() === value) return true;
    } catch (_) { /* A separate denial marker can replace a stale Allow if the normal write fails. */ }
    if (value === 'decline') {
      try {
        localStorage.setItem(fallbackKey, 'yes');
        return readChoice() === 'decline';
      } catch (_) { /* If both writes fail, keep this page off and show a warning. */ }
    }
    return false;
  }

  function render() {
    off.hidden = choice === 'decline' || choice === 'unavailable';
    control.setAttribute('aria-expanded', String(!settings.hidden));
  }

  function closeSettings() {
    const active = document.activeElement;
    const focusInSettings = settings.contains(active);
    settings.hidden = true;
    render();
    if (focusInSettings) {
      if (openedFromControl) control.focus();
      else main.focus({preventScroll: true});
    } else if (active === off && off.hidden) {
      control.focus({preventScroll: true});
    }
    openedFromControl = false;
  }

  function finish(value) {
    choice = value;
    closeSettings();
  }

  function clearAnalyticsCookies() {
    try {
      for (const item of document.cookie.split(';')) {
        const name = item.split('=')[0].trim();
        if (/^_ga(?:_|$)/.test(name)) {
          document.cookie = name + '=; Max-Age=0; Path=/';
          document.cookie = name + '=; Max-Age=0; Path=/; Domain=' + location.hostname;
        }
      }
    } catch (_) { /* The browser may block cookie access. */ }
  }

  function stop() {
    window[disable] = true;
    window.gtag('consent', 'update', denied);
    clearAnalyticsCookies();
  }

  function report(message, visible = false) {
    status.textContent = message;
    status.classList.toggle('sr-only', !visible);
  }

  function withdraw() {
    stop();
    const saved = saveChoice('decline');
    finish('decline');
    report(saved ? 'Analytics is off.' : 'Analytics is off on this page. Your browser did not save the change. Check your browser settings before leaving this page.', !saved);
  }

  function start() {
    if (tag) return;
    if (!configured) {
      configured = true;
      window.gtag('js', new Date());
      window.gtag('config', id, {allow_google_signals: false, allow_ad_personalization_signals: false});
    }
    tag = document.createElement('script');
    tag.async = true;
    tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(id);
    tag.addEventListener('error', () => {
      tag.remove();
      tag = undefined;
      window[disable] = true;
      if (choice !== 'decline') report('Google Analytics could not load on this page.', true);
    }, {once: true});
    document.head.appendChild(tag);
  }

  control.hidden = false;
  settings.hidden = choice !== 'default';
  render();
  control.addEventListener('click', () => {
    if (!settings.hidden && openedFromControl) {
      closeSettings();
      return;
    }
    settings.hidden = false;
    openedFromControl = true;
    render();
    settings.scrollIntoView({block: 'start'});
    title.focus({preventScroll: true});
  });
  dismiss.addEventListener('click', closeSettings);
  settings.addEventListener('keydown', (event) => {
    if (event.key !== 'Escape' || event.defaultPrevented) return;
    event.preventDefault();
    closeSettings();
  });
  off.addEventListener('click', withdraw);
  decline.addEventListener('click', withdraw);
  allow.addEventListener('click', () => {
    if (!saveChoice('allow')) {
      stop();
      finish('unavailable');
      report('Analytics is off on this page because your browser could not save your choice.', true);
      return;
    }
    finish('allow');
    window[disable] = false;
    window.gtag('consent', 'update', granted);
    start();
    report('Analytics is allowed.');
  });

  function honorWithdrawal() {
    if (choice !== 'allow' && choice !== 'default') return;
    const saved = readChoice();
    if (saved === 'allow' || (saved === 'default' && choice === 'default')) return;
    stop();
    finish('decline');
    report('Analytics is off.');
  }
  window.addEventListener('storage', (event) => {
    if (event.key === key || event.key === fallbackKey || event.key === null) honorWithdrawal();
  });
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) honorWithdrawal();
  });
  document.addEventListener('visibilitychange', () => {
    if (document.visibilityState === 'visible') honorWithdrawal();
  });

  if (window[disable]) clearAnalyticsCookies();
  else start();
})();
