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
