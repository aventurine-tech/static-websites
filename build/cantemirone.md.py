# -*- coding: utf-8 -*-
"""Builds cantemirone.md (RO) and cantemirone.md/ru/ (RU), the site of Cantemir One.

Run from anywhere:  python3 build/cantemirone.md.py
Contact details, search texts, the list of free spaces and the photos are content,
kept in content/cantemirone.md/*.json. The other texts are below, RO and RU side by side.
The pages are written again by a GitHub workflow whenever the content or this script
changes; do not edit the two HTML files by hand.
"""
import io
import json
import os
import re
import sys
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'cantemirone.md'
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, SITE)
CONTENT = os.path.join(ROOT, 'content', SITE)
DOMAIN = 'https://%s/' % SITE
ENDPOINT = 'https://aventurine.tech/static-forms/'
SITEKEY = '0x4AAAAAAGeHM0noiBVOKX2n'
LAT, LON = 47.01628, 28.85373
NOINDEX = True  # the tag is taken out by nginx on the real domain; keep its spelling
VERSION = '20'


def content(name):
    with io.open(os.path.join(CONTENT, name + '.json'), encoding='utf-8') as fh:
        return json.load(fh)


def clean(value):
    return escape((value or '').strip(), quote=True)


CONTACT = content('contact')
SEO = content('seo')
SPACES = [i for i in content('spaces').get('items') or [] if (i.get('name_ro') or '').strip()]
GALLERY = content('gallery')
PHOTOS = [i for i in GALLERY.get('items') or [] if (i.get('image') or '').strip()]
PHONE_SHOW = clean(CONTACT.get('phone'))
_digits = re.sub(r'\D', '', CONTACT.get('phone') or '')
PHONE_TEL = ('+' + _digits if (CONTACT.get('phone') or '').strip().startswith('+') else '+373' + _digits.lstrip('0')) if _digits else ''
EMAIL = clean(CONTACT.get('email'))

ICONS = {
    'arrow': '<path d="M4 12h16M14 6l6 6-6 6"/>',
    'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="1"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5"/>',
    'pin': '<path d="M12 21s7-6.1 7-11.5A7 7 0 0 0 5 9.5C5 14.900 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3.5 2"/>',
    'star': '<path d="M12 3.5l2.6 5.400 5.900.800-4.300 4.100 1.050 5.850L12 16.900 6.750 19.650 7.800 13.800 3.500 9.700l5.900-.800z"/>',
    'car': '<path d="M5 16V11l2-5h10l2 5v5M3.5 16h17v3h-17zM7 19v1.500M17 19v1.500M5.500 11h13"/>',
    'shield': '<path d="M12 3l8 3v6c0 4.5-3.200 8-8 9.5C7.200 20 4 16.500 4 12V6l8-3z"/><path d="M8.800 12.200l2.300 2.300 4.200-4.500"/>',
    'cog': '<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/><path d="M4 12h16" stroke-dasharray="1 3"/>',
    'eye': '<path d="M4 21V8l8-5 8 5v13M9 21v-6h6v6M9 10h.01M15 10h.01M12 10h.01"/>',
    'plan': '<rect x="3.500" y="3.500" width="17" height="17"/><path d="M3.500 10h7V3.500M13.500 20.500V14h7M10.500 14v3"/>',
}

