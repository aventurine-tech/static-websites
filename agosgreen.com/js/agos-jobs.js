/* Job vacancies: cards drawn from data/jobs.json (edited in Pages CMS). No vacancies = the block stays hidden. */
(function () {
  var box = document.getElementById('ag-jobs');
  if (!box || !window.fetch) return;
  var lang = box.getAttribute('data-lang') === 'en' ? 'en' : 'ro';
  var T = lang === 'en' ? { more: 'See more', close: 'Close' } : { more: 'Află detalii', close: 'Închide' };

  function pick(job, name) {
    var v = job[name + '_' + lang] || job[name + '_ro'] || job[name + '_en'] || '';
    return String(v).replace(/\r/g, '').trim();
  }
  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text) e.textContent = text;
    return e;
  }
  /* plain text to paragraphs; lines starting with "-" or "•" become a list */
  function rich(target, text) {
    text.split(/\n\s*\n/).forEach(function (part) {
      var list = null, para = [];
      function flush() { if (para.length) { var p = el('p'); para.forEach(function (l, i) { if (i) p.appendChild(document.createElement('br')); p.appendChild(document.createTextNode(l)); }); target.appendChild(p); para = []; } }
      part.split('\n').forEach(function (line) {
        line = line.trim();
        if (!line) return;
        var m = /^[-•*]\s+(.*)$/.exec(line);
        if (m) { flush(); if (!list) { list = el('ul'); target.appendChild(list); } list.appendChild(el('li', '', m[1])); }
        else { list = null; para.push(line); }
      });
      flush();
    });
  }

  var dialog, lastFocus;
  function close() {
    if (!dialog) return;
    dialog.hidden = true;
    document.documentElement.classList.remove('ag-noscroll');
    if (lastFocus) lastFocus.focus();
  }
  function open(job) {
    if (!dialog) {
      dialog = el('div', 'ag-job-pop');
      dialog.setAttribute('role', 'dialog');
      dialog.setAttribute('aria-modal', 'true');
      dialog.innerHTML = '<div class="ag-job-pop__in"><button type="button" class="ag-job-pop__x"></button><h3 class="ag-job-pop__title"></h3><div class="ag-job-pop__text"></div></div>';
      dialog.querySelector('.ag-job-pop__x').setAttribute('aria-label', T.close);
      dialog.addEventListener('click', function (e) { if (e.target === dialog || e.target.className === 'ag-job-pop__x') close(); });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape') close(); });
      document.body.appendChild(dialog);
    }
    dialog.querySelector('.ag-job-pop__title').textContent = pick(job, 'title');
    var t = dialog.querySelector('.ag-job-pop__text');
    t.innerHTML = '';
    rich(t, pick(job, 'details') || pick(job, 'summary'));
    lastFocus = document.activeElement;
    dialog.hidden = false;
    document.documentElement.classList.add('ag-noscroll');
    dialog.querySelector('.ag-job-pop__x').focus();
  }

  fetch(box.getAttribute('data-src'), { cache: 'no-cache' })
    .then(function (r) { return r.ok ? r.json() : { jobs: [] }; })
    .then(function (data) {
      var jobs = ((data && data.jobs) || []).filter(function (j) { return j && j.active !== false && pick(j, 'title'); });
      if (!jobs.length) return;
      var grid = box.querySelector('.ag-jobs__grid');
      jobs.forEach(function (job) {
        var card = el('article', 'ag-job');
        card.appendChild(el('h3', 'ag-job__title', pick(job, 'title')));
        var sum = pick(job, 'summary');
        if (sum) card.appendChild(el('p', 'ag-job__sum', sum));
        if (pick(job, 'details')) {
          var b = el('button', 'ag-job__btn', T.more);
          b.type = 'button';
          b.addEventListener('click', function () { open(job); });
          card.appendChild(b);
        }
        grid.appendChild(card);
      });
      box.querySelector('.ag-jobs__lead').textContent = box.getAttribute('data-lead') || '';
      box.hidden = false;
    })
    .catch(function () {});
})();
