# -*- coding: utf-8 -*-
"""Builds ernocom.md (RO) and ernocom.md/ru/ (RU).

Run from anywhere:  python3 build/ernocom.md.py
The contact details, the questions, the list of laws and the search texts are content,
kept in content/ernocom.md/*.json and edited in Pages CMS (.pages.yml). The other texts
are below, RO and RU side by side. The pages are written again by a GitHub workflow
whenever the content or this script changes; do not edit the two HTML files by hand.
"""
import io
import json
import os
import re
import sys
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'ernocom.md')
CONTENT = os.path.join(ROOT, 'content', 'ernocom.md')


def content(name):
    with io.open(os.path.join(CONTENT, name + '.json'), encoding='utf-8') as fh:
        return json.load(fh)


def clean(value):
    """Text typed in the editor, safe to put into the page."""
    return escape((value or '').strip(), quote=True)


CONTACT = content('contact')
SEO = content('seo')
FAQ = [i for i in content('faq').get('items') or [] if (i.get('q_ro') or '').strip()]
LAWS = [i for i in content('laws').get('items') or [] if (i.get('title_ro') or '').strip()]
ENDPOINT = 'https://aventurine.tech/static-forms/'
SITEKEY = '0x4AAAAAAGeHM0noiBVOKX2n'
DOMAIN = 'https://ernocom.md/'
PHONE_SHOW = clean(CONTACT['phone'])
_digits = re.sub(r'\D', '', CONTACT['phone'])
# a local number (068 767 579) is dialled as +373 68 767 579
PHONE_TEL = '+' + _digits if CONTACT['phone'].strip().startswith('+') else '+373' + _digits.lstrip('0')
EMAIL = clean(CONTACT['email'])
NOINDEX = True  # the tag is taken out by nginx on the real domain; keep its spelling

ICONS = {
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'arrow': '<path d="M5 12h14M13 6l6 6-6 6"/>',
    'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3.5 7l8.5 6 8.5-6"/>',
    'pin': '<path d="M12 21s7-6.1 7-11.5A7 7 0 0 0 5 9.500c0 5.400 7 11.500 7 11.500z"/><circle cx="12" cy="9.500" r="2.500"/>',
    'doc': '<path d="M7 3h7l5 5v11a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z"/><path d="M14 3v5h5M9 13h6M9 17h4"/>',
    'route': '<circle cx="6" cy="18" r="2.500"/><circle cx="18" cy="6" r="2.500"/><path d="M8.500 18H15a3.500 3.500 0 0 0 0-7H9a3.500 3.500 0 0 1 0-7h6.500"/>',
    'users': '<circle cx="9" cy="8" r="3.500"/><path d="M2.500 20a6.500 6.500 0 0 1 13 0M16 4.700a3.500 3.500 0 0 1 0 6.600M18 14.200a6.500 6.500 0 0 1 3.500 5.800"/>',
    'shield': '<path d="M12 3l8 3v6c0 4.500-3.200 8-8 9.500C7.200 20 4 16.500 4 12V6l8-3z"/><path d="M8.800 12.200l2.300 2.300 4.200-4.500"/>',
    'loop': '<path d="M9 8H7.500a4 4 0 0 0 0 8H10M15 16h1.500a4 4 0 0 0 0-8H14M8.500 12h7"/>',
    'chat': '<path d="M4 6a2.500 2.500 0 0 1 2.500-2.500h11A2.500 2.500 0 0 1 20 6v8a2.500 2.500 0 0 1-2.500 2.500H12l-5 4v-4h-.500A2.500 2.500 0 0 1 4 14V6z"/><path d="M8.500 8.500h7M8.500 12h4.500"/>',
    'target': '<circle cx="12" cy="12" r="8.500"/><circle cx="12" cy="12" r="4.500"/><circle cx="12" cy="12" r=".8"/>',
    'eye': '<path d="M2.500 12S6 5.500 12 5.500 21.500 12 21.500 12 18 18.500 12 18.500 2.500 12 2.500 12z"/><circle cx="12" cy="12" r="3"/>',
    'heart': '<path d="M12 20s-7.500-4.500-7.500-10A4.300 4.300 0 0 1 12 7.300 4.300 4.300 0 0 1 19.500 10c0 5.500-7.500 10-7.500 10z"/>',
    'building': '<path d="M4 21V5a2 2 0 0 1 2-2h7a2 2 0 0 1 2 2v16M15 10h3a2 2 0 0 1 2 2v9M2.500 21h19M8 7.500h3M8 11.500h3M8 15.500h3"/>',
    'home': '<path d="M3.500 11.500L12 4l8.500 7.500M5.500 10v9.500a1 1 0 0 0 1 1h11a1 1 0 0 0 1-1V10M10 20.500v-6h4v6"/>',
    'flame': '<path d="M12 21a6.500 6.500 0 0 1-6.500-6.500c0-2.600 1.500-4.300 3-6 .3 1.700 1.200 2.700 2.200 3C10.200 8 11.500 5 14 3c.2 3 1.700 4.500 3 6.200 1 1.300 1.500 2.800 1.500 5.300A6.500 6.500 0 0 1 12 21z"/>',
    'meter': '<rect x="4" y="5" width="16" height="14" rx="3"/><path d="M8 10h8M8 14h3M12 5V3M8 21v-2M16 21v-2"/>',
    'pipe': '<path d="M3 9h18M3 15h18M7 6v12M17 6v12"/>',
}

