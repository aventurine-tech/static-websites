#!/usr/bin/env python3
"""Builds the landresource.md pages (Romanian + Russian) into landresource.md/.

The texts that change (contacts, products, prices, offer, numbers, questions,
search texts, cookie page) are in content/landresource.md/*.json and are edited
with Pages CMS (see .pages.yml). Everything else, the layout and the fixed
texts, is in this file. A Russian field left empty shows the Romanian text.

Run from anywhere:  python3 build/landresource.md.py
The "Build pages from content" workflow runs it after every change of the content.
"""
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONTENT = os.path.join(ROOT, 'content', 'landresource.md')
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'landresource.md')
SITE = 'https://landresource.md/'
FORM_ENDPOINT = 'https://aventurine.tech/static-forms/'
TURNSTILE_SITEKEY = '0x4AAAAAAGeHM0noiBVOKX2n'


def load(name):
    with open(os.path.join(CONTENT, name + '.json'), encoding='utf-8') as f:
        return json.load(f)


C = {name: load(name) for name in ('contact', 'seo', 'offer', 'numbers', 'products', 'faq', 'cookies')}

PHONE = C['contact']['phone'].strip()
_digits = re.sub(r'\D', '', PHONE)
# a number written the local way (0xx ...) gets Moldova's country code for the call link
TEL = 'tel:+' + (_digits if PHONE.startswith('+') else '373' + _digits.lstrip('0'))
EMAIL = C['contact']['email'].strip()
MAP = C['contact']['map_url'].strip()

SYMBOLS = '''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <defs>
    <symbol id="i-phone" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.900v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.700c.1 1 .4 1.9.7 2.800a2 2 0 0 1-.5 2.100L8.1 9.900a16 16 0 0 0 6 6l1.3-1.300a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.8.7a2 2 0 0 1 1.7 2z"/></symbol>
    <symbol id="i-mail" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="3"/><path d="m3 7 9 6 9-6"/></symbol>
    <symbol id="i-pin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/></symbol>
    <symbol id="i-check" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12.5 4.5 4.500L19 7.5"/></symbol>
    <symbol id="i-arrow" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></symbol>
    <symbol id="i-menu" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M4 7h16M4 12h16M4 17h16"/></symbol>
    <symbol id="i-shield" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/></symbol>
    <symbol id="i-award" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="9" r="6"/><path d="m8.5 14-1.5 8 5-3 5 3-1.5-8"/></symbol>
    <symbol id="i-cog" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3.2"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/></symbol>
    <symbol id="i-factory" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21V10l6 4v-4l6 4V4h4l2 17z"/><path d="M7 17h2M12 17h2"/></symbol>
    <symbol id="i-box" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9 12 4l9 5v11H3z"/><path d="M8 20v-7h8v7M8 16.5h8"/></symbol>
    <symbol id="i-coin" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M15 9.500c-.5-1-1.6-1.5-3-1.5-1.7 0-3 .8-3 2s1 1.7 3 2 3 .8 3 2-1.3 2-3 2c-1.4 0-2.5-.5-3-1.500M12 6v12"/></symbol>
    <symbol id="i-home" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m3 11 9-8 9 8"/><path d="M5 10v10h14V10"/><path d="M10 20v-6h4v6"/></symbol>
    <symbol id="i-truck" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2 6h11v10H2zM13 9h4l4 4v3h-8z"/><circle cx="6.5" cy="17.5" r="2"/><circle cx="17" cy="17.5" r="2"/></symbol>
    <symbol id="i-leaf" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 19c0-9 5-14 15-15 0 10-5 15-15 15z"/><path d="M5 19c3-5 6-8 10-10"/></symbol>
    <symbol id="i-paw" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="7" cy="10" r="1.8"/><circle cx="11" cy="6.5" r="1.8"/><circle cx="15.5" cy="7.5" r="1.8"/><circle cx="18" cy="12" r="1.8"/><path d="M8.5 17.5c0-2.5 2-4.5 4.2-4.5s3.8 1.7 3.8 3.8c0 1.7-1.3 2.7-2.8 2.7-1 0-1.5-.4-2.4-.4s-2.8-.1-2.8-1.6z"/></symbol>
    <symbol id="i-store" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 9l1.5-5h13L20 9M4 9v11h16V9"/><path d="M4 9c0 1.5 1.2 2.5 2.7 2.5S9.3 10.5 9.3 9c0 1.5 1.2 2.5 2.7 2.5s2.7-1 2.7-2.5c0 1.5 1.2 2.5 2.7 2.5S20 10.5 20 9"/><path d="M10 20v-5h4v5"/></symbol>
    <symbol id="i-clock" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/></symbol>
  </defs>
</svg>'''

