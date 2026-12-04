// Phone menu, buttons that preselect the consumer type in the form,
// one open question at a time, and the phone bar that steps aside near the form.
(function () {
  var nav = document.querySelector('.nav');
  var burger = document.querySelector('.burger');
  if (burger && nav) {
    burger.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.tagName === 'A') { nav.classList.remove('open'); burger.setAttribute('aria-expanded', 'false'); }
    });
  }

  var type = document.querySelector('select[name=product]');
  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('[data-pick]') : null;
    if (a && type) type.selectedIndex = +a.getAttribute('data-pick');
  });

  var items = document.querySelectorAll('.faq details');
  Array.prototype.forEach.call(items, function (d) {
    d.addEventListener('toggle', function () {
      if (!d.open) return;
      Array.prototype.forEach.call(items, function (other) { if (other !== d) other.open = false; });
    });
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
