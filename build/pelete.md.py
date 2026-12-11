# -*- coding: utf-8 -*-
"""Writes pelete.md/index.html (RO) and pelete.md/ru/index.html (RU).

Run from anywhere:  python3 build/pelete.md.py
The page texts and layout are in build/pelete.md/ro.html and ru.html; edit those, not the
two generated pages. The contact details, offers, prices and questions are content, kept in
content/pelete.md/*.json and edited in Pages CMS (.pages.yml). A GitHub workflow runs this
script whenever the content, the templates or the script change.
"""
import hashlib
import io
import json
import os
import re
import sys
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'pelete.md')
CONTENT = os.path.join(ROOT, 'content', 'pelete.md')
TEMPLATES = os.path.join(ROOT, 'build', 'pelete.md')

ARROW = '<svg><use href="#i-arrow"/></svg>'
TEXT = {
    'ro': {'offer_btn': 'Cere oferta', 'ask': 'Cere prețul pentru %s', 'order': 'Comandă %s',
           'per_ton': 'lei / tonă', 'hours': 'Program',
           'note': 'Estimare orientativă: 2 kg de peleți înlocuiesc aproximativ 1 m³ de gaz natural.',
           'note_money': ' Calcul la tariful gazului de %(gas)s lei/m³ (cu TVA) și la prețul peleților de %(a1)s lei/kg pentru A1 și %(a2)s lei/kg pentru A2.'},
    'ru': {'offer_btn': 'Запросить предложение', 'ask': 'Узнать цену на %s', 'order': 'Заказать %s',
           'per_ton': 'леев за тонну', 'hours': 'График работы',
           'note': 'Ориентировочный расчёт: 2 кг пеллет заменяют примерно 1 м³ природного газа.',
           'note_money': ' Расчёт по тарифу на газ %(gas)s лея/м³ (с НДС) и цене пеллет %(a1)s лея/кг для A1 и %(a2)s лея/кг для A2.'},
}


def content(name):
    with io.open(os.path.join(CONTENT, name + '.json'), encoding='utf-8') as fh:
        return json.load(fh)


def clean(value):
    """Text typed in the editor, safe to put into the page."""
    return escape(str(value if value is not None else '').strip(), quote=True)


def lines(value):
    return clean(value).replace('\r', '').replace('\n', '<br>')


def pick(item, key, lang):
    """The text in the page's language; the Russian page falls back to Romanian."""
    return (item.get('%s_%s' % (key, lang)) or '').strip() or (item.get(key + '_ro') or '').strip()


def price(value):
    """'4500' or '4 500 lei' -> '4 500'; empty when no price is set."""
    digits = re.sub(r'\D', '', str(value if value is not None else ''))
    if not digits or not int(digits):
        return ''
    return '{:,}'.format(int(digits)).replace(',', ' ')


CONTACT = content('contact')
OFFERS = content('offers')
PRICES = content('prices')
FAQ = [i for i in content('faq').get('items') or [] if (i.get('q_ro') or '').strip()]

def version():
    """Changes whenever the stylesheet or a script changes, so browsers and the CDN
    fetch the new file instead of a cached one."""
    digest = hashlib.sha1()
    for name in ('css/site.css', 'js/site.js', 'js/form.js'):
        with io.open(os.path.join(ROOT, 'pelete.md', name), 'rb') as fh:
            digest.update(fh.read())
    return digest.hexdigest()[:8]


VERSION = version()
_phone = (CONTACT.get('phone') or '').strip()
_digits = re.sub(r'\D', '', _phone)
# a local number (061 156 004) is dialled as +373 61 156 004
PHONE_TEL = '+' + _digits if _phone.startswith('+') else '+373' + _digits.lstrip('0')