# Fixed parts of each product: picture, label colour and extra link. The texts are in products.json.
PRODUCTS = [
    dict(key='peleti', img='p-peleti', pill='pill_bio', g=False, extra={'ro': 'Detalii pe pelete.md', 'ru': 'Подробнее на pelete.md', 'url': 'https://pelete.md/'}),
    dict(key='lucerna', img='p-lucerna', pill='pill_feed', g=True),
    dict(key='furaj', img='p-furaj', pill='pill_feed', g=True),
    dict(key='asternut', img='p-asternut', pill='pill_pet', g=False),
]

# Fixed texts of the layout, per language.
T = {'ro': {'lang': 'ro',
        'base': '',
        'n_prod': 'Produse',
        'n_why': 'De ce peleți',
        'n_how': 'Cum comand',
        'n_faq': 'Întrebări',
        'n_contact': 'Contact',
        'menu': 'Meniu',
        'offer_short': 'Cere ofertă',
        'call': 'Sună acum',
        'eyebrow': 'Producător din Moldova · Chișinău',
        'h1': 'Peleți și furaje granulate, <em>direct de la fabrică</em>',
        'lead': 'Producem biocombustibili și furaje granulate din materie primă 100% naturală. Cumpărați de la producător, la preț de producător, fără intermediari.',
        'cta1': 'Cere oferta de preț',
        't1': '100% natural, fără adaosuri chimice',
        't2': 'Calitate stabilă și testată',
        't3': 'Răspuns în aceeași zi lucrătoare',
        'pick_h': 'Ce produs vă interesează?',
        'pick_p': 'Alegeți produsul și primiți prețul pentru cantitatea dorită.',
        'pick_foot': 'Vă răspundem cu oferta în aceeași zi lucrătoare.',
        'prod_eye': 'Produsele noastre',
        'prod_h': 'Patru produse granulate, dintr-o singură fabrică',
        'prod_p': 'Fără conservanți și fără substanțe chimice de legare. Spuneți-ne cantitatea și vă trimitem prețul.',
        'pill_bio': 'Biocombustibil',
        'pill_feed': 'Furaje',
        'pill_pet': 'Animale de companie',
        'ask': 'Cere preț',
        'who_eye': 'Pentru cine',
        'who_h': 'Soluția potrivită pentru fiecare client',
        'who': [('home', 'Case și afaceri', 'Peleți pentru cazane și centrale: căldură constantă, cenușă puțină, depozitare ușoară.', 'peleti'),
                ('leaf', 'Ferme și crescători', 'Lucernă și furaj combinat granulat, cu proteină și valoare energetică cunoscute.', 'lucerna'),
                ('paw', 'Proprietari de animale', 'Așternut igienic natural și biodegradabil, pentru animalele de companie.', 'asternut'),
                ('store', 'Magazine și distribuitori', 'Cereți oferta pentru cantități mari, direct de la producător.', None)],
        'who_more': 'Cere ofertă',
        'why_eye': 'De ce peleți',
        'why_h': 'Mai multă căldură din fiecare kilogram, mai puțină cenușă',
        'why_p': 'Peleții ard mai curat decât lemnele și cărbunii: dau mai multă căldură decât lemnele și lasă de zeci de ori mai puțină cenușă decât cărbunii.',
        'why_pts': ['Mai multă căldură decât lemnele, la aceeași cantitate',
                    'Până la 1 % cenușă: curățați cazanul mult mai rar',
                    'Combustibil din rumeguș curat, cu impact redus asupra mediului'],
        'why_btn': 'Cere preț la peleți',
        'd1': 'Peleți față de lemne și cărbuni',
        'c0': 'Caracteristici',
        'c1': 'Peleți',
        'c2': 'Lemne',
        'c3': 'Cărbuni',
        'r_cal': 'Putere calorifică (MJ/kg)',
        'r_ash': 'Cenușă (%)',
        'r_hum': 'Umiditate (%)',
        'r_eco': 'Impact ecologic favorabil',
        'hi': 'Ridicat',
        'mid': 'Mediu',
        'lo': 'Scăzut',
        'adv_eye': 'Avantajele noastre',
        'adv_h': 'De ce să cumpărați de la Land Resource',
        'adv_p': 'Land Resource SRL este o companie de producție și comercializare, specializată în biocombustibili și furaje combinate granulate, cu o experiență vastă '
                 'în domeniu.',
        'adv': [('shield', 'Calitate stabilă și testată', 'Aceeași calitate verificată, de la un lot la altul.'),
                ('award', 'Calitate superioară', 'Materie primă naturală și curată, fără adaosuri chimice.'),
                ('cog', 'Tehnologie modernă', 'Linii moderne de producere și granulare.'),
                ('factory', 'Capacitate mare de producție', 'Aproximativ 2000 de tone pe an: avem marfă și pentru comenzi mari.'),
                ('box', 'Depozitare sigură', 'Produsele sunt păstrate uscate și în siguranță până la livrare.'),
                ('coin', 'Prețuri competitive', 'Preț de producător, fără intermediari.')],
        'how_eye': 'Cum comand',
        'how_h': 'Comandați în trei pași simpli',
        'how': [('Ne scrieți sau ne sunați', 'Spuneți-ne produsul și cantitatea, prin formular sau la telefon.'),
                ('Primiți oferta', 'Vă răspundem în aceeași zi lucrătoare cu prețul și condițiile.'),
                ('Stabilim livrarea', 'Ne înțelegem asupra termenului și a modului de livrare sau ridicare.')],
        'faq_eye': 'Întrebări frecvente',
        'faq_h': 'Ce ne întreabă clienții',
        'tel': 'Telefon',
        'email': 'Email',
        'addr': 'Adresă',
        'map': 'Vezi pe hartă',
        'ct_eye': 'Contact',
        'ct_h': 'Cereți oferta de preț',
        'ct_p': 'Spuneți-ne ce produs vă interesează și ce cantitate. Revenim cu prețul și condițiile de livrare.',
        'f_name': 'Nume și prenume *',
        'f_phone': 'Telefon *',
        'f_prod': 'Produs',
        'f_msg': 'Mesajul dumneavoastră',
        'f_ph': 'Cantitate, localitate, alte detalii',
        'f_send': 'Trimite cererea',
        'f_note': 'Vă răspundem în aceeași zi lucrătoare.',
        'm_captcha': 'Vă rugăm să confirmați că nu sunteți robot și să încercați din nou.',
        'm_sending': 'Se trimite…',
        'm_ok': 'Mulțumim! Am primit cererea și revenim în cel mai scurt timp.',
        'm_err': 'Mesajul nu a putut fi trimis. Vă rugăm să ne sunați la {phone} sau să ne scrieți la {email}.',
        'cookies': 'Cookie-uri',
        'dp': 'Protecția datelor',
        'back': 'Înapoi la pagina principală',
        'f_other': 'Mai multe produse / altceva'},
 'ru': {'lang': 'ru',
        'base': '../',
        'n_prod': 'Продукция',
        'n_why': 'О пеллетах',
        'n_how': 'Как заказать',
        'n_faq': 'Вопросы',
        'n_contact': 'Контакты',
        'menu': 'Меню',
        'offer_short': 'Узнать цену',
        'call': 'Позвонить',
        'eyebrow': 'Производитель из Молдовы · Кишинёв',
        'h1': 'Пеллеты и гранулированные корма <em>прямо с завода</em>',
        'lead': 'Производим биотопливо и гранулированные корма из 100% натурального сырья. Покупайте у производителя, по цене производителя, без посредников.',
        'cta1': 'Запросить цену',
        't1': '100% натурально, без химических добавок',
        't2': 'Стабильное проверенное качество',
        't3': 'Ответ в тот же рабочий день',
        'pick_h': 'Какой продукт вас интересует?',
        'pick_p': 'Выберите продукт и получите цену на нужное количество.',
        'pick_foot': 'Отвечаем с предложением в тот же рабочий день.',
        'prod_eye': 'Наша продукция',
        'prod_h': 'Четыре гранулированных продукта с одного завода',
        'prod_p': 'Без консервантов и химических связующих веществ. Назовите количество, и мы пришлём цену.',
        'pill_bio': 'Биотопливо',
        'pill_feed': 'Корма',
        'pill_pet': 'Домашние животные',
        'ask': 'Узнать цену',
        'who_eye': 'Для кого',
        'who_h': 'Подходящее решение для каждого клиента',
        'who': [('home', 'Дома и предприятия', 'Пеллеты для котлов: ровное тепло, мало золы, удобное хранение.', 'peleti'),
                ('leaf', 'Фермы и животноводы', 'Гранулированная люцерна и комбикорм с известным содержанием протеина и энергии.', 'lucerna'),
                ('paw', 'Владельцы животных', 'Натуральный биоразлагаемый гигиенический наполнитель для домашних животных.', 'asternut'),
                ('store', 'Магазины и дистрибьюторы', 'Запросите предложение на крупные партии напрямую у производителя.', None)],
        'who_more': 'Запросить цену',
        'why_eye': 'Почему пеллеты',
        'why_h': 'Больше тепла с каждого килограмма, меньше золы',
        'why_p': 'Пеллеты горят чище дров и угля: дают больше тепла, чем дрова, и оставляют в десятки раз меньше золы, чем уголь.',
        'why_pts': ['Больше тепла, чем от дров, при том же количестве',
                    'До 1 % золы: чистить котёл нужно намного реже',
                    'Топливо из чистых опилок с низким воздействием на природу'],
        'why_btn': 'Узнать цену на пеллеты',
        'd1': 'Пеллеты в сравнении с дровами и углём',
        'c0': 'Характеристики',
        'c1': 'Пеллеты',
        'c2': 'Дрова',
        'c3': 'Уголь',
        'r_cal': 'Теплота сгорания (МДж/кг)',
        'r_ash': 'Зольность (%)',
        'r_hum': 'Влажность (%)',
        'r_eco': 'Экологичность',
        'hi': 'Высокая',
        'mid': 'Средняя',
        'lo': 'Низкая',
        'adv_eye': 'Наши преимущества',
        'adv_h': 'Почему стоит покупать у Land Resource',
        'adv_p': 'Land Resource SRL – производственно-торговая компания, специализирующаяся на биотопливе и гранулированных комбикормах, с большим опытом в этой '
                 'области.',
        'adv': [('shield', 'Стабильное проверенное качество', 'Одинаковое проверенное качество от партии к партии.'),
                ('award', 'Высшее качество', 'Натуральное чистое сырьё без химических добавок.'),
                ('cog', 'Современные технологии', 'Современные линии производства и гранулирования.'),
                ('factory', 'Большая производственная мощность', 'Около 2000 тонн в год: товар есть и для крупных заказов.'),
                ('box', 'Надёжное хранение', 'Продукция хранится в сухости и сохранности до отгрузки.'),
                ('coin', 'Конкурентные цены', 'Цена производителя, без посредников.')],
        'how_eye': 'Как заказать',
        'how_h': 'Заказ в три простых шага',
        'how': [('Напишите или позвоните', 'Назовите продукт и количество в форме или по телефону.'),
                ('Получите предложение', 'В тот же рабочий день отвечаем с ценой и условиями.'),
                ('Согласуем доставку', 'Договариваемся о сроке и способе доставки или самовывоза.')],
        'faq_eye': 'Частые вопросы',
        'faq_h': 'О чём нас спрашивают клиенты',
        'tel': 'Телефон',
        'email': 'Email',
        'addr': 'Адрес',
        'map': 'Показать на карте',
        'ct_eye': 'Контакты',
        'ct_h': 'Запросите цену',
        'ct_p': 'Расскажите, какой продукт вас интересует и в каком количестве. Мы ответим с ценой и условиями доставки.',
        'f_name': 'Имя и фамилия *',
        'f_phone': 'Телефон *',
        'f_prod': 'Продукт',
        'f_msg': 'Ваше сообщение',
        'f_ph': 'Количество, населённый пункт, другие детали',
        'f_send': 'Отправить запрос',
        'f_note': 'Отвечаем в тот же рабочий день.',
        'm_captcha': 'Пожалуйста, подтвердите, что вы не робот, и попробуйте ещё раз.',
        'm_sending': 'Отправляем…',
        'm_ok': 'Спасибо! Мы получили запрос и ответим в ближайшее время.',
        'm_err': 'Не удалось отправить сообщение. Пожалуйста, позвоните нам по номеру {phone} или напишите на {email}.',
        'cookies': 'Файлы cookie',
        'dp': 'Защита данных',
        'back': 'На главную страницу',
        'f_other': 'Несколько продуктов / другое'}}