T = {
    'ro': {
        'nav': [('despre', 'Clădirea'), ('avantaje', 'Avantaje'), ('spatii', 'Spații de închiriat'), ('locatie', 'Locație')],
        'nav_contact': 'Contacte',
        'other': ('RU', 'ru/', 'Русский'),
        'menu': 'Meniu', 'skip': 'Sari la conținut',
        'tag': 'Chișinău',
        'eye': 'Centru de afaceri clasa A · Chișinău',
        'h1': 'Locul unde <em>afacerile mari</em> se simt acasă',
        'hero_p': 'Cantemir One: birouri de clasă A pe bd. Dimitrie Cantemir 1/1, la câteva minute de centrul Chișinăului.',
        'b_offer': 'Solicită o ofertă', 'b_visit': 'Programează o vizionare', 'b_spaces': 'Spații de închiriat',
        'facts': [('Clasa A', 'categoria clădirii'), ('5 535 m²', 'suprafață totală'), ('2010', 'anul dării în exploatare'), ('Heliport', 'pe acoperișul clădirii')],
        'ab_eye': 'Clădirea',
        'ab_h': 'Un reper al Chișinăului de afaceri',
        'ab_p': ['Cantemir One este una dintre cele mai cunoscute clădiri de birouri din capitală. Fațada din sticlă, vizibilă de pe bulevardul Dimitrie Cantemir, este o adresă pe care partenerii și clienții dumneavoastră o găsesc fără explicații.',
                 'Dată în exploatare în 2010, clădirea are peste 5 500 m² de spații administrative, pe un teren propriu de 16 ari, cu parcare. Oferă birouri de clasă A pentru companii care au nevoie de un sediu reprezentativ: de la birouri compacte până la suprafețe întinse pe un etaj întreg.'],
        'cap': ('Cantemir One', 'bd. Dimitrie Cantemir 1/1'),
        'adv_eye': 'Avantaje',
        'adv_h': 'Tot ce are nevoie un sediu de companie',
        'adv_p': 'Clădirea, amplasarea și serviciile sunt gândite pentru ca echipa dumneavoastră să lucreze fără griji.',
        'adv': [('pin', 'Amplasare strategică', 'Centrul orașului, Gara Feroviară și drumul spre aeroport sunt la câteva minute de birou.'),
                ('star', 'Birouri de clasă A', 'Spații luminoase, cu geamuri panoramice și finisaje de calitate, potrivite pentru un sediu reprezentativ.'),
                ('car', 'Parcare', 'Parcare proprie pe teritoriul clădirii, pentru chiriași și vizitatorii acestora.'),
                ('shield', 'Pază și acces controlat', 'Pază permanentă, supraveghere video și recepție la intrarea în clădire.'),
                ('cog', 'Infrastructură tehnică', 'Lifturi, climatizare și ventilare, conexiuni de internet prin fibră optică.'),
                ('plan', 'Spații flexibile', 'Suprafețe care pot fi împărțite și amenajate după structura echipei dumneavoastră.')],
        'gal_eye': 'Galerie', 'gal_h': 'Clădirea în imagini', 'gal_alt': 'Cantemir One, vizualizare 3D', 'mode': 'Zi / noapte', 'lb': ('Închide', 'Imaginea anterioară', 'Imaginea următoare'),
        'sp_eye': 'Spații de închiriat',
        'sp_h': 'Birouri disponibile',
        'sp_p': 'Spuneți-ne de ce suprafață aveți nevoie și vă prezentăm spațiile libere în acest moment, cu plan și condiții de închiriere.',
        'sp_cols': ('Etaj', 'Suprafață', 'Preț'), 'sp_ask': 'Cere detalii', 'sp_on_request': 'la cerere',
        'sp_msg': 'Mă interesează spațiul: %s',
        'steps': [('Cerere', 'Ne scrieți sau ne sunați și ne spuneți suprafața dorită și termenul de mutare.'),
                  ('Vizionare', 'Vă arătăm spațiile potrivite la o oră convenabilă pentru dumneavoastră.'),
                  ('Contract', 'Stabilim condițiile, semnăm contractul și vă predăm spațiul.')],
        'sp_after': 'Căutați un sediu pentru companie? Răspundem în aceeași zi lucrătoare.',
        'loc_eye': 'Locație',
        'loc_h': 'Aproape de tot ce contează',
        'loc_p': 'Clădirea se află la intrarea în centrul orașului, pe una dintre arterele principale ale Chișinăului.',
        'near': [('Centrul comercial Atrium', '3 min pe jos'), ('Stație de transport public „Hotel Cosmos”', '4 min pe jos'), ('Bd. Ștefan cel Mare și Sfânt', '5 min cu mașina'), ('Gara Feroviară', '5 min cu mașina'), ('Aeroportul Internațional Chișinău', 'circa 20 min')],
        'b_route': 'Deschide traseul', 'map_title': 'Harta: Cantemir One',
        'con_eye': 'Contacte',
        'con_h': 'Solicitați o ofertă sau o vizionare',
        'con_p': 'Lăsați datele de contact și vă sunăm pentru a stabili detaliile.',
        'l_phone': 'Telefon', 'l_email': 'Email', 'l_addr': 'Adresă', 'l_hours': 'Program',
        'form_h': 'Cerere de ofertă',
        'f_name': 'Nume', 'f_company': 'Companie', 'f_phone': 'Telefon', 'f_email': 'Email', 'f_area': 'Suprafață dorită', 'f_msg': 'Mesaj',
        'areas': ['Nu știu încă', 'până la 50 m²', '50–150 m²', '150–500 m²', 'peste 500 m²'],
        'f_send': 'Trimite cererea',
        'm_captcha': 'Bifați verificarea „Nu sunt robot” și trimiteți din nou.',
        'm_sending': 'Se trimite…',
        'm_ok': 'Vă mulțumim! Am primit cererea și revenim în cel mai scurt timp.',
        'm_error': 'Cererea nu a putut fi trimisă. Vă rugăm să încercați din nou puțin mai târziu.',
        'foot_p': 'Locul unde afacerile mari se simt acasă.',
        'slogan': 'Locul unde <em>afacerile mari</em> se simt acasă',
        'copy': 'Cantemir One. Toate drepturile rezervate.',
        'call': 'Sună',
    },
    'ru': {
        'nav': [('despre', 'Здание'), ('avantaje', 'Преимущества'), ('spatii', 'Аренда офисов'), ('locatie', 'Расположение')],
        'nav_contact': 'Контакты',
        'other': ('RO', '../', 'Română'),
        'menu': 'Меню', 'skip': 'Перейти к содержанию',
        'tag': 'Кишинёв',
        'eye': 'Бизнес-центр класса A · Кишинёв',
        'h1': 'Место, где <em>большой бизнес</em> чувствует себя как дома',
        'hero_p': 'Cantemir One: офисы класса A на бул. Димитрие Кантемир 1/1, в нескольких минутах от центра Кишинёва.',
        'b_offer': 'Запросить предложение', 'b_visit': 'Записаться на просмотр', 'b_spaces': 'Аренда офисов',
        'facts': [('Класс A', 'категория здания'), ('5 535 м²', 'общая площадь'), ('2010', 'год ввода в эксплуатацию'), ('Вертолётная площадка', 'на крыше здания')],
        'ab_eye': 'Здание',
        'ab_h': 'Ориентир делового Кишинёва',
        'ab_p': ['Cantemir One — одно из самых узнаваемых офисных зданий столицы. Стеклянный фасад, заметный с бульвара Димитрие Кантемир, — это адрес, который ваши партнёры и клиенты находят без объяснений.',
                 'Здание введено в эксплуатацию в 2010 году: более 5 500 м² административных площадей на собственном участке в 16 соток, с парковкой. Здесь расположены офисы класса A для компаний, которым нужен представительный офис: от компактных кабинетов до площадей на целый этаж.'],
        'cap': ('Cantemir One', 'бул. Димитрие Кантемир 1/1'),
        'adv_eye': 'Преимущества',
        'adv_h': 'Всё, что нужно офису компании',
        'adv_p': 'Здание, расположение и сервис продуманы так, чтобы ваша команда работала без забот.',
        'adv': [('pin', 'Стратегическое расположение', 'Центр города, железнодорожный вокзал и дорога в аэропорт находятся в нескольких минутах от офиса.'),
                ('star', 'Офисы класса A', 'Светлые помещения с панорамным остеклением и качественной отделкой — для представительного офиса.'),
                ('car', 'Парковка', 'Собственная парковка на территории здания для арендаторов и их посетителей.'),
                ('shield', 'Охрана и контроль доступа', 'Круглосуточная охрана, видеонаблюдение и ресепшн на входе в здание.'),
                ('cog', 'Техническая инфраструктура', 'Лифты, кондиционирование и вентиляция, оптоволоконный интернет.'),
                ('plan', 'Гибкие площади', 'Помещения можно разделить и обустроить под структуру вашей команды.')],
        'gal_eye': 'Галерея', 'gal_h': 'Здание в изображениях', 'gal_alt': 'Cantemir One, 3D-визуализация', 'mode': 'День / ночь', 'lb': ('Закрыть', 'Предыдущее изображение', 'Следующее изображение'),
        'sp_eye': 'Аренда офисов',
        'sp_h': 'Свободные офисы',
        'sp_p': 'Сообщите, какая площадь вам нужна, и мы покажем свободные сейчас помещения с планом и условиями аренды.',
        'sp_cols': ('Этаж', 'Площадь', 'Цена'), 'sp_ask': 'Узнать подробнее', 'sp_on_request': 'по запросу',
        'sp_msg': 'Меня интересует помещение: %s',
        'steps': [('Заявка', 'Напишите или позвоните нам и сообщите нужную площадь и срок переезда.'),
                  ('Просмотр', 'Покажем подходящие помещения в удобное для вас время.'),
                  ('Договор', 'Согласуем условия, подпишем договор и передадим помещение.')],
        'sp_after': 'Ищете офис для компании? Отвечаем в тот же рабочий день.',
        'loc_eye': 'Расположение',
        'loc_h': 'Рядом со всем важным',
        'loc_p': 'Здание находится на въезде в центр города, на одной из главных магистралей Кишинёва.',
        'near': [('Торговый центр Atrium', '3 мин пешком'), ('Остановка транспорта «Hotel Cosmos»', '4 мин пешком'), ('Бул. Штефан чел Маре ши Сфынт', '5 мин на машине'), ('Железнодорожный вокзал', '5 мин на машине'), ('Международный аэропорт Кишинёва', 'около 20 мин')],
        'b_route': 'Проложить маршрут', 'map_title': 'Карта: Cantemir One',
        'con_eye': 'Контакты',
        'con_h': 'Запросите предложение или просмотр',
        'con_p': 'Оставьте контактные данные, и мы перезвоним, чтобы обсудить детали.',
        'l_phone': 'Телефон', 'l_email': 'Email', 'l_addr': 'Адрес', 'l_hours': 'График',
        'form_h': 'Запрос предложения',
        'f_name': 'Имя', 'f_company': 'Компания', 'f_phone': 'Телефон', 'f_email': 'Email', 'f_area': 'Нужная площадь', 'f_msg': 'Сообщение',
        'areas': ['Пока не знаю', 'до 50 м²', '50–150 м²', '150–500 м²', 'более 500 м²'],
        'f_send': 'Отправить запрос',
        'm_captcha': 'Отметьте проверку «Я не робот» и отправьте ещё раз.',
        'm_sending': 'Отправляем…',
        'm_ok': 'Спасибо! Мы получили запрос и свяжемся с вами в ближайшее время.',
        'm_error': 'Не удалось отправить запрос. Пожалуйста, попробуйте ещё раз чуть позже.',
        'foot_p': 'Место, где большой бизнес чувствует себя как дома.',
        'slogan': 'Место, где <em>большой бизнес</em> чувствует себя как дома',
        'copy': 'Cantemir One. Все права защищены.',
        'call': 'Позвонить',
    },
}
# What the office reads in the email for each choice of the select (always Romanian).
AREA_VALUES = ['Nu știu încă', 'până la 50 m²', '50–150 m²', '150–500 m²', 'peste 500 m²']