T = {
    'ro': {
        'nav': [('clienti', 'Cui ne adresăm'), ('avantaje', 'De ce ernocom'), ('pasi', 'Cum funcționează'), ('despre', 'Despre noi'), ('legislatie', 'Legislație'), ('intrebari', 'Întrebări')],
        'nav_contact': 'Contacte',
        'other': ('RU', 'ru/', 'Русский'),
        'menu': 'Meniu',
        'skip': 'Sari la conținut',
        'eye': 'Furnizor de gaze naturale în Republica Moldova',
        'h1': 'Furnizare gaze naturale, <em>simplu și transparent</em>',
        'hero_p': 'ernocom oferă soluții de furnizare a gazelor naturale pentru consumatori casnici și noncasnici, cu proces clar și suport dedicat.',
        'hero_li': ['Contractare și suport prietenoase, fără birocrație inutilă', 'Informații clare despre pași, acte și termeni', 'Continuitatea alimentării: rețeaua rămâne aceeași, se schimbă doar furnizorul'],
        'b_offer': 'Solicită ofertă',
        'b_switch': 'Schimbă furnizorul',
        'sw_h': 'Ce se schimbă pentru tine',
        'sw': [('pipe', 'Rețeaua de gaze', 'rămâne aceeași'), ('meter', 'Contorul', 'rămâne același'), ('flame', 'Furnizorul', 'ernocom')],
        'sw_note': 'Activitatea este reglementată. Rețeaua de gaze și contorul rămân aceleași; se schimbă doar furnizorul cu care ai contract.',
        'aud_eye': 'Cui ne adresăm',
        'aud_h': 'Soluții pentru companii și pentru gospodării',
        'aud': [
            ('building', 'Noncasnic', 'Pentru companii și profesioniști',
             'Dacă procuri și consumi gaze naturale în alte scopuri decât necesități casnice, te încadrăm ca <b>consumator noncasnic</b>. ernocom îți oferă un proces clar de ofertare și contractare, cu suport pentru documente și trecerea la un nou furnizor.',
             ['Comunicare predictibilă și documente clare', 'Suport în pașii de schimbare a furnizorului', 'Opțiuni de interacțiune rapide (email/telefon)'],
             'Cere ofertă pentru companie', 1),
            ('home', 'Casnic', 'Pentru gospodării',
             'Dacă procuri gaze naturale pentru propriile necesități casnice (fără scop comercial sau profesional), ești <b>consumator casnic</b>. La ernocom, te ajutăm să înțelegi procesul, pașii și documentele, ca totul să fie simplu și fără stres.',
             ['Îndrumare pas cu pas', 'Explicații clare despre facturi și schimbare furnizor', 'Suport la fiecare etapă'],
             'Solicită ofertă', 0),
        ],
        'why_eye': 'De ce ernocom',
        'why_h': 'De ce să alegi ernocom',
        'why_p': 'Într-o piață în care încrederea și claritatea contează, noi punem accent pe informare corectă, suport și un proces ușor de parcurs.',
        'why': [('doc', 'Transparență în comunicare', 'Explicăm simplu pașii, documentele și etapele procesului.'),
                ('route', 'Proces orientat pe client', 'Te ghidăm din primul mesaj până la finalizarea schimbării.'),
                ('users', 'Suport pentru casnici și noncasnici', 'Răspunsuri clare, adaptate tipului de consum.'),
                ('shield', 'Conformitate legislativă', 'Operăm în cadrul legilor și regulamentelor aplicabile pieței gazelor naturale.'),
                ('loop', 'Continuitate și siguranță', 'Schimbarea furnizorului nu înseamnă schimbarea rețelei; alimentarea rămâne prin operatorii de transport/distribuție.'),
                ('chat', 'Contact direct', 'Ai acces rapid la echipa noastră prin email și telefon.')],
        'st_eye': 'Cum funcționează',
        'st_h': 'Cum funcționează furnizarea și schimbarea furnizorului',
        'st_p': 'Schimbarea furnizorului este o procedură reglementată. În majoritatea cazurilor, <b>rețeaua de gaze și contorul rămân aceleași</b>; se schimbă furnizorul cu care ai contractul de furnizare.',
        'st': [('Ne contactezi', 'Trimiți o solicitare la %s sau ne suni.' % EMAIL),
               ('Analizăm necesarul și îți facem o ofertă', 'Pentru casnici: simplu; pentru noncasnici: adaptat consumului.'),
               ('Semnăm contractul', 'Îți explicăm clauzele și pașii următori.'),
               ('Inițiem procedura de schimbare', 'Conform regulamentului privind schimbarea furnizorului.'),
               ('Începerea furnizării', 'Trecerea se face în condiții reglementate, fără complicații inutile.')],
        'st_btn': 'Începe schimbarea furnizorului',
        'note': 'Notă',
        'st_note': 'Durata și pașii exacți pot varia în funcție de situație (contract existent, date de consum, operator).',
        'ab_eye': 'Despre noi',
        'ab_h': 'Despre ernocom',
        'ab_p': 'ernocom este o companie orientată spre client, care își propune să ofere o experiență clară și corectă de furnizare a gazelor naturale pentru consumatori casnici și noncasnici, prin comunicare transparentă și suport prompt.',
        'ab': [('target', 'Misiune', 'Să facem furnizarea gazelor naturale mai ușor de înțeles și mai simplu de gestionat, oferind clienților suport real și informații clare.'),
               ('eye', 'Viziune', 'O piață în care consumatorii pot alege informat furnizorul, iar serviciile se bazează pe transparență, responsabilitate și respectarea regulilor.')],
        'val_h': 'Valori',
        'val': [('Transparență', 'vorbim clar despre proces și documente'),
                ('Responsabilitate', 'respectăm cadrul legal și promisiunile făcute'),
                ('Respect pentru client', 'suport, comunicare și soluții orientate pe nevoie'),
                ('Corectitudine', 'informații complete, fără ambiguități inutile')],
        'law_eye': 'Legislație',
        'law_h': 'Cadrul legislativ (Republica Moldova)',
        'law_p': 'Activitatea de furnizare a gazelor naturale este reglementată. Mai jos sunt actele normative-cheie care stabilesc regulile pieței, drepturile consumatorilor și procedurile de furnizare/schimbare furnizor.',
        'law_note': 'Această secțiune are caracter informativ. Pentru interpretări oficiale se aplică textul actelor normative.',
        'faq_eye': 'Întrebări',
        'faq_h': 'Întrebări frecvente',
        'faq_more': 'Nu ai găsit răspunsul? Scrie-ne și îți răspundem.',
        'con_eye': 'Contacte',
        'con_h': 'Vrei să schimbi furnizorul sau să primești o ofertă?',
        'con_p': 'Lasă-ne un mesaj și revenim cu pașii necesari, explicați clar, pe înțelesul tău.',
        'l_phone': 'Telefon', 'l_email': 'Email', 'l_addr': 'Adresă',
        'form_h': 'Trimite-ne un mesaj',
        'f_name': 'Nume / Denumire companie', 'f_type': 'Tip consumator', 'types': ['Casnic', 'Noncasnic'],
        'f_phone': 'Telefon', 'f_email': 'Email', 'f_town': 'Adresa locului de consum', 'f_msg': 'Mesaj',
        'f_send': 'Trimite mesaj',
        'm_captcha': 'Bifează verificarea „Nu sunt robot” și trimite din nou.',
        'm_sending': 'Se trimite…',
        'm_ok': 'Mulțumim! Am primit mesajul și revenim în cel mai scurt timp.',
        'm_error': 'Mesajul nu a putut fi trimis. Sună-ne la %s sau scrie-ne la %s.' % (PHONE_SHOW, EMAIL),
        'foot_p': 'Furnizare de gaze naturale pentru consumatori casnici și noncasnici.',
        'copy': 'ernocom. Toate drepturile rezervate.',
        'call': 'Sună',
    },
    'ru': {
        'nav': [('clienti', 'Для кого'), ('avantaje', 'Почему ernocom'), ('pasi', 'Как это работает'), ('despre', 'О компании'), ('legislatie', 'Законодательство'), ('intrebari', 'Вопросы')],
        'nav_contact': 'Контакты',
        'other': ('RO', '../', 'Română'),
        'menu': 'Меню',
        'skip': 'Перейти к содержанию',
        'eye': 'Поставщик природного газа в Республике Молдова',
        'h1': 'Поставка природного газа: <em>просто и прозрачно</em>',
        'hero_p': 'ernocom предлагает решения по поставке природного газа для бытовых и небытовых потребителей, с понятным процессом и специализированной поддержкой.',
        'hero_li': ['Дружелюбное заключение договоров и поддержка без лишней бюрократии', 'Чёткая информация об этапах, документах и условиях', 'Непрерывность поставок: сеть остаётся прежней, меняется только поставщик'],
        'b_offer': 'Запросить предложение',
        'b_switch': 'Сменить поставщика',
        'sw_h': 'Что меняется для вас',
        'sw': [('pipe', 'Газовая сеть', 'остаётся прежней'), ('meter', 'Счётчик', 'остаётся прежним'), ('flame', 'Поставщик', 'ernocom')],
        'sw_note': 'Данная деятельность регулируется. Газовая сеть и счётчик остаются прежними; меняется только поставщик, с которым у вас заключён договор.',
        'aud_eye': 'Для кого',
        'aud_h': 'Решения для компаний и для домохозяйств',
        'aud': [
            ('building', 'Небытовой', 'Для компаний и специалистов',
             'Если вы приобретаете и потребляете природный газ в целях, отличных от бытовых нужд, вы относитесь к категории <b>небытовых потребителей</b>. ernocom предлагает вам прозрачный процесс оформления предложений и заключения договоров, с поддержкой в оформлении документов и переходе к новому поставщику.',
             ['Предсказуемая коммуникация и понятные документы', 'Поддержка на этапах смены поставщика', 'Быстрые варианты связи (email/телефон)'],
             'Запросить предложение для компании', 1),
            ('home', 'Бытовой', 'Для домохозяйств',
             'Если вы приобретаете природный газ для собственных бытовых нужд (без коммерческих или профессиональных целей), вы являетесь <b>бытовым потребителем</b>. В ernocom мы поможем вам разобраться в процессе, этапах и документах, чтобы всё было просто и без лишних хлопот.',
             ['Пошаговое руководство', 'Понятные объяснения о счетах и смене поставщика', 'Поддержка на каждом этапе'],
             'Запросить предложение', 0),
        ],
        'why_eye': 'Почему ernocom',
        'why_h': 'Почему выбирают ernocom',
        'why_p': 'На рынке, где важны доверие и ясность, мы делаем акцент на правильном информировании, поддержке и простом процессе.',
        'why': [('doc', 'Прозрачность в коммуникации', 'Мы просто объясняем шаги, документы и этапы процесса.'),
                ('route', 'Клиентоориентированный процесс', 'Мы сопровождаем вас от первого сообщения до завершения смены поставщика.'),
                ('users', 'Поддержка для бытовых и небытовых потребителей', 'Чёткие ответы, адаптированные к вашему типу потребления.'),
                ('shield', 'Соответствие законодательству', 'Мы работаем в рамках законов и нормативных актов рынка природного газа.'),
                ('loop', 'Непрерывность и безопасность', 'Смена поставщика не означает смену сети: газоснабжение продолжается через операторов транспортировки/распределения.'),
                ('chat', 'Прямой контакт', 'Быстрый доступ к нашей команде по email и телефону.')],
        'st_eye': 'Как это работает',
        'st_h': 'Как работает газоснабжение и смена поставщика',
        'st_p': 'Смена поставщика — это регулируемая процедура. В большинстве случаев <b>газовая сеть и счётчик остаются прежними</b>; меняется только поставщик, с которым у вас договор на поставку.',
        'st': [('Связываетесь с нами', 'Отправляете запрос на %s или звоните нам.' % EMAIL),
               ('Анализируем потребности и делаем предложение', 'Для бытовых потребителей: просто; для небытовых: адаптировано к объёму потребления.'),
               ('Подписываем договор', 'Объясняем условия и следующие шаги.'),
               ('Инициируем процедуру смены', 'В соответствии с регламентом смены поставщика.'),
               ('Начало поставки', 'Переход осуществляется в регулируемых условиях, без лишних сложностей.')],
        'st_btn': 'Начать смену поставщика',
        'note': 'Примечание',
        'st_note': 'Сроки и точные шаги могут варьироваться в зависимости от ситуации (существующий договор, данные о потреблении, оператор).',
        'ab_eye': 'О компании',
        'ab_h': 'О компании ernocom',
        'ab_p': 'ernocom — это клиентоориентированная компания, которая стремится обеспечить понятный и честный опыт поставки природного газа для бытовых и небытовых потребителей через прозрачную коммуникацию и оперативную поддержку.',
        'ab': [('target', 'Миссия', 'Сделать поставку природного газа более понятной и простой в управлении, предоставляя клиентам реальную поддержку и чёткую информацию.'),
               ('eye', 'Видение', 'Рынок, на котором потребители могут осознанно выбирать поставщика, а услуги основаны на прозрачности, ответственности и соблюдении правил.')],
        'val_h': 'Ценности',
        'val': [('Прозрачность', 'мы чётко говорим о процессе и документах'),
                ('Ответственность', 'мы соблюдаем законодательные рамки и данные обещания'),
                ('Уважение к клиенту', 'поддержка, коммуникация и решения, ориентированные на потребности'),
                ('Честность', 'полная информация, без лишних двусмысленностей')],
        'law_eye': 'Законодательство',
        'law_h': 'Нормативная база (Республика Молдова)',
        'law_p': 'Деятельность по поставке природного газа регулируется законом и профильными регламентами. Ниже приведены ключевые нормативные акты, определяющие правила рынка, права потребителей и процедуры поставки/смены поставщика.',
        'law_note': 'Раздел носит информационный характер. Официальное толкование определяется текстом нормативных актов.',
        'faq_eye': 'Вопросы',
        'faq_h': 'Часто задаваемые вопросы',
        'faq_more': 'Не нашли ответ? Напишите нам, и мы ответим.',
        'con_eye': 'Контакты',
        'con_h': 'Хотите сменить поставщика или получить предложение?',
        'con_p': 'Оставьте сообщение: мы вернёмся с понятными шагами и нужными документами и объясним всё простым языком.',
        'l_phone': 'Телефон', 'l_email': 'Email', 'l_addr': 'Адрес',
        'form_h': 'Отправьте нам сообщение',
        'f_name': 'Имя / Название компании', 'f_type': 'Тип потребителя', 'types': ['Бытовой', 'Небытовой'],
        'f_phone': 'Телефон', 'f_email': 'Email', 'f_town': 'Адрес места потребления', 'f_msg': 'Сообщение',
        'f_send': 'Отправить сообщение',
        'm_captcha': 'Отметьте проверку «Я не робот» и отправьте ещё раз.',
        'm_sending': 'Отправляем…',
        'm_ok': 'Спасибо! Мы получили сообщение и свяжемся с вами в ближайшее время.',
        'm_error': 'Не удалось отправить сообщение. Позвоните нам: %s или напишите на %s.' % (PHONE_SHOW, EMAIL),
        'foot_p': 'Поставка природного газа для бытовых и небытовых потребителей.',
        'copy': 'ernocom. Все права защищены.',
        'call': 'Позвонить',
    },
}
# What the office reads in the email for each choice of the select (always Romanian).
TYPE_VALUES = ['Casnic', 'Noncasnic']


