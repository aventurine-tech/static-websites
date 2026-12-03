// Sends the offer form in the background to the form handler at aventurine.tech/static-forms/ (django-websites repo, staticforms app)
// and shows the result in place. The handler address is in the form's data-endpoint.
(function () {
  var form = document.querySelector('form.offer');
  if (!form) return;
  var status = form.querySelector('.form-status');
  var button = form.querySelector('button[type=submit]');

  function show(kind) {
    status.textContent = form.getAttribute('data-msg-' + kind) || form.getAttribute('data-msg-error');
    status.className = 'form-status ' + (kind === 'captcha' ? 'error' : kind);
    status.hidden = false;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var endpoint = form.getAttribute('data-endpoint');
    if (!endpoint) { show('error'); return; }
    var data = new FormData(form);
    if (!data.get('cf-turnstile-response')) { show('captcha'); return; }
    button.disabled = true;
    show('sending');
    fetch(endpoint, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return r.ok && j.success ? 'ok' : j.reason === 'captcha' ? 'captcha' : 'error'; }); })
      .catch(function () { return 'error'; })
      .then(function (result) {
        show(result);
        if (result === 'ok') form.reset();
        if (window.turnstile) window.turnstile.reset();
        button.disabled = false;
      });
  });
})();
