// Header that turns solid after the first scroll, the phone menu, buttons that
// preselect a value in the form, and the phone bar that steps aside near the form.
(function () {
  var header = document.querySelector('.header');
  var nav = document.querySelector('.nav');
  var burger = document.querySelector('.burger');

  function paint() { if (header) header.classList.toggle('solid', window.scrollY > 24); }
  paint();
  window.addEventListener('scroll', paint, { passive: true });

  function menu(open) {
    nav.classList.toggle('open', open);
    header.classList.toggle('open', open);
    burger.setAttribute('aria-expanded', open ? 'true' : 'false');
  }
  if (burger && nav) {
    burger.addEventListener('click', function () { menu(!nav.classList.contains('open')); });
    nav.addEventListener('click', function (e) { if (e.target.tagName === 'A') menu(false); });
  }

  // Logo animation: the C draws itself and the O slides into it. Plays on load
  // (header logo only) and again when the pointer comes over a logo.
  var logos = document.querySelectorAll('.logo');
  function play(el) { el.classList.remove('play'); void el.offsetWidth; el.classList.add('play'); }
  for (var i = 0; i < logos.length; i++) {
    logos[i].addEventListener('mouseenter', function () { play(this); });
  }
  if (logos[0]) play(logos[0]);

  // Day / night button: remembers the choice for this visit and draws the page again.
  var mode = document.querySelector('.mode');
  if (mode) mode.addEventListener('click', function () {
    var next = document.documentElement.classList.contains('day') ? 'night' : 'day';
    try { sessionStorage.setItem('mode', next); } catch (e) {}
    if (/[?&]mode=/.test(location.search)) location.replace(location.pathname + location.hash); else location.reload();
  });

  // Gallery: pictures open in a viewer on the page, with arrows, keyboard and swipe.
  var gal = document.querySelector('.gal');
  if (gal) {
    var links = gal.querySelectorAll('a'), at = 0, lb = document.createElement('div'), sx = null;
    var mk = function (cls, label, text) { var b = document.createElement('button'); b.type = 'button'; b.className = cls; b.setAttribute('aria-label', label); b.textContent = text; lb.appendChild(b); return b; };
    lb.className = 'lb'; lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true');
    var pic = document.createElement('img'), count = document.createElement('div'); count.className = 'c';
    lb.appendChild(pic); lb.appendChild(count);
    var bx = mk('x', gal.getAttribute('data-close') || 'Close', '\u00d7'), bp = mk('p', gal.getAttribute('data-prev') || 'Previous', '\u2039'), bn = mk('n', gal.getAttribute('data-next') || 'Next', '\u203a');
    document.body.appendChild(lb);
    var show = function (i) { at = (i + links.length) % links.length; pic.src = links[at].href; pic.alt = links[at].querySelector('img').alt; count.textContent = (at + 1) + ' / ' + links.length; };
    var open = function (i) { show(i); lb.classList.add('on'); document.documentElement.style.overflow = 'hidden'; bx.focus(); };
    var shut = function () { lb.classList.remove('on'); document.documentElement.style.overflow = ''; links[at].focus(); };
    for (var k = 0; k < links.length; k++) (function (i) { links[i].addEventListener('click', function (e) { e.preventDefault(); open(i); }); })(k);
    bx.addEventListener('click', shut); bp.addEventListener('click', function () { show(at - 1); }); bn.addEventListener('click', function () { show(at + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) shut(); });
    document.addEventListener('keydown', function (e) { if (!lb.classList.contains('on')) return; if (e.key === 'Escape') shut(); else if (e.key === 'ArrowLeft') show(at - 1); else if (e.key === 'ArrowRight') show(at + 1); });
    lb.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; }, { passive: true });
    lb.addEventListener('touchend', function (e) { if (sx === null) return; var d = e.changedTouches[0].clientX - sx; sx = null; if (Math.abs(d) > 40) show(at + (d < 0 ? 1 : -1)); });
  }

  var message = document.querySelector('textarea[name=message]');
  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('[data-space]') : null;
    if (a && message && !message.value) message.value = a.getAttribute('data-space');
  });

  var bar = document.querySelector('.mbar');
  var watched = document.querySelectorAll('.hero .btns, #contact');
  if (bar && watched.length && 'IntersectionObserver' in window) {
    var seen = [];
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var i = seen.indexOf(en.target);
        if (en.isIntersecting && i < 0) seen.push(en.target);
        if (!en.isIntersecting && i >= 0) seen.splice(i, 1);
      });
      bar.classList.toggle('hide', seen.length > 0);
    });
    Array.prototype.forEach.call(watched, function (el) { io.observe(el); });
  }
})();
