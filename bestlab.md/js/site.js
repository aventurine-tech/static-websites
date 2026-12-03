// Small page behaviour: the phone menu, and "request a test" links that
// preselect what is being tested in the contact form (data-pick = option number).
(function () {
  var nav = document.getElementById('nav');
  var burger = document.querySelector('.burger');
  if (nav && burger) {
    burger.addEventListener('click', function () { nav.classList.toggle('open'); });
    nav.addEventListener('click', function (e) { if (e.target.tagName === 'A') nav.classList.remove('open'); });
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
