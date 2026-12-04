// Phone menu, and buttons that preselect the subject in the contact form.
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
  var subject = document.querySelector('select[name=product]');
  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('[data-pick]') : null;
    if (a && subject) subject.selectedIndex = +a.getAttribute('data-pick');
  });
})();