ARROW = '<svg><use href="#i-arrow"/></svg>'
CHECK = '<svg><use href="#i-check"/></svg>'


def esc(s):
    return html.escape(str(s or '').strip(), quote=True)


def tr(d, name, lang):
    """Field `name` of a content entry in the page language; Russian falls back to Romanian."""
    v = d.get(name + '_' + lang)
    if isinstance(v, str):
        v = v.strip()
    return v or d.get(name + '_ro') or ''


def rich(s):
    """Editor text with the two things it may contain besides plain text:
    [text](address) links and the {telefon} / {email} placeholders."""
    s = esc(s)
    s = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', lambda m: '<a href="%s">%s</a>' % (m.group(2), m.group(1)), s)
    s = s.replace('{telefon}', '<a href="%s">%s</a>' % (TEL, esc(PHONE)))
    s = s.replace('{email}', '<a href="mailto:%s">%s</a>' % (esc(EMAIL), esc(EMAIL)))
    return s.replace('\n', '<br>')


def products(lang):
    """Products switched on in the editor, in page order, with their texts in `lang`."""
    out = []
    for p in PRODUCTS:
        d = C['products'].get(p['key']) or {}
        if d.get('active') is False:
            continue
        facts = [f for f in (tr(d, 'facts', lang) or []) if str(f).strip()]
        out.append(dict(p, name=tr(d, 'name', lang), short=tr(d, 'short', lang), txt=tr(d, 'text', lang),
                        facts=facts, price=tr(d, 'price', lang)))
    return out


