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
      required: 'Vă rugăm să completați câmpurile marcate cu *.',
      optional: ' (opțional)',
      phone: 'Vă rugăm să scrieți un număr de telefon valid.',
      email: 'Vă rugăm să scrieți o adresă de email validă.',
      labels: ['Telefon', 'Email'],
      hints: ['', '', '+373 …', 'nume@companie.md', ''],
      captcha: 'Vă rugăm să confirmați că nu sunteți robot și să încercați din nou.',
      sending: 'Se trimite…',
      error: 'Mesajul nu a putut fi trimis. Vă rugăm să ne sunați la (+373) 79 845 275 sau să ne scrieți la info@bestlab.md.'
    },
    ru: {
      required: 'Пожалуйста, заполните поля, отмеченные *.',
      optional: ' (необязательно)',
      phone: 'Пожалуйста, укажите правильный номер телефона.',
      email: 'Пожалуйста, укажите правильный адрес электронной почты.',
      labels: ['Телефон', 'Email'],
      hints: ['', '', '+373 …', 'name@company.md', ''],
      captcha: 'Пожалуйста, подтвердите, что вы не робот, и попробуйте ещё раз.',
      sending: 'Отправляем…',
      error: 'Не удалось отправить сообщение. Позвоните нам по номеру (+373) 79 845 275 или напишите на info@bestlab.md.'
    }
  }[lang === 'ru' ? 'ru' : 'ro'];

  var form, status, widget, refit, busy = false;

  // Look of the form. The Tilda scripts write their own styles on every field, so these
  // rules need !important to win.
  var FONT = "TildaSans, Arial, sans-serif";
  var CSS = [
    '.bl-form .t-form__inputsbox{display:flex !important;flex-flow:row wrap !important;justify-content:space-between;align-items:flex-start}',
    '.bl-form.bl-done .t-form__inputsbox{display:none !important}',
    '.bl-form .js-successbox{border-radius:8px !important;font-family:' + FONT + ' !important;padding:28px 20px !important;box-sizing:border-box}',
    '.bl-form .t-form__inputsbox>*{flex:0 0 100%;max-width:100%;min-width:0;box-sizing:border-box}',
    '.bl-form.bl-two .t-form__inputsbox>.t-input-group_nm,.bl-form.bl-two .t-form__inputsbox>.t-input-group_in{flex-basis:calc(50% - 8px);max-width:calc(50% - 8px)}',
    '.bl-form .t-input-group{margin-bottom:16px !important}',
    '.bl-form .t-input-title{font-family:' + FONT + ' !important;font-size:14px !important;font-weight:600 !important;color:#2b2b2b !important;letter-spacing:.01em;padding-bottom:6px !important}',
    '.bl-form .t-input-title:after{content:" *";color:#05a84b}',
    '.bl-form .t-input-title.bl-optional:after{content:""}',
    '.bl-form .t-input{font-family:' + FONT + ' !important;font-size:16px !important;border:1px solid #bfdccb !important;border-radius:8px !important;background:#fff !important;padding:0 16px !important;box-sizing:border-box;width:100%;transition:border-color .15s,box-shadow .15s}',
    '.bl-form textarea.t-input{padding:12px 16px !important;min-height:110px;resize:vertical}',
    '.bl-form .t-input::placeholder{color:#9aa7a0 !important;opacity:1}',
    '.bl-form .t-input:hover{border-color:#05a84b !important}',
    '.bl-form .t-input:focus{border-color:#05a84b !important;box-shadow:0 0 0 3px rgba(5,168,75,.18);outline:0}',
    '.bl-form .t-submit{border-radius:8px !important;font-family:' + FONT + ' !important;font-size:16px !important;width:100% !important;height:52px !important;cursor:pointer;transition:background-color .15s,transform .05s}',
    '.bl-form .t-submit:hover{background-color:#048a3e !important}',
    '.bl-form .t-submit:active{transform:translateY(1px)}',
    '.bl-form .t-submit:focus-visible{outline:3px solid rgba(5,168,75,.4);outline-offset:2px}',
    '.bl-form.bl-two .t-submit{width:220px !important}',
    '.bl-status{margin:14px 0 0;padding:10px 14px;border-radius:8px;background:#fff;border:1px solid #bfdccb;color:#1c1c1c;font:400 15px/1.45 ' + FONT + '}',
    '.bl-status.bl-bad{border-color:#f0b8b2;background:#fff6f5;color:#b3261e}'
  ].join('');

  function say(text, bad) {
    status.textContent = text;
    status.className = 'bl-status' + (bad ? ' bl-bad' : '');
    status.style.display = text ? 'block' : 'none';
    if (refit) refit();
  }

  // The phone and email in the error text come from the page footer, which is filled from
  // the editable contact details, so the text never shows an old number.
  function errorText() {
    var tel = document.querySelector('a[href^="tel:"]'), mail = document.querySelector('a[href^="mailto:"]');
    var t = MSG.error;
    if (tel && tel.textContent.trim()) t = t.replace('(+373) 79 845 275', tel.textContent.trim());
    if (mail && mail.textContent.trim()) t = t.replace('info@bestlab.md', mail.textContent.trim());
    return t;
  }

  function send() {
    if (busy) return;
    var inputs = form.querySelectorAll('.t-input-group .t-input');
    var v = [];
    for (var i = 0; i < inputs.length; i++) v.push(inputs[i].value.trim());
    // Fields in order: name, company (optional), phone, email, message.
    if (v.length < 5 || v.some(function (x, n) { return !x && n !== 1; })) { say(MSG.required, true); return; }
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
        if (result !== 'ok') { say(result === 'error' ? errorText() : MSG[result], true); return; }
        say('');
        form.reset();
        var box = form.querySelector('.t-form__inputsbox');
        var done = form.querySelector('.js-successbox');
        if (box && done) {
          form.classList.add('bl-done');
          done.style.display = 'block';
          if (refit) refit();
          if (done.scrollIntoView) done.scrollIntoView({ block: 'center', behavior: 'smooth' });
        }
      });
  }

  function setup(f) {
    form = f;
    form.removeAttribute('action');
    var baseHeight = form.offsetHeight;
    form.classList.add('bl-form');
    var css = document.createElement('style');
    css.textContent = CSS;
    document.head.appendChild(css);

    var trap = document.createElement('div');
    trap.setAttribute('aria-hidden', 'true');
    trap.style.cssText = 'position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden';
    trap.innerHTML = '<label>Website<input name="website" tabindex="-1" autocomplete="off"></label>';
    form.appendChild(trap);

    // The original form has one "Contact" field. Turn it into "Telefon" and add an
    // "Email" field after it, built as a copy so it looks exactly the same.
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
      // The company is optional: say so in its label and drop the star.
      var co = groups[1].querySelector('label');
      if (co) { co.textContent += MSG.optional; co.className += ' bl-optional'; }
      var coIn = groups[1].querySelector('input');
      if (coIn) coIn.removeAttribute('data-tilda-req');
      // The labels already say what each field is, so the grey text inside is only a hint.
      var fields = form.querySelectorAll('.t-input-group .t-input');
      for (var k = 0; k < fields.length; k++) fields[k].placeholder = MSG.hints[k] || '';
    }

    var box = form.querySelector('.t-form__inputsbox') || form;
    var holder = document.createElement('div');
    holder.style.marginTop = '14px';
    status = document.createElement('p');
    status.setAttribute('role', 'status');
    status.className = 'bl-status';
    status.style.display = 'none';
    // The robot check is always shown, between the last field and the button.
    var btnWrap = form.querySelector('.tn-form__submit');
    if (btnWrap && btnWrap.parentNode) {
      holder.style.margin = '2px 0 18px';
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
      form.classList.toggle('bl-two', form.offsetWidth >= 440);
      var extra = Math.max(0, form.offsetHeight - baseHeight);
      var all = board.querySelectorAll('.tn-elem');
      var i, r, line = elem.getBoundingClientRect().top + baseHeight - 90;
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