def ic(name, cls=''):
    return '<svg%s viewBox="0 0 24 24" aria-hidden="true"><use href="#i-%s"/></svg>' % (' class="%s"' % cls if cls else '', name)


def page(lang):
    t = dict(T[lang])
    t['title'] = clean(SEO['title_' + lang]) or clean(SEO['title_ro'])
    t['desc'] = clean(SEO['description_' + lang]) or clean(SEO['description_ro'])
    t['addr'] = clean(CONTACT['address_' + lang]) or clean(CONTACT['address_ro'])
    # a text left empty in Russian falls back to the Romanian one
    pick = lambda item, key: clean(item.get(key + '_' + lang)) or clean(item.get(key + '_ro'))
    t['faq'] = [(pick(i, 'q'), pick(i, 'a')) for i in FAQ]
    t['law'] = [(pick(i, 'label'), pick(i, 'title'), pick(i, 'text'), clean(i.get('link'))) for i in LAWS]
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
    a('<meta name="theme-color" content="#06113a">\n<link rel="icon" type="image/png" href="%simg/favicon.png">\n<link rel="apple-touch-icon" href="%simg/icon-180.png">' % (base, base))
    a('<link rel="preload" href="%sfonts/manrope-%s-wght-normal.woff2" as="font" type="font/woff2" crossorigin>' % (base, 'latin' if lang == 'ro' else 'cyrillic'))
    a('<link rel="stylesheet" href="%scss/site.css">' % base)
    a('<script type="application/ld+json">{"@context":"https://schema.org","@type":"Organization","name":"ernocom","url":"%s","logo":"%simg/icon-180.png","email":"%s","telephone":"%s","address":{"@type":"PostalAddress","streetAddress":%s,"addressCountry":"MD"}}</script>' % (DOMAIN, DOMAIN, EMAIL, PHONE_TEL, json.dumps(CONTACT['address_ro'].strip(), ensure_ascii=False).replace('</', '<\\/')))
    a('</head>\n<body>')
    a('<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs>%s</defs></svg>' % ''.join('<symbol id="i-%s" viewBox="0 0 24 24">%s</symbol>' % (k, v.replace('.500', '.5')) for k, v in sorted(ICONS.items())))
    a('<a class="skip" href="#main">%s</a>' % t['skip'])

    # header
    logo = '<a class="logo" href="%s" aria-label="ernocom"><img src="%simg/mark.png" width="40" height="38" alt=""><span>ernocom</span></a>' % ('./' if lang == 'ro' else './', base)
    a('<header class="header"><div class="wrap in">%s<nav class="nav" id="nav">%s<a href="#contact">%s</a></nav>' % (logo, ''.join('<a href="#%s">%s</a>' % n for n in t['nav']), t['nav_contact']))
    a('<a class="lang" href="%s" hreflang="%s" lang="%s" title="%s">%s</a>' % (t['other'][1], t['other'][0].lower(), t['other'][0].lower(), t['other'][2], t['other'][0]))
    a('<a class="btn btn-primary btn-sm hcta" href="#contact">%s</a>' % t['b_offer'])
    a('<button class="burger" type="button" aria-label="%s" aria-expanded="false" aria-controls="nav"><span></span><span></span><span></span></button></div></header>' % t['menu'])

    a('<main id="main">')
    # hero
    a('<section class="hero" id="intro"><div class="wrap grid"><div><span class="eyebrow light">%s</span><h1>%s</h1><p class="lead">%s</p>' % (t['eye'], t['h1'], t['hero_p']))
    a('<ul class="checks">%s</ul>' % ''.join('<li>%s%s</li>' % (ic('check'), s) for s in t['hero_li']))
    a('<div class="btns"><a class="btn btn-primary" href="#contact">%s %s</a><a class="btn btn-ghost" href="#pasi">%s</a></div></div>' % (t['b_offer'], ic('arrow'), t['b_switch']))
    a('<aside class="switch"><h2>%s</h2><ul>%s</ul><p>%s%s</p></aside></div></section>' % (
        t['sw_h'],
        ''.join('<li%s><span class="ic">%s</span><span class="k">%s</span><span class="v">%s</span></li>' % (' class="new"' if i == 2 else '', ic(k), n, v) for i, (k, n, v) in enumerate(t['sw'])),
        ic('shield'), t['sw_note']))

    # audiences
    a('<section id="clienti"><div class="wrap"><div class="head"><span class="eyebrow">%s</span><h2>%s</h2></div><div class="aud">' % (t['aud_eye'], t['aud_h']))
    for i, (icon, tag, h, p, li, btn, pick) in enumerate(t['aud']):
        a('<article class="card%s"><div class="top"><span class="ic">%s</span><span class="tag">%s</span></div><h3>%s</h3><p>%s</p><ul class="checks">%s</ul><a class="btn %s" href="#contact" data-pick="%d">%s %s</a></article>' % (
            ' dark' if i == 0 else '', ic(icon), tag, h, p, ''.join('<li>%s%s</li>' % (ic('check'), s) for s in li), 'btn-white' if i == 0 else 'btn-primary', pick, btn, ic('arrow')))
    a('</div></div></section>')

    # why
    a('<section class="tint" id="avantaje"><div class="wrap"><div class="head center"><span class="eyebrow">%s</span><h2>%s</h2><p class="lead">%s</p></div><div class="why">%s</div></div></section>' % (
        t['why_eye'], t['why_h'], t['why_p'], ''.join('<article><span class="ic">%s</span><h3>%s</h3><p>%s</p></article>' % (ic(k), h, p) for k, h, p in t['why'])))

    # steps
    a('<section id="pasi"><div class="wrap steps"><div class="side"><span class="eyebrow">%s</span><h2>%s</h2><p class="lead">%s</p><a class="btn btn-primary" href="#contact">%s %s</a><p class="note"><b>%s.</b> %s</p></div>' % (
        t['st_eye'], t['st_h'], t['st_p'], t['st_btn'], ic('arrow'), t['note'], t['st_note']))
    a('<ol>%s</ol></div></section>' % ''.join('<li><span class="n">%02d</span><div><h3>%s</h3><p>%s</p></div></li>' % (i + 1, h, p) for i, (h, p) in enumerate(t['st'])))

    # about
    a('<section class="about" id="despre"><div class="wrap grid"><div><span class="eyebrow light">%s</span><h2>%s</h2><p class="lead">%s</p><a class="btn btn-white" href="#contact">%s %s</a></div><div class="mv">' % (
        t['ab_eye'], t['ab_h'], t['ab_p'], t['b_offer'], ic('arrow')))
    for k, h, p in t['ab']:
        a('<article><span class="ic">%s</span><div><h3>%s</h3><p>%s</p></div></article>' % (ic(k), h, p))
    a('<article><span class="ic">%s</span><div><h3>%s</h3><ul>%s</ul></div></article></div></div></section>' % (
        ic('heart'), t['val_h'], ''.join('<li><b>%s:</b> %s</li>' % v for v in t['val'])))

    # law
    a('<section id="legislatie"><div class="wrap"><div class="head"><span class="eyebrow">%s</span><h2>%s</h2><p class="lead">%s</p></div><ul class="law">%s</ul><p class="note"><b>%s.</b> %s</p></div></section>' % (
        t['law_eye'], t['law_h'], t['law_p'],
        ''.join('<li><span class="ic">%s</span><div><small>%s</small><h3>%s</h3><p>%s</p></div></li>' % (
            ic('doc'), label, '<a href="%s" target="_blank" rel="noopener">%s</a>' % (link, title) if link.startswith('http') else title, text) for label, title, text, link in t['law']),
        t['note'], t['law_note']))

    # faq
    a('<section class="tint" id="intrebari"><div class="wrap narrow"><div class="head center"><span class="eyebrow">%s</span><h2>%s</h2></div><div class="faq">%s</div><p class="more"><a href="#contact">%s</a></p></div></section>' % (
        t['faq_eye'], t['faq_h'], ''.join('<details%s><summary>%s<span class="pm"></span></summary><p>%s</p></details>' % (' open' if i == 0 else '', q, an) for i, (q, an) in enumerate(t['faq'])), t['faq_more']))

    # contact
    a('<section class="contact" id="contact"><div class="wrap grid"><div><span class="eyebrow light">%s</span><h2>%s</h2><p class="lead">%s</p><ul class="info">' % (t['con_eye'], t['con_h'], t['con_p']))
    a('<li><span class="ic">%s</span><span><small>%s</small><a href="tel:%s">%s</a></span></li>' % (ic('phone'), t['l_phone'], PHONE_TEL, PHONE_SHOW))
    a('<li><span class="ic">%s</span><span><small>%s</small><a href="mailto:%s">%s</a></span></li>' % (ic('mail'), t['l_email'], EMAIL, EMAIL))
    a('<li><span class="ic">%s</span><span><small>%s</small><b>%s</b></span></li></ul></div>' % (ic('pin'), t['l_addr'], t['addr']))
    a('<form class="offer" method="post" data-endpoint="%s" data-msg-captcha="%s" data-msg-sending="%s" data-msg-ok="%s" data-msg-error="%s">' % (ENDPOINT, t['m_captcha'], t['m_sending'], t['m_ok'], t['m_error']))
    a('<h3>%s</h3><input type="hidden" name="site" value="ernocom.md"><input type="hidden" name="lang" value="%s">' % (t['form_h'], lang))
    a('<div class="trap" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off"></label></div>')
    a('<div class="two"><label>%s<input name="name" required maxlength="160" autocomplete="name"></label><label>%s<select name="product">%s</select></label></div>' % (
        t['f_name'], t['f_type'], ''.join('<option value="%s">%s</option>' % (v, s) for v, s in zip(TYPE_VALUES, t['types']))))
    a('<div class="two"><label>%s<input name="phone" type="tel" required maxlength="40" autocomplete="tel" placeholder="+373"></label><label>%s<input name="email" type="email" maxlength="200" autocomplete="email"></label></div>' % (t['f_phone'], t['f_email']))
    a('<label>%s<input name="town" maxlength="120" autocomplete="street-address"></label>' % t['f_town'])
    a('<label>%s<textarea name="message" maxlength="5000"></textarea></label>' % t['f_msg'])
    a('<div class="cf-turnstile" data-sitekey="%s" data-theme="light" data-language="%s" data-size="flexible" data-appearance="always"></div>' % (SITEKEY, lang))
    a('<button class="btn btn-primary" type="submit">%s %s</button><p class="form-status" role="status" hidden></p></form></div></section>' % (t['f_send'], ic('arrow')))
    a('</main>')

    # footer
    a('<footer class="footer"><div class="wrap in"><div>%s<p>%s</p></div><nav>%s</nav><div class="fc"><a href="tel:%s">%s</a><a href="mailto:%s">%s</a><span>%s</span></div></div><div class="wrap copy">© 2026 %s</div></footer>' % (
        logo, t['foot_p'], ''.join('<a href="#%s">%s</a>' % n for n in t['nav']) + '<a href="%sprotectia-datelor/">%s</a>' % (base, 'Защита данных' if lang == 'ru' else 'Protecția datelor'), PHONE_TEL, PHONE_SHOW, EMAIL, EMAIL, t['addr'], t['copy']))
    a('<div class="mbar"><a class="btn btn-ghost-d" href="tel:%s">%s %s</a><a class="btn btn-primary" href="#contact">%s</a></div>' % (PHONE_TEL, ic('phone'), t['call'], t['b_offer']))
    a('<script src="%sjs/site.js" defer></script>\n<script src="%sjs/form.js" defer></script>\n<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>\n</body>\n</html>\n' % (base, base))
    return '\n'.join(o)


for lang, rel in (('ro', 'index.html'), ('ru', 'ru/index.html')):
    path = os.path.join(OUT, rel)
    if not os.path.isdir(os.path.dirname(path)):
        os.makedirs(os.path.dirname(path))
    with io.open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(page(lang))
    print('wrote', path)
