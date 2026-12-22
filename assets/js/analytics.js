(() => {
  'use strict';
  const settings = document.querySelector('[data-analytics-settings]');
  const control = document.querySelector('[data-analytics-control]');
  const decline = document.querySelector('[data-analytics-decline]');
  const allow = document.querySelector('[data-analytics-allow]');
  const status = document.querySelector('[data-analytics-status]');
  if (!settings || !control || !decline || !allow || !status) return;
  const id = settings.dataset.analyticsSettings;
  const key = 'perkgo.analytics.v1';
  const period = 180 * 24 * 60 * 60 * 1000;
  let choice = readChoice(true);
  let loading = false;
  let openedFromControl = false;
  window['ga-disable-' + id] = choice !== 'allow';

  function readChoice(checkAllowStorage = false) {
    try {
      const saved = localStorage.getItem(key);
      const record = JSON.parse(saved || 'null');
      if (!record || !(record.until > Date.now()) || !['allow', 'decline'].includes(record.choice)) return;
      // An old Allow must not start analytics in a browser unable to save a withdrawal.
      if (checkAllowStorage && record.choice === 'allow') localStorage.setItem(key, saved);
      return record.choice;
    } catch (_) { /* Leave analytics off if storage is unavailable. */ }
  }

  function persist(value) {
    try {
      localStorage.setItem(key, JSON.stringify({choice: value, until: Date.now() + period}));
      return readChoice() === value;
    } catch (_) { return false; }
  }

  function render() {
    const isOn = choice === 'allow';
    const label = isOn ? 'Turn off analytics' : 'Analytics settings';
    if (control.textContent !== label) control.textContent = label;
    if (isOn) {
      control.removeAttribute('aria-expanded');
      control.removeAttribute('aria-controls');
    } else {
      control.setAttribute('aria-controls', settings.id);
      control.setAttribute('aria-expanded', String(!settings.hidden));
    }
  }

  function finish(value) {
    choice = value;
    settings.hidden = true;
    render();
    if (openedFromControl || settings.contains(document.activeElement)) control.focus({preventScroll: true});
    openedFromControl = false;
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
    } catch (_) { /* Cookie access can be blocked separately from choice storage. */ }
  }

  function stop() {
    window['ga-disable-' + id] = true;
    clearAnalyticsCookies();
  }

  function report(message, visible = false) {
    status.textContent = message;
    status.classList.toggle('sr-only', !visible);
  }

  function withdraw() {
    stop();
    const saved = persist('decline');
    let cleared = false;
    if (!saved) {
      // If writing is blocked, try to remove the old Allow rather than reloading it.
      try {
        localStorage.removeItem(key);
        cleared = localStorage.getItem(key) === null;
      } catch (_) { /* Keep analytics off for this page. */ }
    }
    finish('decline');
    if (saved) report('Analytics is off.');
    else if (cleared) report('Analytics is off. Your choice could not be saved, so you may be asked again.', true);
    else report('Analytics is off on this page. Your choice could not be saved. To keep analytics off, clear this site’s stored data.', true);
  }

  function start() {
    window['ga-disable-' + id] = false;
    if (loading) {
      window.gtag('consent', 'update', {analytics_storage: 'granted'});
      return;
    }
    loading = true;
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('consent', 'default', {analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied'});
    window.gtag('consent', 'update', {analytics_storage: 'granted'});
    window.gtag('js', new Date());
    window.gtag('config', id, {allow_google_signals: false, allow_ad_personalization_signals: false});
    const tag = document.createElement('script');
    tag.async = true;
    tag.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(id);
    document.head.appendChild(tag);
  }

  control.hidden = false;
  settings.hidden = Boolean(choice);
  render();
  control.addEventListener('click', () => {
    if (choice === 'allow') {
      withdraw();
      return;
    }
    settings.hidden = !settings.hidden;
    openedFromControl = !settings.hidden;
    render();
    if (openedFromControl) decline.focus({preventScroll: true});
  });
  decline.addEventListener('click', withdraw);
  allow.addEventListener('click', () => {
    const saved = persist('allow');
    finish('allow');
    start();
    report(saved ? 'Analytics is on.' : 'Analytics is on for this page only. Your choice could not be saved.', !saved);
  });

  function honorWithdrawal() {
    if (choice !== 'allow' || readChoice(true) === 'allow') return;
    stop();
    finish('decline');
    report('Analytics is off.');
  }
  window.addEventListener('storage', (event) => {
    if (event.key === key || event.key === null) honorWithdrawal();
  });
  window.addEventListener('pageshow', (event) => {
    if (event.persisted) honorWithdrawal();
  });
  if (choice === 'allow') start();
  else clearAnalyticsCookies();
})();