def pick(prods, key):
    """Number of the product's option in the form; the last option is 'something else'."""
    for i, p in enumerate(prods):
        if p['key'] == key:
            return i
    return len(prods)


def head(t, title, desc, path):
    b = t['base']
    lang = t['lang']
    page = path.split('/')[-1]
    # the editor saves the picture's path; only its file name matters, it is always served from img/share/
    share = (C['seo'].get('share_image') or 'land-resource.jpg').split('/')[-1]
    og_image = f'\n<meta property="og:image" content="{SITE}img/share/{esc(share)}">\n<meta name="twitter:card" content="summary_large_image">'
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow"><!-- the server removes this line on the real domain; it keeps the preview copy out of search -->
<meta name="theme-color" content="#0d2a1b">
<link rel="canonical" href="{SITE}{path}">
<link rel="alternate" hreflang="ro" href="{SITE}{page}">
<link rel="alternate" hreflang="ru" href="{SITE}ru/{page}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Land Resource">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{path}">{og_image}
<link rel="icon" href="{b}img/favicon.png" type="image/png">
<link rel="stylesheet" href="{b}css/site.css">
</head>
<body>

{SYMBOLS}
'''


def brand(t, href):
    return f'<a class="brand" href="{href}" aria-label="Land Resource"><img src="{t["base"]}img/mark.png" alt="" width="102" height="200"><b>Land<span>Resource</span></b></a>'


def header(t, p='', pellets=True):
    ro, ru = ('on', '') if t['lang'] == 'ro' else ('', 'on')
    page = 'cookies.html' if p else ''
    ro_href = ('./' if t['lang'] == 'ro' else '../') + page
    ru_href = ('ru/' if t['lang'] == 'ro' else './') + page
    why = f'''      <a href="{p}#de-ce-peleti">{t['n_why']}</a>\n''' if pellets else ''
    return f'''<header class="site-head">
  <div class="wrap">
    {brand(t, p + '#top')}
    <nav class="nav" id="nav">
      <a href="{p}#produse">{t['n_prod']}</a>
{why}      <a href="{p}#cum-comand">{t['n_how']}</a>
      <a href="{p}#intrebari">{t['n_faq']}</a>
      <a href="{p}#contact">{t['n_contact']}</a>
    </nav>
    <div class="head-right">
      <div class="lang"><a class="{ro}" href="{ro_href}">RO</a><a class="{ru}" href="{ru_href}">RU</a></div>
      <a class="tel" href="{TEL}"><svg><use href="#i-phone"/></svg><span>{esc(PHONE)}</span></a>
      <a class="btn btn-primary btn-sm head-cta" href="{p}#contact">{t['offer_short']}</a>
      <button class="burger" aria-label="{t['menu']}"><svg><use href="#i-menu"/></svg></button>
    </div>
  </div>
