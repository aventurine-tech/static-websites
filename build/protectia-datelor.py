#!/usr/bin/env python3
"""Writes the page "Protecția datelor cu caracter personal" (Legea nr. 195/2024) and the
seven request forms (DOCX) for every site listed in SITES.

    python3 build/protectia-datelor.py                 the sites kept in this repository
    python3 build/protectia-datelor.py --export DIR    also the sites kept elsewhere, into DIR/<site>/
    python3 build/protectia-datelor.py --markdown SITE print the text as Markdown (for sites
                                                       whose legal page is content in content/<site>/)

The wording is the one supplied with the data protection audit; only the company details
and the rows of the table in section 3 differ per site. The forms in
build/protectia-datelor/forms/ are the models; the company details are written into copies.
Standard library only.
"""
import html
import io
import os
import re
import sys
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FORMS_DIR = os.path.join(HERE, 'protectia-datelor', 'forms')

DPO_NAME = 'Denis Coțofan'
DPO_EMAIL = 'info@dpo-cd.md'
DPO_PHONE = '+373 60 125 530'

# rows of the table in section 3: 1 employees and recruitment, 2 clients and partners,
# 3 GPS on the car fleet, 4 video cameras and access, 5 website and cookies
SITES = [
    dict(site='landresource.md', entity='LAND RESOURCE SRL', brand='Land Resource',
         address='mun. Chișinău, str. Valea Crucii 26', postcode='MD-2072', phone='+373 611 56 004',
         rows=(1, 2, 3, 4, 5), accent='#147a39', page=True),
    dict(site='pelete.md', entity='LAND RESOURCE SRL', brand='Pelete.md',
         address='mun. Chișinău, str. Valea Crucii 26', postcode='MD-2072', phone='+373 611 56 004',
         rows=(1, 2, 3, 4, 5), accent='#c4430f', page=True),
    dict(site='tutunmoldova.md', entity='Asociația Obștească „Tutun Moldova”', brand='Tutun Moldova',
         address='s. Corjova, r-nul Criuleni', postcode='', phone='060 534 645',
         rows=(2, 5), accent='#793C05', page=True, association=True),
    dict(site='ernocom.md', entity='ERNOCOM SRL', brand='ernocom',
         address='mun. Chișinău, bd. Ștefan cel Mare și Sfînt 69, of. 12', postcode='MD-2001', phone='068 767 579',
         rows=(1, 2, 5), accent='#1e54e0', page=True),
    # the legal page of these two is content (content/<site>/), so only the forms are written here
    dict(site='bestlab.md', entity='BESTLAB S.R.L.', brand='BestLab',
         address='mun. Chișinău, str. Valea Crucii 26', postcode='MD-2072', phone='(+373) 79 845 275',
         rows=(1, 2, 4, 5), accent='#1f4e79', page=False),
    dict(site='agosgreen.com', entity='AGOS GREEN S.R.L.', brand='AGOS Green',
         address='mun. Chișinău, str. Valea Crucii 26', postcode='MD-2072', phone='+373 60-252-149',
         rows=(1, 2, 3, 4, 5), accent='#2e7d32', page=False),
    # sites kept in other repositories (written only with --export)
    dict(site='logitrade.md', entity='SRL „Logitrade Group”', brand='Logitrade Group',
         address='mun. Chișinău, str. Cetatea Albă 176', postcode='MD-2002', phone='',
         rows=(1, 2, 3, 4, 5), accent='#1d4ed8', page=True, external=True, home='/'),
    dict(site='aventurine.tech', entity='AVENTURINE TECH SRL', brand='Aventurine Tech',
         address='mun. Chișinău, str. Valea Crucii 26', postcode='MD-2072', phone='',
         rows=(1, 2, 5), accent='#0f766e', page=True, external=True, home='/'),
    dict(site='imagemarketing.md', entity='IMAGE MARKETING S.R.L.', brand='Image Marketing',
         address='mun. Chișinău, str. Valea Crucii 26', postcode='MD-2072', phone='+373 69 339 275',
         rows=(1, 2, 5), accent='#c62828', page=True, external=True, home='/'),
    dict(site='internationaltobacco.md', entity='Î.M. International Tobacco SRL', brand='International Tobacco',
         address='mun. Orhei, str. Constantin Negruzzi 99/B', postcode='MD-3501', phone='(+373) 22 009300',
         rows=(1, 2, 5), accent='#8a5a1c', page=True, external=True, home='/'),
]

