// Small page behaviour: the phone menu, the bottom bar on phones, and "ask for a price" links that
// preselect their product in the contact form (data-pick = option number).
(function () {
  var nav = document.getElementById('nav');
  var burger = document.querySelector('.burger');
  if (nav && burger) {
    burger.addEventListener('click', function () { nav.classList.toggle('open'); });
    nav.addEventListener('click', function (e) { if (e.target.tagName === 'A') nav.classList.remove('open'); });
  }

  // The bottom bar on phones repeats the hero buttons, so it stays hidden while
  // those buttons or the contact form are on screen.
  var dock = document.querySelector('.dock');
  var watched = [document.querySelector('.hero .cta'), document.querySelector('form.offer')].filter(Boolean);
  if (dock && watched.length && 'IntersectionObserver' in window) {
    var visible = new Set();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) visible.add(en.target); else visible.delete(en.target); });
      dock.classList.toggle('hide', visible.size > 0);
    });
    watched.forEach(function (el) { io.observe(el); });
  }

  var select = document.querySelector('form.offer select[name=product]');
  if (!select) return;
  document.addEventListener('click', function (e) {
    var link = e.target.closest ? e.target.closest('[data-pick]') : null;
    if (!link) return;
    var n = parseInt(link.getAttribute('data-pick'), 10);
    if (n >= 0 && n < select.options.length) select.selectedIndex = n;
  });
})();
