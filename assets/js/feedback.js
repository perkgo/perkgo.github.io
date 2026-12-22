(() => {
  'use strict';

  // Set to the reviewed Google Apps Script /exec URL when it is available.
  const FEEDBACK_ENDPOINT = 'https://script.google.com/macros/s/AKfycbyBM_zaEyf9raOdTHmFBx_cjL6PHvj75z-HKddUursdlXIM5qHCnnernb92MiwUD6ZS/exec';
  const dialog = document.querySelector('#feedback-dialog');
  if (!dialog || typeof dialog.showModal !== 'function') return;
  const form = dialog.querySelector('[data-feedback-form]');
  const submit = form.querySelector('button[type="submit"]');
  const status = dialog.querySelector('[data-feedback-status]');
  let pending = false;
  let openedBy = null;

  if (FEEDBACK_ENDPOINT) {
    submit.disabled = false;
  } else {
    status.textContent = 'Feedback is not open yet.';
  }

  document.querySelectorAll('[data-feedback-open]').forEach(button => {
    button.addEventListener('click', () => {
      if (dialog.open) return;
      openedBy = button;
      dialog.showModal();
    });
    button.hidden = false;
  });
  dialog.querySelector('[data-feedback-close]').addEventListener('click', () => dialog.close());
  dialog.addEventListener('close', () => openedBy?.focus());

  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (!FEEDBACK_ENDPOINT || pending) return;

    const {message, email, website} = form.elements;
    if (!message.value.trim()) {
      status.textContent = 'Enter a message before sending.';
      message.focus();
      return;
    }

    pending = true;
    submit.disabled = true;
    message.readOnly = true;
    email.readOnly = true;
    status.textContent = 'Sending…';
    const controller = new AbortController();
    const timeout = window.setTimeout(() => controller.abort(), 15000);
    try {
      const response = await fetch(FEEDBACK_ENDPOINT, {
        method: 'POST',
        headers: {'Content-Type': 'text/plain;charset=utf-8'},
        body: JSON.stringify({
          message: message.value,
          page: location.origin + location.pathname,
          locale: document.documentElement.lang || 'en',
          tool: '',
          email: email.value,
          website: website.value,
        }),
        signal: controller.signal,
      });
      const result = await response.json();
      if (!response.ok || result?.ok !== true) throw new Error('Feedback not confirmed');
      form.reset();
      status.textContent = 'Thanks. Your feedback was sent.';
    } catch (_) {
      status.textContent = 'Could not confirm delivery. Your message is still here.';
    } finally {
      window.clearTimeout(timeout);
      message.readOnly = false;
      email.readOnly = false;
      pending = false;
      submit.disabled = false;
    }
  });
})();
