// Sends the offer form in the background and shows the result in place.
// The address the form posts to is set in the form's data-endpoint attribute.
(function () {
  var form = document.querySelector('form.offer');
  if (!form) return;
  var status = form.querySelector('.form-status');
  var button = form.querySelector('button[type=submit]');
  var started = Date.now();

  function show(kind) {
    status.textContent = form.getAttribute('data-msg-' + kind);
    status.className = 'form-status ' + kind;
    status.hidden = false;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    // filled trap field or an instant submit means a bot: pretend it worked
    if (form.website.value || Date.now() - started < 3000) { show('ok'); form.reset(); return; }
    var endpoint = form.getAttribute('data-endpoint');
    if (!endpoint) { show('error'); return; }
    button.disabled = true;
    show('sending');
    fetch(endpoint, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return r.ok && j.success !== false; }); })
      .then(function (ok) { show(ok ? 'ok' : 'error'); if (ok) form.reset(); })
      .catch(function () { show('error'); })
      .then(function () { button.disabled = false; });
  });
})();