def ic(name, cls=''):
    return '<svg%s viewBox="0 0 24 24" aria-hidden="true"><use href="#i-%s"/></svg>' % (' class="%s"' % cls if cls else '', name)


def hero_art(base):
    """A photo if one is set in the content, else the 3D model over its still picture."""
    src = (GALLERY.get('hero') or '').strip()
    if src:
        return '<img class="photo" src="%s%s" alt="Cantemir One" width="1600" height="900">' % (base, clean(src))
    return ('<picture><source data-dn media="(max-width:720px)" srcset="%simg/3d-hero-phone.jpg?v=%s"><img data-dn class="photo" src="%simg/3d-hero.jpg?v=%s" alt="Cantemir One" width="1600" height="900"></picture><script>dn()</script>'
            '<canvas id="b3d" aria-hidden="true"></canvas>') % (base, VERSION, base, VERSION)


def about_art(base):
    src = (GALLERY.get('about') or '').strip() or 'img/3d-front.jpg?v=' + VERSION
    return '<img data-dn src="%s%s" alt="Cantemir One" width="800" height="1000" loading="lazy"><script>dn()</script>' % (base, clean(src))


def page(lang):
    t = dict(T[lang])
    t['title'] = clean(SEO['title_' + lang]) or clean(SEO['title_ro'])
    t['desc'] = clean(SEO['description_' + lang]) or clean(SEO['description_ro'])
    t['addr'] = clean(CONTACT.get('address_' + lang)) or clean(CONTACT.get('address_ro'))
    t['hours'] = clean(CONTACT.get('hours_' + lang)) or clean(CONTACT.get('hours_ro'))
    pick = lambda item, key: clean(item.get(key + '_' + lang)) or clean(item.get(key + '_ro'))
    base = '' if lang == 'ro' else '../'
    url = DOMAIN + ('' if lang == 'ro' else 'ru/')
    o = []
    a = o.append
    a('<!doctype html>\n<html lang="%s">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">' % lang)
    a('<title>%s</title>\n<meta name="description" content="%s">' % (t['title'], t['desc']))
    if NOINDEX:
        a('<meta name="robots" content="noindex, nofollow">')
    a('<link rel="canonical" href="%s">' % url)
    a('<link rel="alternate" hreflang="ro" href="%s">\n<link rel="alternate" hreflang="ru" href="%sru/">\n<link rel="alternate" hreflang="x-default" href="%s">' % (DOMAIN, DOMAIN, DOMAIN))
    a('<meta property="og:type" content="website">\n<meta property="og:title" content="%s">\n<meta property="og:description" content="%s">\n<meta property="og:url" content="%s">\n<meta property="og:image" content="%simg/og.jpg">\n<meta property="og:locale" content="%s">' % (t['title'], t['desc'], url, DOMAIN, 'ro_RO' if lang == 'ro' else 'ru_RU'))
    a('<meta name="theme-color" content="#0b1016">\n<link rel="icon" type="image/svg+xml" href="%simg/favicon.svg">' % base)
    a('<link rel="preload" href="%sfonts/onest-%s-wght-normal.woff2" as="font" type="font/woff2" crossorigin>' % (base, 'latin' if lang == 'ro' else 'cyrillic'))
    a("<script>(function(){var d=new Date(),m=/[?&]mode=(day|night)/.exec(location.search)||/^(day|night)$/.exec(function(){try{return sessionStorage.getItem('mode')||''}catch(e){return ''}}()),n=Math.floor((d-Date.UTC(d.getUTCFullYear(),0,0))/864e5),k=Math.PI/180,de=-23.44*k*Math.cos(2*Math.PI*(n+10)/365),f=47.01*k,h=Math.acos((Math.sin(-.833*k)-Math.sin(f)*Math.sin(de))/(Math.cos(f)*Math.cos(de)))/k/15,u=d.getUTCHours()+d.getUTCMinutes()/60,noon=12-28.86/15,day=m?m[1]=='day':u>noon-h&&u<noon+h;if(day)document.documentElement.className='day';window.dn=function(){if(!day)return;var e=document.querySelectorAll('[data-dn]');for(var i=0;i<e.length;i++){var o=e[i];o.removeAttribute('data-dn');['src','srcset','href'].forEach(function(a){var v=o.getAttribute(a);if(v)o.setAttribute(a,v.replace('img/3d-','img/day/3d-'))})}}})()</script>")
    a('<link rel="stylesheet" href="%scss/site.css?v=%s">' % (base, VERSION))
    ld = {'@context': 'https://schema.org', '@type': 'Place', 'name': 'Cantemir One', 'url': DOMAIN,
          'address': {'@type': 'PostalAddress', 'streetAddress': 'bd. Dimitrie Cantemir 1/1', 'addressLocality': 'Chișinău', 'postalCode': 'MD-2001', 'addressCountry': 'MD'},
          'geo': {'@type': 'GeoCoordinates', 'latitude': LAT, 'longitude': LON}}
    if PHONE_TEL:
        ld['telephone'] = PHONE_TEL
    a('<script type="application/ld+json">%s</script>' % json.dumps(ld, ensure_ascii=False).replace('</', '<\\/'))
    a('</head>\n<body>')
    a('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>%s</defs></svg>' % ''.join('<symbol id="i-%s" viewBox="0 0 24 24">%s</symbol>' % (k, re.sub(r'(\.\d*?)0+(?=\D)', lambda m: m.group(1) if m.group(1) != '.' else '', v)) for k, v in sorted(ICONS.items())))
    a('<a class="skip" href="#main">%s</a>' % t['skip'])

    logo = '<a class="logo" href="./" aria-label="Cantemir One"><svg class="mark" viewBox="0 0 74 74" aria-hidden="true"><path class="c" pathLength="100" d="M62 14A33 33 0 1 0 62 60"/><circle class="o" cx="43" cy="37" r="15"/></svg><span class="name">Cantemir One<small>Business Center</small></span></a>'
    a('<header class="header"><div class="wrap in">%s<nav class="nav" id="nav">%s<a href="#contact">%s</a></nav>' % (logo, ''.join('<a href="#%s">%s</a>' % n for n in t['nav']), t['nav_contact']))
    a('<button class="mode" type="button" aria-label="%s" title="%s"><svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.6M12 18.9v2.6M2.5 12h2.6M18.9 12h2.6M5.3 5.3l1.8 1.8M16.9 16.9l1.8 1.8M5.3 18.7l1.8-1.8M16.9 7.1l1.8-1.8"/></svg><svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.2A8.3 8.3 0 0 1 9.8 4 8.3 8.3 0 1 0 20 14.2z"/></svg></button>' % (t['mode'], t['mode']))
    a('<a class="lang" href="%s" hreflang="%s" lang="%s" title="%s">%s</a>' % (t['other'][1], t['other'][0].lower(), t['other'][0].lower(), t['other'][2], t['other'][0]))
    a('<a class="btn btn-gold btn-sm hcta" href="#contact">%s</a>' % t['b_offer'])
    a('<button class="burger" type="button" aria-label="%s" aria-expanded="false" aria-controls="nav"><span></span><span></span></button></div></header>' % t['menu'])

    a('<main id="main">')
    a('<section class="hero" id="intro">%s<div class="shade"></div><div class="wrap"><span class="eyebrow light">%s</span><h1>%s</h1><p class="lead">%s</p>' % (hero_art(base), t['eye'], t['h1'], t['hero_p']))
    a('<div class="btns"><a class="btn btn-gold" href="#contact">%s %s</a><a class="btn btn-line" href="#spatii">%s</a></div>' % (t['b_offer'], ic('arrow'), t['b_spaces']))
    a('<ul class="facts">%s</ul></div></section>' % ''.join('<li><b>%s</b><span>%s</span></li>' % f for f in t['facts']))

    a('<section class="about" id="despre"><div class="wrap grid"><div class="plate">%s<p class="cap"><small>%s</small>%s</p></div>' % (about_art(base), t['cap'][1], t['cap'][0]))
    a('<div class="text"><span class="eyebrow">%s</span><h2>%s</h2><div class="lead" style="color:inherit">%s</div><a class="btn btn-dark" href="#contact">%s %s</a></div></div></section>' % (
        t['ab_eye'], t['ab_h'], ''.join('<p>%s</p>' % p for p in t['ab_p']), t['b_visit'], ic('arrow')))

    a('<section class="paper" id="avantaje"><div class="wrap"><div class="head"><span class="eyebrow">%s</span><h2>%s</h2><p class="lead">%s</p></div><div class="adv">%s</div></div></section>' % (
        t['adv_eye'], t['adv_h'], t['adv_p'], ''.join('<article>%s<h3>%s</h3><p>%s</p></article>' % (ic(k, 'ic'), h, p) for k, h, p in t['adv'])))

    if PHOTOS:
        a('<section id="galerie"><div class="wrap"><div class="head"><span class="eyebrow">%s</span><h2>%s</h2></div><div class="gal" data-close="%s" data-prev="%s" data-next="%s">%s</div><script>dn()</script></div></section>' % (
            t['gal_eye'], t['gal_h'], t['lb'][0], t['lb'][1], t['lb'][2], ''.join('<a data-dn href="%s%s?v=%s"><img data-dn src="%s%s?v=%s" alt="%s" loading="lazy"></a>' % (base, clean(i['image']), VERSION, base, clean(i['image']), VERSION, pick(i, 'alt') or t['gal_alt']) for i in PHOTOS)))

    a('<section class="spaces" id="spatii"><div class="wrap"><div class="head"><span class="eyebrow light">%s</span><h2>%s</h2><p class="lead">%s</p></div>' % (t['sp_eye'], t['sp_h'], t['sp_p']))
    if SPACES:
        a('<ul class="rows">')
        for i in SPACES:
            name = pick(i, 'name')
            note = pick(i, 'note')
            a('<li><h3>%s</h3><div><small>%s</small><b>%s</b></div><div><small>%s</small><b>%s</b></div><div><small>%s</small><b>%s</b></div><a class="btn btn-line btn-sm" href="#contact" data-space="%s">%s</a>%s</li>' % (
                name, t['sp_cols'][0], clean(i.get('floor')) or '–', t['sp_cols'][1], clean(i.get('area')) or '–', t['sp_cols'][2], pick(i, 'price') or t['sp_on_request'],
                t['sp_msg'] % name, t['sp_ask'], '<p class="note">%s</p>' % note if note else ''))
        a('</ul>')
    else:
        a('<ol class="steps">%s</ol>' % ''.join('<li><span class="n">%02d</span><h3>%s</h3><p>%s</p></li>' % (n + 1, h, p) for n, (h, p) in enumerate(t['steps'])))
    a('<div class="after"><p>%s</p><a class="btn btn-gold" href="#contact">%s %s</a></div></div></section>' % (t['sp_after'], t['b_offer'], ic('arrow')))

    bbox = '%.4f%%2C%.4f%%2C%.4f%%2C%.4f' % (LON - .006, LAT - .003, LON + .006, LAT + .003)
    a('<section class="loc" id="locatie"><div class="wrap grid"><div><span class="eyebrow">%s</span><h2>%s</h2><p class="lead">%s</p><ul class="near">%s</ul>' % (
        t['loc_eye'], t['loc_h'], t['loc_p'], ''.join('<li>%s <span>%s</span></li>' % n for n in t['near'])))
    a('<a class="btn btn-dark" href="https://www.google.com/maps/dir/?api=1&amp;destination=%s,%s" target="_blank" rel="noopener">%s %s</a></div>' % (LAT, LON, t['b_route'], ic('arrow')))
    a('<div class="map"><iframe title="%s" loading="lazy" src="https://www.openstreetmap.org/export/embed.html?bbox=%s&amp;layer=mapnik&amp;marker=%s%%2C%s"></iframe></div></div></section>' % (t['map_title'], bbox, LAT, LON))

    a('<section class="contact" id="contact"><div class="wrap grid"><div><span class="eyebrow light">%s</span><h2>%s</h2><p class="lead">%s</p><ul class="info">' % (t['con_eye'], t['con_h'], t['con_p']))
    if PHONE_TEL:
        a('<li>%s<span><small>%s</small><a href="tel:%s">%s</a></span></li>' % (ic('phone', 'ic'), t['l_phone'], PHONE_TEL, PHONE_SHOW))
    if EMAIL:
        a('<li>%s<span><small>%s</small><a href="mailto:%s">%s</a></span></li>' % (ic('mail', 'ic'), t['l_email'], EMAIL, EMAIL))
    a('<li>%s<span><small>%s</small><b>%s</b></span></li>' % (ic('pin', 'ic'), t['l_addr'], t['addr']))
    if t['hours']:
        a('<li>%s<span><small>%s</small><b>%s</b></span></li>' % (ic('clock', 'ic'), t['l_hours'], t['hours']))
    a('</ul></div>')
    a('<form class="offer" method="post" data-endpoint="%s" data-msg-captcha="%s" data-msg-sending="%s" data-msg-ok="%s" data-msg-error="%s">' % (ENDPOINT, t['m_captcha'], t['m_sending'], t['m_ok'], t['m_error']))
    a('<h3>%s</h3><input type="hidden" name="site" value="%s"><input type="hidden" name="lang" value="%s">' % (t['form_h'], SITE, lang))
    a('<div class="trap" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>')
    a('<div class="two"><label>%s<input name="name" required maxlength="160" autocomplete="name"></label><label>%s<input name="company" maxlength="160" autocomplete="organization"></label></div>' % (t['f_name'], t['f_company']))
    a('<div class="two"><label>%s<input name="phone" type="tel" required maxlength="40" autocomplete="tel" placeholder="+373"></label><label>%s<input name="email" type="email" maxlength="200" autocomplete="email"></label></div>' % (t['f_phone'], t['f_email']))
    a('<label>%s<select name="product">%s</select></label>' % (t['f_area'], ''.join('<option value="%s">%s</option>' % (v, s) for v, s in zip(AREA_VALUES, t['areas']))))
    a('<label>%s<textarea name="message" maxlength="5000"></textarea></label>' % t['f_msg'])
    a('<div class="cf-turnstile" data-sitekey="%s" data-theme="light" data-language="%s" data-size="flexible" data-appearance="always"></div>' % (SITEKEY, lang))
    a('<button class="btn btn-gold" type="submit">%s %s</button><p class="form-status" role="status" hidden></p></form></div></section>' % (t['f_send'], ic('arrow')))
    a('</main>')

    fc = ''.join(x for x in ['<a href="tel:%s">%s</a>' % (PHONE_TEL, PHONE_SHOW) if PHONE_TEL else '', '<a href="mailto:%s">%s</a>' % (EMAIL, EMAIL) if EMAIL else '', '<span>%s</span>' % t['addr']])
    a('<footer class="footer"><div class="wrap in"><div>%s<p>%s</p></div><nav>%s<a href="#contact">%s</a></nav><div class="fc">%s</div></div><div class="wrap copy">© 2026 %s</div></footer>' % (
        logo, t['foot_p'], ''.join('<a href="#%s">%s</a>' % n for n in t['nav']), t['nav_contact'], fc, t['copy']))
    call = '<a class="btn btn-line" href="tel:%s">%s %s</a>' % (PHONE_TEL, ic('phone'), t['call']) if PHONE_TEL else ''
    a('<div class="mbar">%s<a class="btn btn-gold" href="#contact">%s</a></div>' % (call, t['b_offer']))
    a('<script src="%sjs/site.js?v=%s" defer></script>\n<script src="%sjs/form.js?v=%s" defer></script>\n<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>%s\n</body>\n</html>\n' % (base, VERSION, base, VERSION, '' if (GALLERY.get('hero') or '').strip() else '\n<script type="module" src="%sjs/building.js?v=%s"></script>' % (base, VERSION)))
    return '\n'.join(o)


for lang, rel in (('ro', 'index.html'), ('ru', 'ru/index.html')):
    path = os.path.join(OUT, rel)
    if not os.path.isdir(os.path.dirname(path)):
        os.makedirs(os.path.dirname(path))
    with io.open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(page(lang))
    print('wrote', path)