FORMS = [
    ('cerere-acces', 'Cerere privind exercitarea dreptului de acces la datele cu caracter personal', 'art. 15'),
    ('cerere-rectificare', 'Cerere privind rectificarea sau completarea datelor cu caracter personal', 'art. 16'),
    ('cerere-stergere', 'Cerere privind ștergerea datelor cu caracter personal („dreptul de a fi uitat”)', 'art. 17'),
    ('cerere-restrictionare', 'Cerere privind restricționarea prelucrării datelor cu caracter personal', 'art. 18'),
    ('cerere-portabilitate', 'Cerere privind portabilitatea datelor cu caracter personal', 'art. 20'),
    ('cerere-opozitie', 'Cerere privind exercitarea dreptului de opoziție / retragerea consimțământului', 'art. 21'),
    ('cerere-decizii-automatizate', 'Cerere privind procesul decizional individual automatizat și crearea de profiluri', 'art. 22'),
]

TITLE = 'Protecția datelor cu caracter personal'


# ---------------------------------------------------------------- the text

def words(s):
    """Nominative and genitive of the word the text uses for the operator."""
    return ('Asociația', 'Asociației') if s.get('association') else ('Compania', 'Companiei')


def tel_href(phone):
    digits = re.sub(r'\D', '', phone)
    if digits.startswith('0'):
        digits = '373' + digits[1:]
    return 'tel:+' + digits


