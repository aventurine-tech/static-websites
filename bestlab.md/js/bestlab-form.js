// Sends the contact form to our own form handler (aventurine.tech/static-forms/) instead of
// Tilda's form service. The form itself is still drawn by the Tilda scripts; this file only takes
// over what happens when it is submitted, and adds the Cloudflare Turnstile check.
(function () {
  var ENDPOINT = 'https://aventurine.tech/static-forms/';
  var SITEKEY = '0x4AAAAAAGeHM0noiBVOKX2n';
  var me = document.currentScript;
  var lang = (me && me.getAttribute('data-lang')) || 'ro';
  var MSG = {
    ro: {
      required: 'Vă rugăm să completați toate câmpurile.',
      phone: 'Vă rugăm să scrieți un număr de telefon valid.',
      email: 'Vă rugăm să scrieți o adresă de email validă.',
      labels: ['Telefon', 'Email'],
      captcha: 'Vă rugăm să confirmați că nu sunteți robot și să încercați din nou.',
      sending: 'Se trimite…',
      error: 'Mesajul nu a putut fi trimis. Vă rugăm să ne sunați la (+373) 79 845 275 sau să ne scrieți la info@bestlab.md.'
    },
    ru: {
      required: 'Пожалуйста, заполните все поля.',
      phone: 'Пожалуйста, укажите правильный номер телефона.',
      email: 'Пожалуйста, укажите правильный адрес электронной почты.',
      labels: ['Телефон', 'Email'],
      captcha: 'Пожалуйста, подтвердите, что вы не робот, и попробуйте ещё раз.',
      sending: 'Отправляем…',
      error: 'Не удалось отправить сообщение. Позвоните нам по номеру (+373) 79 845 275 или напишите на info@bestlab.md.'
    }
  }[lang === 'ru' ? 'ru' : 'ro'];

  var form, status, widget, refit, busy = false;

  function say(text, bad) {
    status.textContent = text;
    status.style.color = bad ? '#c0271b' : '#000';
    status.style.display = text ? 'block' : 'none';
    if (refit) refit();
  }

  function send() {
    if (busy) return;
    var inputs = form.querySelectorAll('.t-input-group .t-input');
    var v = [];
    for (var i = 0; i < inputs.length; i++) v.push(inputs[i].value.trim());
    // Fields in order: name, company, phone, email, message.
    if (v.length < 5 || v.some(function (x) { return !x; })) { say(MSG.required, true); return; }
    if ((v[2].match(/\d/g) || []).length < 6) { say(MSG.phone, true); return; }
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v[3])) { say(MSG.email, true); return; }
    var token = window.turnstile && widget !== undefined ? window.turnstile.getResponse(widget) : '';
    if (!token) { say(MSG.captcha, true); return; }

    var data = new FormData();
    data.append('site', 'bestlab.md');
    data.append('lang', lang);
    data.append('name', v[0]);
    data.append('company', v[1]);
    data.append('phone', v[2]);
    data.append('email', v[3]);
    data.append('message', v[4]);
    data.append('website', form.querySelector('input[name=website]').value);
    data.append('cf-turnstile-response', token);

    busy = true;
    say(MSG.sending);
    fetch(ENDPOINT, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return r.ok && j.success ? 'ok' : j.reason === 'captcha' ? 'captcha' : 'error'; }); })
      .catch(function () { return 'error'; })
      .then(function (result) {
        busy = false;
        if (window.turnstile) window.turnstile.reset(widget);
        if (result !== 'ok') { say(MSG[result], true); return; }
        say('');
        form.reset();
        var box = form.querySelector('.t-form__inputsbox');
        var done = form.querySelector('.js-successbox');
        if (box && done) { box.style.display = 'none'; done.style.display = 'block'; }
      });
  }

  function setup(f) {
    form = f;
    form.removeAttribute('action');

    var trap = document.createElement('div');
    trap.setAttribute('aria-hidden', 'true');
    trap.style.cssText = 'position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden';
    trap.innerHTML = '<label>Website<input name="website" tabindex="-1" autocomplete="off"></label>';
    form.appendChild(trap);

    // The original form has one "Contact" field. Turn it into "Telefon" and add an
    // "Email" field after it, built as a copy so it looks exactly the same.
    var added = 0;
    var groups = form.querySelectorAll('.t-input-group');
    if (groups.length === 4) {
      var tel = groups[2], mail = tel.cloneNode(true);
      var relabel = function (g, text, type, name, id) {
        var l = g.querySelector('label'), i = g.querySelector('input');
        if (l) { l.textContent = text; l.setAttribute('for', id); }
        i.id = id; i.type = type; i.name = name; i.placeholder = text; i.value = '';
        g.setAttribute('data-field-name', name);
      };
      relabel(tel, MSG.labels[0], 'tel', 'Phone', tel.querySelector('input').id);
      relabel(mail, MSG.labels[1], 'email', 'Email', 'input_bestlab_email');
      mail.removeAttribute('data-input-lid');
      tel.parentNode.insertBefore(mail, tel.nextSibling);
      added = mail.offsetHeight + 20;
    }

    var box = form.querySelector('.t-form__inputsbox') || form;
    var holder = document.createElement('div');
    holder.style.marginTop = '14px';
    status = document.createElement('p');
    status.setAttribute('role', 'status');
    status.style.cssText = 'display:none;margin:12px 0 0;padding:8px 10px;background:rgba(255,255,255,.94);border-radius:4px;font:400 15px/1.4 Arial,sans-serif';
    // The robot check is always shown, between the last field and the button.
    var btnWrap = form.querySelector('.tn-form__submit');
    if (btnWrap && btnWrap.parentNode) {
      holder.style.margin = '0 0 16px';
      btnWrap.parentNode.insertBefore(holder, btnWrap);
    } else {
      box.appendChild(holder);
    }
    box.appendChild(status);
    // The Tilda block has a fixed height and fixed positions, so it has no room for the
    // robot check and the messages. Let the block show what is below the button, make it
    // taller, and move whatever sits under the form (on phones: the triangle) down as well.
    var board = form.closest && form.closest('.t396__artboard');
    var elem = form.closest && form.closest('.tn-elem');
    if (board) board.style.overflow = 'visible';
    if (elem) elem.style.zIndex = '50';
    function fit() {
      if (!board || !elem) return;
      var extra = added + (holder.offsetHeight ? holder.offsetHeight + 16 : 0) + (status.offsetHeight ? status.offsetHeight + 12 : 0);
      var all = board.querySelectorAll('.tn-elem');
      var i, r, line = elem.getBoundingClientRect().bottom - extra - 90;
      for (i = 0; i < all.length; i++) {
        if (all[i] === elem) continue;
        all[i].style.translate = '';
        r = all[i].getBoundingClientRect();
        if (extra && r.top > line) all[i].style.translate = '0 ' + extra + 'px';
      }
      board.style.marginBottom = extra + 'px';
    }
    refit = fit;
    var fitTimer;
    function fitSoon() { clearTimeout(fitTimer); fitTimer = setTimeout(fit, 250); }
    window.addEventListener('resize', fitSoon);
    if (window.ResizeObserver) new ResizeObserver(fitSoon).observe(holder);

    window.bestlabTurnstile = function () {
      widget = window.turnstile.render(holder, { sitekey: SITEKEY, language: lang, theme: 'light', appearance: 'always', size: 'flexible' });
    };
    var s = document.createElement('script');
    s.src = 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit&onload=bestlabTurnstile';
    s.async = true;
    document.head.appendChild(s);

    // Run before the Tilda handlers and keep them from sending the form to Tilda.
    function take(e) {
      if (!form.contains(e.target)) return;
      if (e.type === 'click' && !(e.target.closest && e.target.closest('[type=submit], .t-submit'))) return;
      e.preventDefault();
      e.stopImmediatePropagation();
      send();
    }
    document.addEventListener('submit', take, true);
    document.addEventListener('click', take, true);
  }

  var tries = 0;
  (function wait() {
    var f = document.querySelector('.tn-atom__form form');
    if (f) { setup(f); return; }
    if (++tries < 150) setTimeout(wait, 200);
  })();
})();