def page(lang):
    t = TEXT[lang]
    with io.open(os.path.join(TEMPLATES, lang + '.html'), encoding='utf-8') as fh:
        html = fh.read()
    address = pick(CONTACT, 'address', lang)
    postcode = (CONTACT.get('postcode') or '').strip()

    jsonld = {
        '@context': 'https://schema.org', '@type': 'LocalBusiness', 'name': 'Pelete.md',
        'legalName': 'Landresource SRL', 'url': 'https://pelete.md/', 'telephone': PHONE_TEL,
        'email': (CONTACT.get('email') or '').strip(), 'image': 'https://pelete.md/img/a1.webp',
        'address': {'@type': 'PostalAddress', 'streetAddress': (CONTACT.get('address_ro') or '').strip(),
                    'postalCode': postcode, 'addressCountry': 'MD'},
        'areaServed': 'MD',
    }

    hours = pick(CONTACT, 'hours', lang)
    hours_row = ''
    if hours:
        hours_row = ('\n        <li><span class="ic"><svg><use href="#i-clock"/></svg></span><span><small>%s</small>'
                     '<b>%s</b></span></li>' % (t['hours'], lines(hours)))

    cards = []
    for o in OFFERS.get('offers') or []:
        if o.get('active', True) is False or not pick(o, 'title', lang):
            continue
        label = pick(o, 'label', lang)
        cards.append(
            '      <article class="offer-card hot">%s<h3>%s</h3><p>%s</p>'
            '<a class="btn btn-primary" href="#contact">%s %s</a></article>\n' % (
                '<span class="k">%s</span>' % clean(label) if label else '',
                clean(pick(o, 'title', lang)), lines(pick(o, 'text', lang)), t['offer_btn'], ARROW))

    try:
        disc_from = max(0, int(OFFERS.get('calc_discount_from') or 0))
    except (TypeError, ValueError):
        disc_from = 0
    badge = pick(OFFERS, 'calc_badge', lang)
    if not badge:
        disc_from = 0
    calc_badge = '<div class="calc-badges"><span id="calc-disc" hidden>%s</span></div>' % clean(badge)

    faq = ''.join(
        '      <details><summary>%s</summary><p>%s</p></details>\n' % (clean(pick(i, 'q', lang)), lines(pick(i, 'a', lang)))
        for i in FAQ)

    values = {
        'JSONLD': '<script type="application/ld+json">%s</script>' % json.dumps(jsonld, ensure_ascii=False).replace('</', '<\\/'),
        'PHONE': clean(_phone), 'PHONE_TEL': PHONE_TEL, 'EMAIL': clean(CONTACT.get('email')),
        'ADDRESS_FULL': clean(', '.join(p for p in (postcode, address) if p)), 'ADDRESS': clean(address),
        'HOURS_ROW': hours_row, 'OFFERS': ''.join(cards), 'CALC_BADGE': calc_badge,
        'DISC_FROM': str(disc_from), 'FAQ': faq,
    }
    # calculator in lei: gas tariff per m3 and pellet prices per kg (from the prices per ton)
    def number(value):
        try:
            return max(0.0, float(re.sub(r'[^0-9.,]', '', str(value if value is not None else '')).replace(',', '.') or 0))
        except ValueError:
            return 0.0

    def shown(value):
        return ('%.2f' % value).replace('.', ',')
    gas = number(PRICES.get('gas'))
    kg = dict((k, int(re.sub(r'\D', '', str(PRICES.get(k) or '')) or 0) / 1000.0) for k in ('a1', 'a2'))
    values['GAS_PRICE'] = '%g' % gas
    values['KG_A1'] = '%g' % kg['a1']
    values['KG_A2'] = '%g' % kg['a2']
    values['CALC_NOTE'] = t['note']
    if gas and kg['a1'] and kg['a2']:
        values['CALC_NOTE'] += t['note_money'] % {'gas': shown(gas), 'a1': shown(kg['a1']), 'a2': shown(kg['a2'])}
    note = pick(PRICES, 'note', lang)
    for key in ('a1', 'a2'):
        name = key.upper()
        amount = price(PRICES.get(key))
        values['PRICE_' + name] = ''
        values['BTN_' + name] = (t['order'] if amount else t['ask']) % name
        if amount:
            values['PRICE_' + name] = '          <p class="price"><b>%s</b> %s%s</p>\n' % (
                amount, t['per_ton'], '<small>%s</small>' % clean(note) if note else '')

    values['V'] = VERSION

    def put(match):
        return values[match.group(1)]
    html, count = re.subn(r'\{\{([A-Z0-9_]+)\}\}', put, html)
    return html


for lang, name in (('ro', 'index.html'), ('ru', os.path.join('ru', 'index.html'))):
    with io.open(os.path.join(OUT, name), 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(page(lang))
    print('wrote', os.path.join(OUT, name))