def content(s):
    """The page as a list of blocks, shared by the HTML page and the Markdown text.
    Blocks: ('h', text) ('p', text) ('ul', [(bold, rest)]) ('contact', [(label, value)])
    ('table', [rows]) ('forms',). Text may hold **bold** and [label](url)."""
    e, rows = s['entity'], s['rows']
    nom, gen = words(s)
    laws = 'Constituția Republicii Moldova, Legea nr. 195/2024 privind protecția datelor cu caracter personal'
    if 1 in rows:
        laws += ', Codul muncii al Republicii Moldova'
    laws += ' și reglementările interne privind protecția datelor cu caracter personal'
    phones = []
    if s['phone']:
        phones.append('[%s](%s)' % (s['phone'], tel_href(s['phone'])))
    phones.append('DPO [%s](%s)' % (DPO_PHONE, tel_href(DPO_PHONE)))

    people = []
    if 1 in rows:
        people.append('angajaților și foștilor angajați, candidaților la angajare')
    people.append('reprezentanților și persoanelor de contact ale clienților, furnizorilor și partenerilor contractuali')
    if 4 in rows:
        people.append('vizitatorilor sediului și depozitelor')
    people.append('vizitatorilor site-ului')
    people = ', '.join(people) + ', precum și persoanelor implicate în proceduri administrative sau judiciare'

    table = []
    if 1 in rows:
        table.append(('Relații de muncă și recrutare',
                      'Date de identificare (nume, IDNP), contact, CV, studii, date financiare/IBAN, pontaj, date medicale (concedii medicale, medicina muncii), date minori (deduceri).',
                      'Executarea contractului de muncă, obligații legale fiscale/muncii (art. 6 și art. 9), consimțământ pentru baza de rezervă CV.',
                      'Conform Nomenclatorului și Codului muncii; CV-uri neselectate: max. 30 zile.'))
    if 2 in rows:
        table.append(('Relații comerciale' + (' și logistică' if 3 in rows else ''),
                      'Nume, funcție, date de contact ale reprezentanților clienților/partenerilor, semnături, istoric comenzi.',
                      'Executarea contractelor comerciale și demersuri precontractuale, obligații contabile și fiscale (art. 6).',
                      'Conform legislației fiscale, contabile și arhivistice în vigoare.'))
    if 3 in rows:
        table.append(('Monitorizare GPS flotă auto',
                      'Date permis conducere, identificare vehicul, foi de parcurs, geolocalizare GPS în timpul programului.',
                      'Interes legitim (art. 6): gestionare logistică, optimizare rute, securitatea mărfurilor și vehiculelor.',
                      'Maximum 3 luni (în lipsa unui litigiu sau investigații).'))
    if 4 in rows:
        table.append(('Supraveghere video (CCTV) și acces',
                      'Imaginea captată de camerele video (zone semnalizate), fotografia din legitimație, jurnale intrare/ieșire.',
                      'Interes legitim (art. 6): securitatea persoanelor, bunurilor, depozitelor și perimetrului %s.' % gen,
                      'Până la 10 zile (suprascriere automată).'))
    if 5 in rows:
        table.append(('Navigare web și servicii online',
                      'Cookie-uri strict necesare și, doar cu acordul dvs., cookie-uri analitice/funcționale, jurnalizare tehnică; datele transmise prin formularele de pe site (nume, telefon, e-mail, mesaj).',
                      'Funcționarea site-ului și răspunsul la solicitări (interes legitim, demersuri precontractuale) și consimțământ liber exprimat pentru cookie-uri opționale.',
                      'Conform politicii de cookie-uri și politicii de securitate IT; mesajele din formulare: pe durata soluționării solicitării.'))

    processors = ['furnizori de mentenanță IT']
    if 3 in rows:
        processors.append('servicii GPS')
    if 4 in rows:
        processors.append('securitate CCTV')
    if 1 in rows:
        processors.append('medicina muncii')
    processors.append('găzduire site, e-mail/cloud')

    return [
        ('h', '1. Informații generale și identitatea Operatorului'),
        ('p', '%s (în continuare – %s sau Operatorul), cu sediul în %s, Republica Moldova, acordă o importanță deosebită confidențialității și securității datelor dumneavoastră cu caracter personal. Prelucrarea datelor se desfășoară în strictă conformitate cu %s.' % (e, nom, s['address'], laws)),
        ('contact', [
            ('Operator', '%s, %s' % (e, s['address'])),
            ('Responsabil cu protecția datelor (DPO)', DPO_NAME),
            ('E-mail dedicat protecției datelor', '[%s](mailto:%s)' % (DPO_EMAIL, DPO_EMAIL)),
            ('Telefon de contact', ', '.join(phones)),
        ]),
        ('h', '2. Principiile prelucrării datelor cu caracter personal'),
        ('p', 'În activitatea sa curentă, %s respectă următoarele principii fundamentale:' % e),
        ('ul', [
            ('Legalitate, echitate și transparență:', 'datele sunt prelucrate legal, echitabil și cu informarea prealabilă a persoanei vizate.'),
            ('Limitarea scopului:', 'colectarea se face exclusiv în scopuri determinate, explicite și legitime, fără prelucrări ulterioare incompatibile.'),
            ('Minimizarea datelor:', 'sunt prelucrate doar datele adecvate, relevante și strict necesare raportat la scopul declarat (colectarea preventivă este interzisă).'),
            ('Exactitate:', 'datele inexacte sau incomplete sunt rectificate ori șterse fără întârziere.'),
            ('Limitarea stocării:', 'datele sunt păstrate doar pe perioada necesară îndeplinirii scopului sau conform termenelor legale obligatorii.'),
            ('Integritate și confidențialitate:', 'protecție prin măsuri tehnice și organizatorice împotriva accesului neautorizat, pierderii sau distrugerii.'),
            ('Responsabilitate demonstrabilă (Accountability):', 'accesul intern este acordat strict pe principiul „necesității de a cunoaște”.'),
        ]),
        ('h', '3. Categorii de persoane vizate, date prelucrate și temeiuri juridice'),
        ('p', '%s prelucrează date cu caracter personal aparținând %s.' % (nom, people)),
        ('table', table),
        ('h', '4. Destinatarii datelor, măsuri de securitate și transferuri'),
        ('p', 'Datele cu caracter personal pot fi dezvăluite exclusiv autorităților publice competente (în baza unei solicitări scrise și motivate legal) sau persoanelor împuternicite de Operator (%s), cu care %s are încheiate Acorduri privind prelucrarea datelor (DPA) conforme art. 28 din Legea nr. 195/2024.' % (', '.join(processors), e)),
        ('p', 'Transferul datelor în afara Republicii Moldova are loc doar către state cu nivel adecvat de protecție sau în baza garanțiilor legale adecvate.'),
        ('p', '%s aplică măsuri de securitate fizică și informatică: controlul accesului pe bază de roluri nominale, comunicații criptate, politici riguroase de parole, jurnalizare și audit periodic.' % nom),
        ('h', '5. Drepturile dumneavoastră în calitate de persoană vizată'),
        ('p', 'În conformitate cu Legea nr. 195/2024, beneficiați de următoarele drepturi garantate:'),
        ('ul', [
            ('Dreptul la informare și de acces la date:', 'să obțineți confirmarea prelucrării și o copie a datelor dumneavoastră personale.'),
            ('Dreptul la rectificare:', 'să solicitați corectarea datelor inexacte sau completarea celor incomplete.'),
            ('Dreptul la ștergerea datelor („dreptul de a fi uitat”):', 'să solicitați ștergerea datelor atunci când acestea nu mai sunt necesare sau când vă retrageți consimțământul, în limitele legii.'),
            ('Dreptul la restricționarea prelucrării:', 'să obțineți blocarea temporară a prelucrării în cazurile prevăzute de lege (ex. contestarea exactității datelor).'),
            ('Dreptul la portabilitatea datelor:', 'să primiți datele furnizate într-un format structurat, utilizat în mod curent și care poate fi citit automat.'),
            ('Dreptul la opoziție:', 'să vă opuneți prelucrării întemeiate pe interesul legitim al %s.' % gen),
            ('Dreptul de a nu face obiectul unei decizii bazate exclusiv pe prelucrarea automată:', 'inclusiv crearea de profiluri.'),
            ('Dreptul de a retrage consimțământul în orice moment:', 'fără a afecta legalitatea prelucrării efectuate anterior retragerii.'),
            ('Dreptul de a depune o plângere la autoritatea de supraveghere:', 'Centrul Național pentru Protecția Datelor cu Caracter Personal (CNPDCP), mun. Chișinău, str. Serghei Lazo 48, [www.datepersonale.md](https://www.datepersonale.md).'),
        ]),
        ('h', '6. Modalitatea de exercitare a drepturilor și modele de cereri'),
        ('p', 'Pentru exercitarea oricăruia dintre drepturile menționate mai sus, puteți completa și transmite o cerere scrisă, datată și semnată (olograf sau cu semnătură electronică calificată), prin una dintre următoarele modalități:'),
        ('ul', [
            ('', 'Prin poștă sau depunere directă la sediul %s: %s;' % (e, s['address'])),
            ('', 'Prin poșta electronică, la adresa DPO: [%s](mailto:%s).' % (DPO_EMAIL, DPO_EMAIL)),
        ]),
        ('p', '**Termen de soluționare:** Cererea dumneavoastră va fi examinată și soluționată în termen de cel mult 1 lună de la data recepționării. În cazuri complexe sau datorită numărului mare de cereri, termenul poate fi prelungit cu maximum 2 luni, cu informarea dumneavoastră prealabilă în termenul inițial de 1 lună.'),
        ('forms',),
    ]


