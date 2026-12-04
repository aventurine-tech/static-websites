#!/usr/bin/env python3
"""Writes the edited content of agosgreen.com into its pages.

  python3 content/apply_agosgreen.py            (from the repository root)

The content is in content/agosgreen.com/ and is edited in Pages CMS (.pages.yml):
  contacts.json   phone, email, address, social links (footer of every page, search data)
  seo.json        title and description of every page, picture for shared links
  legal/*.md      the privacy policy and the terms, Romanian and English

The pages in agosgreen.com/ carry fixed places for these values. This script only fills
those places, so it can run any number of times. It stops with an error, and changes
nothing, when a value is unusable or a place is missing.
Needs: pip install markdown
"""
import html, json, os, re, sys

import markdown

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, 'agosgreen.com')
DATA = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, 'content', 'agosgreen.com')
BASE = 'https://agosgreen.com/'
DEFAULT_ADDRESS = 'Corjova (Criuleni), Republica Moldova'

# page file: (language, entry in seo.json, legal text file)
PAGES = {
    'index.html': ('ro', 'home_ro', None),
    'en/index.html': ('en', 'home_en', None),
    'politica-de-confidentialitate/index.html': ('ro', 'privacy_ro', 'privacy-ro.md'),
    'privacy-policy/index.html': ('en', 'privacy_en', 'privacy-en.md'),
    'termeni-si-conditii/index.html': ('ro', 'terms_ro', 'terms-ro.md'),
    'terms-and-conditions/index.html': ('en', 'terms_en', 'terms-en.md'),
}

errors = []


def bad(msg):
    errors.append(msg)


def esc(t):
    return html.escape(t, quote=True)


def text(d, key, where):
    v = d.get(key)
    v = '' if v is None else str(v).strip()
    if not v:
        bad('%s: "%s" is empty' % (where, key))
    return v


def put(s, pattern, repl, page, what, least=1):
    s, n = re.subn(pattern, repl, s, flags=re.S)
    if n < least:
        bad('%s: the place for %s was not found' % (page, what))
    return s


def legal_html(name):
    raw = open(os.path.join(DATA, 'legal', name), encoding='utf-8').read().replace('\r', '')
    raw = re.sub(r'\A---\n.*?\n---\n', '', raw, flags=re.S)          # front matter, if the editor added one
    raw = re.sub(r'\A---\n---\n?', '', raw)
    if not raw.strip():
        bad('legal/%s is empty' % name)
    out = markdown.markdown(raw, extensions=['tables', 'sane_lists'], output_format='html')
    out = re.sub(r'<script\b.*?</script>|<style\b.*?</style>|<iframe\b.*?</iframe>', '', out, flags=re.S | re.I)
    out = re.sub(r'\son\w+\s*=\s*("[^"]*"|\'[^\']*\'|[^\s>]+)', '', out, flags=re.I)
    return out.replace('<!--', '').replace('-->', '')