</header>
'''


def footer(t, p=''):
    return f'''<footer>
  <div class="wrap">
    {brand(t, p + '#top')}
    <nav><a href="{p}#produse">{t['n_prod']}</a><a href="{p}#cum-comand">{t['n_how']}</a><a href="{p}#contact">{t['n_contact']}</a><a href="cookies.html">{t['cookies']}</a><a href="{t['base']}protectia-datelor/">{t['dp']}</a></nav>
    <span>© 2026 Landresource SRL</span>
  </div>
</footer>

<div class="dock">
  <a class="btn btn-ghost" href="{TEL}"><svg><use href="#i-phone"/></svg>{t['call']}</a>
  <a class="btn btn-primary" href="{p}#contact">{t['offer_short']} {ARROW}</a>
</div>
'''


def home(t):
    b = t['base']
    lang = t['lang']
    prods = products(lang)
    pellets = any(p['key'] == 'peleti' for p in prods)

    offer = ''
    if C['offer'].get('active') and tr(C['offer'], 'text', lang):
        offer = f'''<div class="offer-bar">
  <div class="wrap"><span>{rich(tr(C['offer'], 'text', lang))}</span><a href="#contact">{t['offer_short']} {ARROW}</a></div>
</div>
'''

    picks = '\n'.join(f'      <a class="row" href="#contact" data-pick="{i}"><img src="{b}img/{p["img"]}.webp" alt="" width="400" height="400"><span>{esc(p["name"])}<small>{esc(p["short"])}</small></span>{ARROW}</a>' for i, p in enumerate(prods))

    def card(i, p):
        facts = ''.join(f'<li>{CHECK}<span>{esc(f)}</span></li>' for f in p['facts'])
        facts = f'\n          <ul class="facts">{facts}</ul>' if facts else ''
        price = f'\n          <div class="price">{esc(p["price"])}</div>' if p['price'] else ''
        extra = f'<a class="btn btn-line btn-sm" href="{p["extra"]["url"]}" target="_blank" rel="noopener">{p["extra"][lang]}</a>' if p.get('extra') else ''
        return f'''      <article class="product">
        <img src="{b}img/{p['img']}.webp" alt="" width="400" height="400" loading="lazy">
        <div class="body">
          <span class="pill{' g' if p['g'] else ''}">{t[p['pill']]}</span>
          <h3>{esc(p['name'])}</h3>
          <p>{esc(p['txt'])}</p>{facts}{price}
          <div class="acts"><a class="btn btn-primary btn-sm" href="#contact" data-pick="{i}">{t['ask']} {ARROW}</a>{extra}</div>
        </div>
      </article>'''
    cards = '\n'.join(card(i, p) for i, p in enumerate(prods))

    nums = [n for n in C['numbers'].get('numbers', []) if str(n.get('value', '')).strip()]
    cells = '\n'.join(f'    <div class="cell"><div class="n">{esc(n["value"])}' + (f'<sub>{esc(tr(n, "unit", lang))}</sub>' if tr(n, 'unit', lang) else '') + f'</div><div class="u">{esc(tr(n, "label", lang))}</div></div>' for n in nums)
    strip = f'''
