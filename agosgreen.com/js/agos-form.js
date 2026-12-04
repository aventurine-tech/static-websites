// Sends the site's contact forms to our own form handler (aventurine.tech/static-forms/).
// The forms are still drawn by the Tilda scripts; this file only takes over what happens
// when one is submitted, and adds the Cloudflare Turnstile check to each of them.
(function () {
  var ENDPOINT = 'https://aventurine.tech/static-forms/';
  var SITEKEY = '0x4AAAAAAGeHM0noiBVOKX2n';
  var SITE = 'agosgreen.com';
  var me = document.currentScript;
  var lang = (me && me.getAttribute('data-lang')) === 'en' ? 'en' : 'ro';
  var MSG = {
    ro: {
      required: 'Vă rugăm să completați numele, telefonul, emailul și mesajul.',
      phone: 'Vă rugăm să scrieți un număr de telefon valid.',
      email: 'Vă rugăm să scrieți o adresă de email validă.',
      captcha: 'Vă rugăm să confirmați că nu sunteți robot și să încercați din nou.',
      sending: 'Se trimite…',
      error: 'Mesajul nu a putut fi trimis. Vă rugăm să ne sunați la +373 60-252-149 sau să ne scrieți la info@agosgreen.com.'
    },
    en: {
      required: 'Please fill in your name, phone, email and message.',
      phone: 'Please enter a valid phone number.',
      email: 'Please enter a valid email address.',
      captcha: 'Please confirm you are not a robot and try again.',
      sending: 'Sending…',
      error: 'The message could not be sent. Please call us on +373 60-252-149 or write to info@agosgreen.com.'
    }
  }[lang];

  var items = [];   // one entry per form on the page
  var apiAsked = false;

  function setup(form) {
    var it = { form: form, busy: false };
    items.push(it);
    form.removeAttribute('action');
    form.setAttribute('novalidate', '');
    form.classList.add('ag-form');

    var groups = form.querySelectorAll('.t-input-group');
    // Fields in order: name, company (optional), phone, email, message.
    if (groups.length === 5) {
      groups[2].classList.add('ag-half');
      groups[3].classList.add('ag-half');
      var tel = groups[2].querySelector('input'), mail = groups[3].querySelector('input');
      if (tel) { tel.type = 'tel'; tel.autocomplete = 'tel'; }
      if (mail) { mail.type = 'email'; mail.autocomplete = 'email'; }
    }
    // Height of the form as the page was designed for it: four fields and the button.
    var row = groups.length === 5 ? groups[2].offsetHeight + parseFloat(getComputedStyle(groups[2]).marginBottom || 0) : 0;
    it.base = form.offsetHeight - row;

    var trap = document.createElement('div');
    trap.setAttribute('aria-hidden', 'true');
    trap.style.cssText = 'position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden';
    trap.innerHTML = '<label>Website<input name="website" tabindex="-1" autocomplete="off"></label>';
    form.appendChild(trap);

    var box = form.querySelector('.t-form__inputsbox') || form;
    it.holder = document.createElement('div');
    it.holder.className = 'ag-turnstile';
    it.status = document.createElement('p');
    it.status.setAttribute('role', 'status');
    it.status.className = 'ag-status';
    // The robot check is always shown, between the last field and the button.
    var btn = form.querySelector('.tn-form__submit');
    if (btn && btn.parentNode) btn.parentNode.insertBefore(it.holder, btn); else box.appendChild(it.holder);
    box.appendChild(it.status);

    // A Tilda block has a fixed height and fixed positions, so it has no room for the robot
    // check and the messages. Make the block taller by what the form grew: whatever sits
    // below the form moves down, and the shapes behind the form stretch with it.
    it.board = form.closest('.t396__artboard');
    it.elem = form.closest('.tn-elem');
    it.rec = form.closest('.r');
    it.rule = document.createElement('style');
    document.head.appendChild(it.rule);
    if (it.board) it.board.style.overflow = 'visible';
    if (it.elem) it.elem.style.zIndex = '50';
    it.fit = function () {
      if (!it.board || !it.elem || !it.rec) return;
      form.classList.toggle('ag-two', form.offsetWidth >= 400);
      var all = it.board.querySelectorAll('.tn-elem'), i, el, atom, r;
      var anchored = function (e) {
        return typeof window.t396_elem__getFieldValue === 'function' && window.t396_elem__getFieldValue(e, 'axisy') === 'bottom';
      };
      for (i = 0; i < all.length; i++) {
        el = all[i];
        el.style.translate = '';
        atom = el.querySelector('.tn-atom');
        if (atom && atom.agGrown) { atom.style.height = ''; atom.agGrown = false; }
      }
      var delta = Math.round(form.offsetHeight - it.base), extra = Math.max(0, delta);
      var low = anchored(it.elem) && typeof window.t396_elem__renderViewOneField === 'function';
      // The block becomes taller by what the form grew.
      it.rule.textContent = '';
      if (!extra) {
        // Shorter than designed (only the thank-you box is left): a form fixed to the bottom
        // would hang at its old place or drop down, so put its top back where it was.
        if (low && delta) { window.t396_elem__renderViewOneField(it.elem, 'top'); it.elem.style.translate = '0 ' + delta + 'px'; }
        return;
      }
      var h = it.board.offsetHeight + extra, id = '#' + it.rec.id;
      it.rule.textContent = id + ' .t396__artboard,' + id + ' .t396__carrier,' + id + ' .t396__filter{height:' + h + 'px !important;min-height:' + h + 'px !important}';
      // A form fixed to the bottom grows upwards: have the Tilda script place it for its
      // present height, so that the move down below puts its top exactly where it was.
      if (anchored(it.elem) && typeof window.t396_elem__renderViewOneField === 'function') window.t396_elem__renderViewOneField(it.elem, 'top');
      var f = it.elem.getBoundingClientRect();
      var top = anchored(it.elem) ? f.top + extra : f.top, bottom = top + it.base;
      for (i = 0; i < all.length; i++) {
        el = all[i];
        if (el === it.elem) { if (anchored(el)) el.style.translate = '0 ' + extra + 'px'; continue; }
        r = el.getBoundingClientRect();
        if (!r.height) continue;
        if (r.top >= bottom - 30) el.style.translate = '0 ' + extra + 'px';
        else if (r.top <= top && r.bottom >= bottom - 30 && (atom = el.querySelector('.tn-atom'))) {
          atom.style.height = (atom.offsetHeight + extra) + 'px';
          atom.agGrown = true;
        }
      }
    };
    var timer;
    function soon() { clearTimeout(timer); timer = setTimeout(it.fit, 200); }
    window.addEventListener('resize', soon);
    if (window.ResizeObserver) new ResizeObserver(soon).observe(it.holder);
    soon();

    if (window.turnstile) render(it);
    else if (!apiAsked) {
      apiAsked = true;
      window.agosTurnstile = function () { items.forEach(render); };
      var s = document.createElement('script');
      s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=agosTurnstile';
      s.async = true;
      document.head.appendChild(s);
    }
  }

  function render(it) {
    if (it.widget !== undefined || !window.turnstile) return;
    it.widget = window.turnstile.render(it.holder, { sitekey: SITEKEY, language: lang, theme: 'light', appearance: 'always', size: 'flexible' });
  }

  function say(it, text, bad) {
    it.status.textContent = text;
    it.status.className = 'ag-status' + (bad ? ' ag-bad' : '');
    it.status.style.display = text ? 'block' : 'none';
    it.fit();
  }

  function send(it) {
    if (it.busy) return;
    var form = it.form;
    var inputs = form.querySelectorAll('.t-input-group .t-input');
    var v = [];
    for (var i = 0; i < inputs.length; i++) v.push(inputs[i].value.trim());
    if (v.length < 5 || v.some(function (x, n) { return !x && n !== 1; })) { say(it, MSG.required, true); return; }
    if ((v[2].match(/\d/g) || []).length < 6) { say(it, MSG.phone, true); return; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v[3])) { say(it, MSG.email, true); return; }
    var token = window.turnstile && it.widget !== undefined ? window.turnstile.getResponse(it.widget) : '';
    if (!token) { say(it, MSG.captcha, true); return; }

    var data = new FormData();
    data.append('site', SITE);
    data.append('lang', lang);
    data.append('name', v[0]);
    data.append('company', v[1]);
    data.append('phone', v[2]);
    data.append('email', v[3]);
    data.append('message', v[4]);
    data.append('website', form.querySelector('input[name=website]').value);
    data.append('cf-turnstile-response', token);

    it.busy = true;
    say(it, MSG.sending);
    fetch(ENDPOINT, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return r.ok && j.success ? 'ok' : j.reason === 'captcha' ? 'captcha' : 'error'; }); })
      .catch(function () { return 'error'; })
      .then(function (result) {
        it.busy = false;
        if (window.turnstile) window.turnstile.reset(it.widget);
        if (result !== 'ok') { say(it, MSG[result], true); return; }
        say(it, '');
        form.reset();
        // Only the thank-you box stays.
        var done = form.querySelector('.js-successbox');
        if (!done) { done = document.createElement('div'); done.className = 'js-successbox t-form__successbox t-text t-text_md'; form.insertBefore(done, form.firstChild); }
        var text = (it.elem && it.elem.getAttribute('data-field-formmsgsuccess-value')) || form.getAttribute('data-success-message') || '';
        if (text && !done.innerHTML.trim()) done.innerHTML = text;
        form.classList.add('ag-done');
        done.style.display = 'block';
        it.fit();
        if (done.scrollIntoView) done.scrollIntoView({ block: 'center', behavior: 'smooth' });
      });
  }

  // Run before the Tilda handlers and keep them from sending the form to Tilda.
  function take(e) {
    var t = e.target, it = null;
    for (var i = 0; i < items.length; i++) if (items[i].form.contains(t)) it = items[i];
    if (!it) return;
    if (e.type === 'click' && !(t.closest && t.closest('[type=submit], .t-submit'))) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    send(it);
  }
  document.addEventListener('submit', take, true);
  document.addEventListener('click', take, true);

  var tries = 0;
  (function wait() {
    var found = document.querySelectorAll('.tn-atom__form form');
    var want = document.querySelectorAll('.tn-atom__form').length;
    for (var i = 0; i < found.length; i++) if (!found[i].classList.contains('ag-form')) setup(found[i]);
    if (items.length < want && ++tries < 150) setTimeout(wait, 200);
  })();
})();