TABLE_HEAD = ('Activitate / Categorie', 'Categorii de date prelucrate', 'Scopul și temeiul legal (Legea 195/2024)', 'Termen maxim de păstrare')


def rich(text):
    """**bold** and [label](url) to HTML."""
    out = html.escape(text, quote=False)
    out = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)',
                 lambda m: '<a href="%s"%s>%s</a>' % (m.group(2), ' target="_blank" rel="noopener"' if m.group(2).startswith('http') else '', m.group(1)), out)
    return re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', out)


def as_markdown(s, forms_base, heading='##'):
    out = []
    for block in content(s):
        kind = block[0]
        if kind == 'h':
            out.append('%s %s' % (heading, block[1]))
        elif kind == 'p':
            out.append(block[1])
        elif kind == 'ul':
            out.append('\n'.join('- ' + (('**%s** ' % b) if b else '') + rest for b, rest in block[1]))
        elif kind == 'contact':
            out.append('\n'.join('- **%s:** %s' % pair for pair in block[1]))
        elif kind == 'table':
            for row in block[1]:
                out.append('**%s**' % row[0])
                out.append('\n'.join('- **%s:** %s' % (TABLE_HEAD[i], row[i]) for i in (1, 2, 3)))
        elif kind == 'forms':
            out.append('**Modele de cereri disponibile pentru descărcare (DOCX):**')
            out.append('\n'.join('%d. [Model %s](%s%s.docx) (%s din Legea nr. 195/2024)' % (n, title, forms_base, slug, art)
                                 for n, (slug, title, art) in enumerate(FORMS, 1)))
    return '\n\n'.join(out) + '\n'


