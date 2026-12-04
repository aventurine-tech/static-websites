// Calculator, product preselection and small navigation helpers.
(function () {
  var form = document.querySelector('form.offer');

  // "How many pellets do I need": 2 kg of A1 pellets replace about 1 m3 of gas.
  var calc = document.getElementById('calculator');
  if (calc) {
    var num = document.getElementById('calc-gas');
    var range = document.getElementById('calc-range');
    var out = document.getElementById('calc-tons');
    var cta = document.getElementById('calc-cta');
    var disc = document.getElementById('calc-disc');
    var ton = calc.getAttribute('data-ton');
    // discount badge: shown from this many tons (set in the offers content; 0 = never)
    var discFrom = parseFloat(calc.getAttribute('data-disc-from')) || 0;
    var arrow = cta.querySelector('svg');
    var tons = 3;
    var update = function (src) {
      var gas = Math.max(0, Math.min(20000, parseFloat(src.value) || 0));
      if (src === range) num.value = gas; else range.value = gas;
      tons = Math.round(gas * 2 / 100) / 10;
      var shown = String(tons).replace('.', ',');
      out.textContent = shown;
      disc.hidden = !discFrom || tons < discFrom;
      cta.textContent = cta.getAttribute('data-label') + ' ' + shown + ' ' + ton + ' ';
      cta.appendChild(arrow);
    };
    num.addEventListener('input', function () { update(num); });
    range.addEventListener('input', function () { update(range); });
    cta.addEventListener('click', function () {
      if (!form) return;
      form.quantity.value = String(tons).replace('.', ',');
      form.product.selectedIndex = 0;
    });
  }

  // Buttons with data-pick preselect that product in the form.
  document.querySelectorAll('[data-pick]').forEach(function (a) {
    a.addEventListener('click', function () {
      if (form) form.product.selectedIndex = Number(a.getAttribute('data-pick'));
    });
  });

  // The phone bar at the bottom repeats the hero buttons, so it only shows once they are out of view.
  var mbar = document.querySelector('.mbar'), heroCta = document.querySelector('.hero .cta');
  if (mbar) {
    if (heroCta && 'IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        mbar.classList.toggle('show', !entries[0].isIntersecting);
      }).observe(heroCta);
    } else {
      mbar.classList.add('show');
    }
  }

  // Close the phone menu after choosing a link.
  var nav = document.getElementById('nav');
  if (nav) nav.addEventListener('click', function (e) { if (e.target.tagName === 'A') nav.classList.remove('open'); });
})();