<section class="strip">
  <div class="wrap" style="--n:{len(nums)}">
{cells}
  </div>
</section>
''' if nums else ''

    who = '\n'.join(f'      <div class="feat"><div class="ic"><svg><use href="#i-{ic}"/></svg></div><h3>{h}</h3><p>{p}</p><a class="more" href="#contact" data-pick="{pick(prods, k)}">{t["who_more"]} {ARROW}</a></div>'
                    for ic, h, p, k in t['who'] if k is None or any(x['key'] == k for x in prods))
    advs = '\n'.join(f'      <div class="feat"><div class="ic"><svg><use href="#i-{ic}"/></svg></div><h3>{h}</h3><p>{p}</p></div>' for ic, h, p in t['adv'])
    why = ''.join(f'<li>{CHECK}<span>{x}</span></li>' for x in t['why_pts'])
    steps = '\n'.join(f'      <div class="step"><h3>{h}</h3><p>{p}</p></div>' for h, p in t['how'])
    questions = [q for q in C['faq'].get('items', []) if tr(q, 'q', lang) and tr(q, 'a', lang)]
    faq = '\n'.join(f'      <details{" open" if i == 0 else ""}><summary>{esc(tr(q, "q", lang))}</summary><p>{rich(tr(q, "a", lang))}</p></details>' for i, q in enumerate(questions))
    opts = ''.join(f'<option>{esc(p["name"])}</option>' for p in prods) + f'<option>{t["f_other"]}</option>'
    m_err = esc(t['m_err'].format(phone=PHONE, email=EMAIL))

    why_section = f'''