CSS = '''*,*::before,*::after{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font-family:system-ui,-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;font-size:16px;line-height:1.6;color:#2b2f36;background:#f4f5f7}
a{color:var(--a)}
.top{background:#fff;border-bottom:1px solid #e3e5e9}
.top div{max-width:1000px;margin:0 auto;padding:16px 20px;display:flex;align-items:center;justify-content:space-between;gap:16px;flex-wrap:wrap}
.top .brand{font-size:20px;font-weight:700;color:#1c1f24;text-decoration:none}
.top .back{text-decoration:none;font-weight:500}
main{max-width:1000px;margin:28px auto 48px;padding:0 20px}
article{background:#fff;border-radius:8px;box-shadow:0 2px 10px rgba(0,0,0,.06);padding:36px 44px}
h1{font-size:30px;line-height:1.25;margin:0 0 8px;color:#1c1f24}
.lead{color:#5b6270;margin:0 0 28px}
h2{font-size:21px;line-height:1.3;margin:36px 0 12px;padding-top:20px;border-top:1px solid #e3e5e9;color:#1c1f24}
h2.first{border-top:0;padding-top:0;margin-top:0}
p{margin:0 0 14px}ul{margin:0 0 14px;padding-left:22px}li{margin-bottom:8px}
.box{background:#f7f8fa;border-left:4px solid var(--a);border-radius:4px;padding:16px 20px;margin:18px 0}
.box h3{font-size:16px;margin:0 0 8px}.box ul{list-style:none;padding:0;margin:0}.box li{margin-bottom:4px}
.scroll{overflow-x:auto;margin:18px 0}
table{border-collapse:collapse;width:100%;min-width:760px;font-size:14.5px;line-height:1.5}
th,td{border:1px solid #dcdfe4;padding:10px 12px;text-align:left;vertical-align:top}
th{background:#f0f1f4;font-weight:600}td:first-child{font-weight:600}
.forms{list-style:none;padding:0;margin:18px 0 0}
.forms li{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:12px 0;border-bottom:1px solid #e9ebee;margin:0}
.forms li:last-child{border-bottom:0}.forms small{display:block;color:#6b7280}
.btn{flex:none;display:inline-block;background:var(--a);color:#fff;text-decoration:none;font-weight:500;font-size:14px;padding:8px 16px;border-radius:4px;white-space:nowrap}
.btn:hover{filter:brightness(.88)}
footer{text-align:center;color:#6b7280;font-size:14px;padding:0 20px 36px}
@media (max-width:640px){article{padding:24px 18px}h1{font-size:24px}h2{font-size:19px}.forms li{flex-direction:column;align-items:flex-start;gap:8px}}
@media print{body{background:#fff}.back,.btn{display:none}article{box-shadow:none;padding:0}}'''


