// Calculator, product preselection and small navigation helpers.
(function () {
  var form = document.querySelector('form.offer');

  // "How many pellets do I need": 2 kg of pellets replace about 1 m3 of gas. With a gas
  // tariff and pellet prices set (data-gas, data-a1, data-a2, lei per m3 / per kg) it also
  // shows what the pellets cost, what the gas costs and the difference.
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
    var product = 'a1';
    var picks = calc.querySelectorAll('.calc-pick button');
    var nameOut = document.getElementById('calc-name');
    var money = document.getElementById('calc-money');
    var gasPrice = parseFloat(calc.getAttribute('data-gas')) || 0;
    var cur = calc.getAttribute('data-cur') || 'lei';
    var lei = function (n) {
      return String(Math.round(n)).replace(/\B(?=(\d{3})+$)/g, '\u00a0') + '\u00a0' + cur;
    };
    var update = function (src) {
      var gas = Math.max(0, Math.min(20000, parseFloat(src.value) || 0));
      if (src === range) num.value = gas; else range.value = gas;
      tons = Math.round(gas * 2 / 100) / 10;
      var shown = String(tons).replace('.', ',');
      out.textContent = shown;
      disc.hidden = !discFrom || tons < discFrom;
      cta.textContent = cta.getAttribute('data-label') + ' ' + shown + ' ' + ton + ' ';
      cta.appendChild(arrow);
      var kgPrice = parseFloat(calc.getAttribute('data-' + product)) || 0;
      if (money) {
        money.hidden = !(gasPrice && kgPrice && gas);
        var pellets = tons * 1000 * kgPrice, gasCost = gas * gasPrice;
        document.getElementById('calc-pellet').textContent = lei(pellets);
        document.getElementById('calc-gascost').textContent = lei(gasCost);
        document.getElementById('calc-save').textContent = lei(gasCost - pellets);
        document.getElementById('calc-save-row').hidden = gasCost - pellets <= 0;
      }
    };
    picks.forEach(function (b) {
      b.addEventListener('click', function () {
        product = b.getAttribute('data-p');
        picks.forEach(function (o) { o.classList.toggle('on', o === b); o.setAttribute('aria-pressed', o === b); });
        if (nameOut) nameOut.textContent = product.toUpperCase();
        update(num);
      });
    });
    update(num);
    num.addEventListener('input', function () { update(num); });
    range.addEventListener('input', function () { update(range); });
    cta.addEventListener('click', function () {
      if (!form) return;
      form.quantity.value = String(tons).replace('.', ',');
      form.product.selectedIndex = product === 'a2' ? 1 : 0;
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
