(() => {
  'use strict';
  const settings = document.querySelector('[data-analytics-settings]');
  const control = document.querySelector('[data-analytics-control]');
  const decline = document.querySelector('[data-analytics-decline]');
  const allow = document.querySelector('[data-analytics-allow]');
  if (!settings || !control || !decline || !allow) return;
  const id = settings.dataset.analyticsSettings;
  const key = 'perkgo.analytics.v1';
  const period = 180 * 24 * 60 * 60 * 1000;
  let choice;
  let loading = false;
  let openedFromControl = false;
  try {
    const record = JSON.parse(localStorage.getItem(key) || 'null');
    if (record && record.until > Date.now() && ['allow', 'decline'].includes(record.choice)) choice = record.choice;
  } catch (_) { /* Leave analytics off if storage cannot be read. */ }
  window['ga-disable-' + id] = choice !== 'allow';

  function remember(value) {
    choice = value;
    try {
      localStorage.setItem(key, JSON.stringify({choice: value, until: Date.now() + period}));
    } catch (_) { /* Keep the choice for this page only. */ }
    settings.hidden = true;
    control.setAttribute('aria-expanded', 'false');
    // Return focus to the opener only when the banner was opened from the footer.
    if (openedFromControl) control.focus({preventScroll: true});
    openedFromControl = false;
  }

  function clearAnalyticsCookies() {
    for (const item of document.cookie.split(';')) {
      const name = item.split('=')[0].trim();
      if (/^_ga(?:_|$)/.test(name)) {
        document.cookie = name + '=; Max-Age=0; Path=/';
        document.cookie = name + '=; Max-Age=0; Path=/; Domain=' + location.hostname;
      }
    }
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
  control.setAttribute('aria-expanded', String(!settings.hidden));
  control.addEventListener('click', () => {
    settings.hidden = !settings.hidden;
    control.setAttribute('aria-expanded', String(!settings.hidden));
    openedFromControl = !settings.hidden;
    if (openedFromControl) decline.focus({preventScroll: true});
  });
  decline.addEventListener('click', () => {
    const wasAllowed = choice === 'allow';
    window['ga-disable-' + id] = true;
    clearAnalyticsCookies();
    remember('decline');
    if (wasAllowed) location.reload();
  });
  allow.addEventListener('click', () => { remember('allow'); start(); });
  if (choice === 'allow') start();
  else clearAnalyticsCookies();
})();