def as_html(s):
    home = s.get('home', '../')
    body, first = [], True
    for block in content(s):
        kind = block[0]
        if kind == 'h':
            body.append('<h2%s>%s</h2>' % (' class="first"' if first else '', rich(block[1])))
            first = False
        elif kind == 'p':
            body.append('<p>%s</p>' % rich(block[1]))
        elif kind == 'ul':
            body.append('<ul>\n%s\n</ul>' % '\n'.join(
                '<li>%s%s</li>' % (('<strong>%s</strong> ' % rich(b)) if b else '', rich(rest)) for b, rest in block[1]))
        elif kind == 'contact':
            body.append('<div class="box">\n<h3>Date de contact ale Operatorului și ale Responsabilului cu protecția datelor (DPO)</h3>\n<ul>\n%s\n</ul>\n</div>' % '\n'.join(
                '<li><strong>%s:</strong> %s</li>' % (rich(label), rich(value)) for label, value in block[1]))
        elif kind == 'table':
            body.append('<div class="scroll">\n<table>\n<thead><tr>%s</tr></thead>\n<tbody>\n%s\n</tbody>\n</table>\n</div>' % (
                ''.join('<th>%s</th>' % rich(h) for h in TABLE_HEAD),
                '\n'.join('<tr>%s</tr>' % ''.join('<td>%s</td>' % rich(c) for c in row) for row in block[1])))
        elif kind == 'forms':
            body.append('<div class="box" id="cereri">\n<h3>Modele de cereri disponibile pentru descărcare (DOCX)</h3>\n<ol class="forms">\n%s\n</ol>\n</div>' % '\n'.join(
                '<li><span>%d. Model %s<small>%s din Legea nr. 195/2024</small></span><a class="btn" href="cereri/%s.docx" download>Descarcă</a></li>' % (n, rich(title), art, slug)
                for n, (slug, title, art) in enumerate(FORMS, 1)))
    robots = '' if s.get('external') else '<meta name="robots" content="noindex, nofollow">\n'
    return '''<!doctype html>
<html lang="ro">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>%(title)s | %(brand)s</title>
<meta name="description" content="Cum prelucrează %(entity_attr)s datele cu caracter personal, drepturile dumneavoastră conform Legii nr. 195/2024 și modelele de cereri pentru exercitarea lor.">
%(robots)s<link rel="canonical" href="https://%(site)s/protectia-datelor/">
<style>
:root{--a:%(accent)s}
%(css)s
</style>
</head>
<body>
<header class="top"><div><a class="brand" href="%(home)s">%(brand)s</a><a class="back" href="%(home)s">← Înapoi la site</a></div></header>
<main>
<article>
<h1>%(title)s</h1>
<p class="lead">Informare conform Legii nr. 195/2024 privind protecția datelor cu caracter personal.</p>
%(body)s
</article>
</main>
<footer>© %(entity)s</footer>
</body>
</html>
''' % dict(title=TITLE, brand=html.escape(s['brand']), entity=html.escape(s['entity'], quote=False),
           entity_attr=html.escape(s['entity']), robots=robots, site=s['site'], accent=s['accent'],
           css=CSS, home=home, body='\n'.join(body))


# ---------------------------------------------------------------- the forms

def xml(text):
    return html.escape(text, quote=False)


