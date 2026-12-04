// Content edited in Pages CMS: data/contact.json, data/members.json, data/news.json.
// The page already carries the contact details and members as plain HTML; this script
// replaces them with the current files and draws the news section when there is news.
(function () {
  if (!window.fetch) return;
  var script = document.currentScript || document.querySelector('script[src*="js/content.js"]');
  var base = script.src.replace(/js\/content\.js.*$/, '');
  var lang = document.documentElement.lang === 'ru' ? 'ru' : 'ro';

  function load(name) {
    return fetch(base + 'data/' + name + '.json', { cache: 'no-cache' }).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
  }
  function text(v) { return String(v == null ? '' : v).replace(/\r/g, '').trim(); }
  function pick(o, name) { return text(o[name + '_' + lang]) || text(o[name + '_ro']) || text(o[name + '_ru']); }
  function el(tag, cls, txt) { var e = document.createElement(tag); if (cls) e.className = cls; if (txt) e.textContent = txt; return e; }
  function src(path) { path = text(path); return /^https?:\/\//.test(path) ? path : base + path.replace(/^\/+/, ''); }
  function link(url) { url = text(url); if (!url) return ''; return /^https?:\/\//i.test(url) ? url : 'https://' + url.replace(/^\/+/, ''); }
  function tel(phone) { var d = phone.replace(/[^\d+]/g, ''); return d.charAt(0) === '0' ? '+373' + d.slice(1) : d; }
  function each(sel, fn) { Array.prototype.forEach.call(document.querySelectorAll(sel), fn); }

  load('contact').then(function (c) {
    if (!c) return;
    var phone = text(c.phone), email = text(c.email), address = pick(c, 'address');
    if (phone) each('[data-c=phone]', function (a) { a.textContent = phone; a.href = 'tel:' + tel(phone); });
    if (email) each('[data-c=email]', function (a) { a.textContent = email; a.href = 'mailto:' + email; });
    if (address) each('[data-c=address]', function (e) { e.textContent = address; });
  });

  load('members').then(function (d) {
    var grid = document.getElementById('members-grid');
    var list = d && Array.isArray(d.members) ? d.members.filter(function (m) { return text(m.name); }) : [];
    if (!grid || !list.length) return;
    var tag = grid.getAttribute('data-tag');
    grid.innerHTML = '';
    list.forEach(function (m) {
      var url = link(m.url), card = el(url ? 'a' : 'div', 'mcard');
      if (url) { card.href = url; card.target = '_blank'; card.rel = 'noopener'; }
      if (text(m.logo)) { var lg = el('span', 'lg'), img = el('img'); img.src = src(m.logo); img.alt = text(m.name); img.loading = 'lazy'; lg.appendChild(img); card.appendChild(lg); }
      card.appendChild(el('b', '', text(m.name)));
      card.appendChild(el('small', '', tag));
      var about = pick(m, 'text');
      if (about) card.appendChild(el('p', '', about));
      grid.appendChild(card);
    });
  });

  load('news').then(function (d) {
    var section = document.getElementById('noutati'), grid = document.getElementById('news-grid');
    var list = d && Array.isArray(d.news) ? d.news.filter(function (n) { return n.active !== false && pick(n, 'title'); }) : [];
    if (!section || !grid || !list.length) return;
    list.sort(function (a, b) { return text(b.date).localeCompare(text(a.date)); });
    list.forEach(function (n) {
      var card = el('article', 'ncard');
      if (text(n.image)) { var img = el('img'); img.src = src(n.image); img.alt = ''; img.loading = 'lazy'; card.appendChild(img); }
      var body = el('div', 'nbody');
      var date = text(n.date) ? new Date(text(n.date).slice(0, 10) + 'T12:00:00') : null;
      if (date && !isNaN(date)) body.appendChild(el('time', '', date.toLocaleDateString(lang === 'ru' ? 'ru-RU' : 'ro-RO', { day: 'numeric', month: 'long', year: 'numeric' })));
      body.appendChild(el('h3', '', pick(n, 'title')));
      var txt = el('div', 'ntext');
      pick(n, 'text').split(/\n\s*\n/).forEach(function (p) { if (p.trim()) txt.appendChild(el('p', '', p.trim())); });
      body.appendChild(txt);
      var more = el('button', 'nmore', section.getAttribute('data-more'));
      more.type = 'button';
      more.addEventListener('click', function () {
        var open = card.classList.toggle('open');
        more.textContent = section.getAttribute(open ? 'data-less' : 'data-more');
      });
      body.appendChild(more);
      card.appendChild(body);
      grid.appendChild(card);
    });
    section.hidden = false;
    each('[data-news-link]', function (a) { a.hidden = false; });
    // the "read more" button is only needed where the text is cut
    each('#news-grid .ncard', function (card) {
      var t = card.querySelector('.ntext');
      if (t.scrollHeight <= t.clientHeight + 2) card.querySelector('.nmore').hidden = true;
    });
  });
})();