<section id="de-ce-peleti">
  <div class="wrap split">
    <div>
      <div class="sec-head">
        <span class="eyebrow">{t['why_eye']}</span>
        <h2>{t['why_h']}</h2>
        <p>{t['why_p']}</p>
      </div>
      <ul class="facts" style="font-size:17px;gap:12px;margin-bottom:30px">{why}</ul>
      <a class="btn btn-primary" href="#contact" data-pick="{pick(prods, 'peleti')}">{t['why_btn']} {ARROW}</a>
    </div>
    <div class="sheet">
      <h3>{t['d1']}</h3>
      <table>
        <thead><tr><th>{t['c0']}</th><th class="best">{t['c1']}</th><th>{t['c2']}</th><th>{t['c3']}</th></tr></thead>
        <tbody>
          <tr><td>{t['r_cal']}</td><td class="best">18–20</td><td>13–15</td><td>25–30</td></tr>
          <tr><td>{t['r_ash']}</td><td class="best">0,5–1</td><td>1–2</td><td>10–20</td></tr>
          <tr><td>{t['r_hum']}</td><td class="best">8–10</td><td>20</td><td>5–15</td></tr>
          <tr><td>{t['r_eco']}</td><td class="best">{t['hi']}</td><td>{t['mid']}</td><td>{t['lo']}</td></tr>
        </tbody>
      </table>
    </div>
  </div>
</section>
''' if pellets else ''

    faq_section = f'''
<section id="intrebari" class="alt">
  <div class="wrap">
    <div class="sec-head center">
      <span class="eyebrow">{t['faq_eye']}</span>
      <h2>{t['faq_h']}</h2>
    </div>
    <div class="faq">
{faq}
    </div>
  </div>
</section>
''' if questions else ''

    path = '' if lang == 'ro' else 'ru/'
    return head(t, tr(C['seo'], 'title', lang), tr(C['seo'], 'description', lang), path) + offer + header(t, pellets=pellets) + f'''
<main id="top">

<section class="hero">
  <div class="wrap">
    <div>
      <span class="eyebrow">{t['eyebrow']}</span>
      <h1>{t['h1']}</h1>
      <p class="lead">{t['lead']}</p>
      <div class="cta">
        <a class="btn btn-primary" href="#contact">{t['cta1']} {ARROW}</a>
        <a class="btn btn-ghost" href="{TEL}"><svg><use href="#i-phone"/></svg>{esc(PHONE)}</a>
      </div>
      <ul class="ticks">
        <li>{CHECK}{t['t1']}</li>
        <li>{CHECK}{t['t2']}</li>
        <li>{CHECK}{t['t3']}</li>
      </ul>
    </div>
    <aside class="pick">
      <h2>{t['pick_h']}</h2>
      <p>{t['pick_p']}</p>
{picks}
      <div class="foot"><svg><use href="#i-clock"/></svg>{t['pick_foot']}</div>
    </aside>
  </div>
</section>
{strip}
<section id="produse">
  <div class="wrap">
    <div class="sec-head">
      <span class="eyebrow">{t['prod_eye']}</span>
      <h2>{t['prod_h']}</h2>
      <p>{t['prod_p']}</p>
    </div>
    <div class="products">
{cards}
    </div>
  </div>
</section>

<section id="pentru-cine" class="alt">
  <div class="wrap">
    <div class="sec-head">
      <span class="eyebrow">{t['who_eye']}</span>
      <h2>{t['who_h']}</h2>
    </div>
    <div class="grid-4">
{who}
    </div>
  </div>
</section>
{why_section}
<section id="avantaje" class="dark">
  <div class="wrap">
    <div class="sec-head">
      <span class="eyebrow">{t['adv_eye']}</span>
      <h2>{t['adv_h']}</h2>
      <p>{t['adv_p']}</p>
    </div>
    <div class="grid-3">
{advs}
    </div>
  </div>
</section>

<section id="cum-comand">
  <div class="wrap">
    <div class="sec-head center">
      <span class="eyebrow">{t['how_eye']}</span>
      <h2>{t['how_h']}</h2>
    </div>
    <div class="steps">
{steps}
    </div>
    <div class="cta-row">
      <a class="btn btn-primary" href="#contact">{t['cta1']} {ARROW}</a>
      <a class="btn btn-line" href="{TEL}"><svg><use href="#i-phone"/></svg>{esc(PHONE)}</a>
    </div>
  </div>