def main():
    contacts = json.load(open(os.path.join(DATA, 'contacts.json'), encoding='utf-8'))
    seo = json.load(open(os.path.join(DATA, 'seo.json'), encoding='utf-8'))

    phone = text(contacts, 'phone', 'contacts')
    digits = re.sub(r'\D', '', phone)
    if len(digits) < 6:
        bad('contacts: the phone number "%s" is too short' % phone)
    tel = ('+' if phone.startswith('+') else '') + digits
    email = text(contacts, 'email', 'contacts')
    if not re.fullmatch(r'[^@\s"<>]+@[^@\s"<>]+\.[^@\s"<>]+', email):
        bad('contacts: "%s" is not an email address' % email)
    address = {l: text(contacts, 'address_' + l, 'contacts') for l in ('ro', 'en')}
    social = {}
    for k in ('instagram', 'facebook'):
        social[k] = text(contacts, k, 'contacts')
        if not re.fullmatch(r'https://[^\s"<>]+', social[k]):
            bad('contacts: the %s link must start with https://' % k)

    image = str(seo.get('share_image') or '').strip().lstrip('/')
    if image.startswith('agosgreen.com/'):
        image = image[len('agosgreen.com/'):]
    if not image:
        image = 'images/og.jpg'
    if not re.match(r'https?://', image):
        if not os.path.isfile(os.path.join(SITE, image)):
            bad('seo: the picture %s is not in the site folder' % image)
        image = BASE + image

    pages = {}
    for page, (lang, entry, legal) in PAGES.items():
        s = open(os.path.join(SITE, page), encoding='utf-8').read()
        meta = seo.get(entry) or {}
        title = re.sub(r'\s+', ' ', text(meta, 'title', 'seo ' + entry))
        desc = re.sub(r'\s+', ' ', text(meta, 'description', 'seo ' + entry))

        # search and sharing texts
        s = put(s, r'<title>.*?</title>', lambda m: '<title>%s</title>' % esc(title), page, 'the title')
        for attr, value in (('name="description"', desc), ('property="og:title"', title),
                            ('property="og:description"', desc), ('property="og:image"', image)):
            s = put(s, r'(<meta %s content=")[^"]*(")' % re.escape(attr),
                    lambda m, v=value: m.group(1) + esc(v) + m.group(2), page, attr)

        # contact details
        s = put(s, r'(<a data-ag="email" href=")[^"]*("[^>]*>)[^<]*(</a>)',
                lambda m: m.group(1) + 'mailto:' + esc(email) + m.group(2) + esc(email) + m.group(3), page, 'the email')
        if not legal:
            s = put(s, r'(<a data-ag="phone" href=")[^"]*("[^>]*>)[^<]*(</a>)',
                    lambda m: m.group(1) + 'tel:' + tel + m.group(2) + esc(phone) + m.group(3), page, 'the phone')
        s = put(s, r'(<div class=\'tn-atom\' data-ag="address"[^>]*>).*?(</div>)',
                lambda m: m.group(1) + esc(address[lang]).replace('\n', '<br />') + m.group(2), page, 'the address')
        for k in ('instagram', 'facebook'):
            s = put(s, r'(data-ag="%s" href=")[^"]*(")' % k,
                    lambda m, k=k: m.group(1) + esc(social[k]) + m.group(2), page, 'the %s link' % k)

        # data for search engines (home pages)
        def ld(m):
            d = json.loads(m.group(2))
            d.update(description=desc, email=email, telephone=tel, image=image,
                     sameAs=[social['facebook'], social['instagram']])
            if address['ro'] == DEFAULT_ADDRESS:
                d['address'] = {'@type': 'PostalAddress', 'addressLocality': 'Corjova',
                                'addressRegion': 'Criuleni', 'addressCountry': 'MD'}
            else:
                d['address'] = {'@type': 'PostalAddress', 'addressCountry': 'MD',
                                'streetAddress': re.sub(r'\s*\n\s*', ', ', address['ro'])}
            return m.group(1) + json.dumps(d, ensure_ascii=False).replace('</', '<\\/') + m.group(3)
        s = put(s, r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, page, 'the search data',
                least=0 if legal else 1)

        # legal text
        if legal:
            body = legal_html(legal)
            s = put(s, r'(<!--ag:legal-->).*?(<!--/ag:legal-->)', lambda m: m.group(1) + body + m.group(2), page, 'the text')
        pages[page] = s

    if errors:
        print('Nothing was changed:')
        for e in errors:
            print('  - ' + e)
        sys.exit(1)
    changed = []
    for page, s in pages.items():
        p = os.path.join(SITE, page)
        if open(p, encoding='utf-8').read() != s:
            open(p, 'w', encoding='utf-8').write(s)
            changed.append(page)
    print('agosgreen.com: %s' % ('updated ' + ', '.join(changed) if changed else 'pages already match the content'))


main()