def form_bytes(slug, s):
    """A copy of the model with the company details of the site written in."""
    e = s['entity']
    to = e if s.get('association') else e
    swaps = [
        ('SRL PROLOGISTIC-COM', xml(to)),
        ('mun. Chișinău, str. Valea Crucii 26, MD-2072,', xml(s['address'] + (', ' + s['postcode'] if s['postcode'] else '') + ',')),
        ('+373 (22) 00-93-00', xml(s['phone'] or DPO_PHONE)),
        ('https://www.prologistic-com.md', 'https://' + s['site']),
    ]
    if s.get('association'):
        swaps += [('de către Companie ', 'de către Asociație '), ('Compania dumneavoastră', 'Asociația dumneavoastră')]
    src = zipfile.ZipFile(os.path.join(FORMS_DIR, slug + '.docx'))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as out:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == 'word/document.xml':
                text = data.decode('utf-8')
                for old, new in swaps:
                    if old in text:
                        text = text.replace(old, new)
                    elif old in ('SRL PROLOGISTIC-COM', 'https://www.prologistic-com.md'):
                        sys.exit('%s: "%s" not found in the model' % (slug, old))
                if 'PROLOGISTIC' in text or 'prologistic' in text:
                    sys.exit('%s: a company detail of the model was left in' % slug)
                data = text.encode('utf-8')
            elif item.filename == 'word/footer1.xml':
                text = data.decode('utf-8')
                text = text.replace('>SRL „<', '><').replace('>Prologistic<', '>%s<' % xml(e)).replace('>-com”<', '><')
                data = text.encode('utf-8')
            elif item.filename == 'docProps/core.xml':
                text = data.decode('utf-8')
                text = re.sub(r'<dc:creator>[^<]*</dc:creator>', '<dc:creator>%s</dc:creator>' % xml(e), text)
                text = re.sub(r'<dc:description>[^<]*</dc:description>', '<dc:description/>', text)
                text = re.sub(r'<cp:lastModifiedBy>[^<]*</cp:lastModifiedBy>', '<cp:lastModifiedBy/>', text)
                data = text.encode('utf-8')
            info = zipfile.ZipInfo(item.filename, date_time=(2026, 12, 30, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            out.writestr(info, data)
    return buf.getvalue()


def same_docx(path, data):
    """True when the file already holds the same parts (the zip bytes may differ between machines)."""
    if not os.path.isfile(path):
        return False
    try:
        old, new = zipfile.ZipFile(path), zipfile.ZipFile(io.BytesIO(data))
        return old.namelist() == new.namelist() and all(old.read(n) == new.read(n) for n in new.namelist())
    except zipfile.BadZipFile:
        return False


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    if isinstance(data, str):
        data = data.encode('utf-8')
    if os.path.isfile(path) and open(path, 'rb').read() == data:
        return
    open(path, 'wb').write(data)


def build(s, folder):
    if s['page']:
        write(os.path.join(folder, 'index.html'), as_html(s))
    for slug, _title, _art in FORMS:
        data = form_bytes(slug, s)
        path = os.path.join(folder, 'cereri', slug + '.docx')
        if not same_docx(path, data):
            write(path, data)


def main(argv):
    if argv[:1] == ['--markdown']:
        s = next(x for x in SITES if x['site'] == argv[1])
        sys.stdout.write(as_markdown(s, argv[2] if len(argv) > 2 else '../protectia-datelor/cereri/',
                                     argv[3] if len(argv) > 3 else '##'))
        return
    export = argv[1] if argv[:1] == ['--export'] else None
    for s in SITES:
        if s.get('external'):
            if export:
                build(s, os.path.join(export, s['site'], 'protectia-datelor'))
        else:
            build(s, os.path.join(ROOT, s['site'], 'protectia-datelor'))
    print('protectia-datelor: %d sites' % len([s for s in SITES if export or not s.get('external')]))


if __name__ == '__main__':
    main(sys.argv[1:])