</section>
{faq_section}
<section id="contact">
  <div class="wrap contact">
    <div class="info">
      <span class="eyebrow">{t['ct_eye']}</span>
      <h2>{t['ct_h']}</h2>
      <p>{t['ct_p']}</p>
      <ul>
        <li><span class="ic"><svg><use href="#i-phone"/></svg></span><span><small>{t['tel']}</small><b><a href="{TEL}">{esc(PHONE)}</a></b></span></li>
        <li><span class="ic"><svg><use href="#i-mail"/></svg></span><span><small>{t['email']}</small><b><a href="mailto:{esc(EMAIL)}">{esc(EMAIL)}</a></b></span></li>
        <li><span class="ic"><svg><use href="#i-pin"/></svg></span><span><small>{t['addr']}</small><b>{esc(tr(C['contact'], 'address', lang))}</b><br><a class="more" href="{esc(MAP)}" target="_blank" rel="noopener">{t['map']} {ARROW}</a></span></li>
      </ul>
    </div>
    <form class="offer" method="post" data-endpoint="{FORM_ENDPOINT}" data-msg-captcha="{t['m_captcha']}" data-msg-sending="{t['m_sending']}" data-msg-ok="{t['m_ok']}" data-msg-error="{m_err}">
      <input type="hidden" name="site" value="landresource.md">
      <input type="hidden" name="lang" value="{lang}">
      <div class="trap" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
      <div class="two">
        <label>{t['f_name']}<input name="name" required autocomplete="name"></label>
        <label>{t['f_phone']}<input name="phone" type="tel" required autocomplete="tel" placeholder="+373"></label>
      </div>
      <div class="two">
        <label>Email<input name="email" type="email" autocomplete="email"></label>
        <label>{t['f_prod']}<select name="product">{opts}</select></label>
      </div>
      <label>{t['f_msg']}<textarea name="message" placeholder="{t['f_ph']}"></textarea></label>
      <div class="cf-turnstile" data-sitekey="{TURNSTILE_SITEKEY}" data-theme="light" data-language="{lang}" data-size="flexible"></div>
      <button class="btn btn-primary" type="submit">{t['f_send']} {ARROW}</button>
      <p class="form-status" role="status" hidden></p>
      <span class="note">{t['f_note']}</span>
    </form>
  </div>
</section>

</main>

''' + footer(t) + f'''
<script src="{b}js/site.js" defer></script>
<script src="{b}js/form.js" defer></script>
<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>
</body>
</html>
'''


def cookies(t):
    lang = t['lang']
    title = tr(C['cookies'], 'title', lang)
    parts = []
    for s in C['cookies'].get('sections', []):
        if not tr(s, 'text', lang):
            continue
        heading = tr(s, 'heading', lang)
        parts.append((f'    <h2>{esc(heading)}</h2>\n' if heading else '') + f'    <p>{rich(tr(s, "text", lang))}</p>')
    body = '\n'.join(parts)
    path = ('' if lang == 'ro' else 'ru/') + 'cookies.html'
    return head(t, title + ' – Land Resource', tr(C['seo'], 'description', lang), path) + header(t, './') + f'''
<main id="top" class="page">
  <div class="wrap">
    <span class="eyebrow">Land Resource</span>
    <h1>{esc(title)}</h1>
{body}
    <p style="margin-top:32px"><a href="./">{t['back']}</a></p>
  </div>
</main>

''' + footer(t, './') + f'''
<script src="{t['base']}js/site.js" defer></script>
</body>
</html>
'''


def stub(target):
    return f'''<!doctype html>
<html lang="ro">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url={target}">
<link rel="canonical" href="{target}">
<title>Land Resource</title>
</head>
<body><a href="{target}">Land Resource</a></body>
</html>
'''


PAGES = {
    'index.html': home(T['ro']), 'ru/index.html': home(T['ru']),
    'cookies.html': cookies(T['ro']), 'ru/cookies.html': cookies(T['ru']),
    # addresses of the old site, kept so old links and search results still land somewhere
    'contact.html': stub('./#contact'), 'coockie.html': stub('cookies.html'),
}
for name, text in PAGES.items():
    target = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    with open(target, 'w', encoding='utf-8') as f:
        f.write(text)
    print(name, len(text))
