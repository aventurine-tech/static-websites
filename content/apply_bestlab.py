#!/usr/bin/env python3
"""Writes the editable content of bestlab.md into its pages.

The content lives in content/bestlab.md/*.json and is edited in Pages CMS (.pages.yml).
This script puts it into the eight HTML pages: contact details and working hours in
the footer, the team cards, the text of the courses and legal pages, and the titles
and descriptions used by search engines and link previews.

Run from anywhere:  python3 content/apply_bestlab.py
It only rewrites the parts it owns, and running it twice changes nothing more.
The workflow .github/workflows/bestlab-content.yml runs it after every change of the data.
"""
import html
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = os.path.join(REPO, 'bestlab.md')
DATA = os.path.join(REPO, 'content', 'bestlab.md')

# page file, language, entry in seo.json, path back to the site root
PAGES = [
    ('index.html', 'ro', 'home', ''),
    ('ru/index.html', 'ru', 'home', '../'),
    ('instruiri/index.html', 'ro', 'courses', '../'),
    ('nash_opit/index.html', 'ru', 'courses', '../'),
    ('termeni-si-conditii/index.html', 'ro', 'terms', '../'),
    ('usloviya-i-polojenia/index.html', 'ru', 'terms', '../'),
    ('politica-de-confidentialitate/index.html', 'ro', 'privacy', '../'),
    ('politica-confidentialnost/index.html', 'ru', 'privacy', '../'),
]

# Footer elements (the same ids on every page).
PHONE_ELEMS = ('1697472963172', '1697472970647', '1697472918611')
EMAIL_ELEM = '1697473350856'
ADDRESS_ELEM = '1697472997142'
HOURS_ELEM = '1697472832778'


class Problem(Exception):
    pass


def load(name):
    path = os.path.join(DATA, name + '.json')
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError) as err:
        raise Problem('cannot read content/bestlab.md/%s.json: %s' % (name, err))


def text(value):
    """A value from the data files as clean text."""
    if value is None:
        return ''
    return str(value).replace('\r', '').strip()


def esc(value):
    return html.escape(text(value), quote=True)


def lines(value):
    """Plain text with line breaks."""
    return '<br />'.join(esc(l) for l in text(value).split('\n') if l.strip())


def pick(entry, name, lang):
    """The text in the page's language; falls back to the other one if it is empty."""
    return text(entry.get('%s_%s' % (name, lang))) or text(entry.get('%s_%s' % (name, 'ru' if lang == 'ro' else 'ro')))


def swap(page, pattern, replacement, what, count=1, flags=re.S):
    new, n = re.subn(pattern, replacement, page, count=count, flags=flags)
    if n < 1:
        raise Problem('could not find %s in the page' % what)
    return new


def set_atom(page, elem_id, inner, what):
    """Replaces the text of one positioned Tilda element."""
    pattern = r"(data-elem-id='%s'.*?<div class='tn-atom'[^>]*>).*?(</div>)" % elem_id
    return swap(page, pattern, lambda m: m.group(1) + inner + m.group(2), what)


# ---------------------------------------------------------------- contact

def tel_href(phone):
    digits = re.sub(r'\D', '', phone)
    return 'tel:+' + digits if digits else ''


def apply_contact(page, lang, contact):
    phones = [text(p) for p in (contact.get('phones') or []) if text(p)][:len(PHONE_ELEMS)]
    for n, elem in enumerate(PHONE_ELEMS):
        inner = ''
        if n < len(phones):
            inner = '<a href="%s" style="color: rgb(255, 255, 255);">%s</a>' % (tel_href(phones[n]), esc(phones[n]))
        page = set_atom(page, elem, inner, 'phone %d in the footer' % (n + 1))
    email = text(contact.get('email'))
    inner = '<a href="mailto:%s" style="color: rgb(255, 255, 255);">%s</a>' % (esc(email), esc(email)) if email else ''
    page = set_atom(page, EMAIL_ELEM, inner, 'the email in the footer')
    page = set_atom(page, ADDRESS_ELEM, lines(pick(contact, 'address', lang)), 'the address in the footer')
    page = set_atom(page, HOURS_ELEM, lines(pick(contact, 'hours', lang)), 'the working hours in the footer')

    # the same details in the data for search engines (home pages only)
    def ld(m):
        try:
            data = json.loads(m.group(2))
        except ValueError:
            return m.group(0)
        tels = [tel_href(p)[4:] for p in phones]
        if email:
            data['email'] = email
        if tels:
            data['telephone'] = tels[0]
            data['contactPoint'] = [{'@type': 'ContactPoint', 'telephone': t, 'contactType': 'customer service',
                                     'availableLanguage': ['ro', 'ru']} for t in tels]
        return m.group(1) + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + m.group(3)
    return re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, page, count=1, flags=re.S)


# ---------------------------------------------------------------- team

CARD = (
    '<li class="t527__col t-col t-col_4 t-list__item t-align_center t527__col-mobstyle"> '
    '<div class="t527__itemwrapper t527__itemwrapper_3"> '
    '<div class="t527__bgimg t-margin_auto t-bgimg" data-original="{photo}" bgimgfield="li_img__cms{n}" '
    'data-image-width="360" data-image-height="360" style="background-image: url(\'{photo}\');" '
    'itemscope itemtype="http://schema.org/ImageObject"> <meta itemprop="image" content="{photo}"> </div> '
    '<div class="t527__wrappercenter"> '
    '<div class="t527__persname t-name t-name_lg t527__bottommargin_sm" field="li_persname__cms{n}">{name}</div> '
    '<div class="t527__persdescr t-descr t-descr_xxs t527__bottommargin_lg" field="li_persdescr__cms{n}">{title}</div> '
    '<div class="t-divider t527__line t-margin_auto t527__bottommargin_lg" style="background-color: #05a84b; "></div> '
    '<div class="t527__perstext t-text t-text_xs" field="li_text__cms{n}">{text}</div> '
    '</div> </div> </li>'
)
CARD_NO_PHOTO = re.sub(r'<div class="t527__bgimg.*?</div> ', '', CARD, count=1)


def apply_team(page, lang, root, team):
    people = [p for p in (team.get('people') or []) if isinstance(p, dict) and pick(p, 'name', lang)]
    if not people:
        raise Problem('the team list is empty; the site needs at least one person')
    cards = []
    for n, person in enumerate(people):
        photo = text(person.get('photo')).lstrip('/')
        if photo and not os.path.isfile(os.path.join(SITE, photo)):
            raise Problem('team photo not found: %s' % photo)
        template = CARD if photo else CARD_NO_PHOTO
        cards.append(template.format(n=n, photo=esc(root + photo), name=esc(pick(person, 'name', lang)),
                                     title=esc(pick(person, 'title', lang)), text=lines(pick(person, 'text', lang))))
    inner = ' ' + ' '.join(cards) + ' '
    # two copies of the block: one for wide screens, one for phones
    pattern = r'(<ul role="list" class="t527__container[^>]*>).*?(</ul>)'
    return swap(page, pattern, lambda m: m.group(1) + inner + m.group(2), 'the team block', count=0)


# ---------------------------------------------------------------- page text (Markdown)

def inline(value):
    """Bold, italic and links inside one line of Markdown."""
    kept = []

    def keep(fragment):
        kept.append(fragment)
        return '\x00%d\x00' % (len(kept) - 1)

    value = re.sub(r'\\([\\`*_{}\[\]()#+\-.!<>~|&])', lambda m: keep(html.escape(m.group(1))), value)

    def link(m):
        label, url = m.group(1), m.group(2).strip()
        if not re.match(r'(https?://|mailto:|tel:|/|\.\./|#)', url):
            url = 'https://' + url
        return keep('<a href="%s" style="color: inherit; text-decoration: underline;">' % html.escape(url, quote=True)) + label + keep('</a>')
    value = re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', link, value)
    value = re.sub(r'<((?:https?://|mailto:)[^>\s]+)>',
                   lambda m: keep('<a href="%s" style="color: inherit; text-decoration: underline;">' % html.escape(m.group(1), quote=True)) + m.group(1) + keep('</a>'), value)
    value = html.escape(value, quote=False)
    value = re.sub(r'\*\*(.+?)\*\*|__(.+?)__', lambda m: '<strong>%s</strong>' % (m.group(1) or m.group(2)), value)
    value = re.sub(r'(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])|(?<![\w_])_(?!\s)(.+?)(?<!\s)_(?![\w_])',
                   lambda m: '<em>%s</em>' % (m.group(1) or m.group(2)), value)
    return re.sub(r'\x00(\d+)\x00', lambda m: kept[int(m.group(1))], value)


def markdown(value):
    """The small part of Markdown the editor produces: headings, paragraphs, lists,
    bold, italic and links. Everything else is shown as plain text."""
    out, para, items, kind = [], [], [], None

    def end_para():
        if para:
            out.append('<p>%s</p>' % '<br />'.join(para))
            para.clear()

    def end_list():
        nonlocal kind
        if items:
            tag = 'ol' if kind == 'ol' else 'ul'
            mark = 'ordered' if kind == 'ol' else 'bullet'
            out.append('<%s>%s</%s>' % (tag, ''.join('<li data-list="%s">%s</li>' % (mark, i) for i in items), tag))
            items.clear()
        kind = None

    for raw in text(value).replace('&nbsp;', ' ').split('\n'):
        line = re.sub(r'(\\|\s{2,})$', '', raw.rstrip('\n')).strip()   # a hard line break mark at the end
        if not line or line in ('<br>', '<br />', '\\'):
            end_para()
            end_list()
            continue
        heading = re.match(r'#{1,6}\s+(.*?)\s*#*$', line)
        bullet = re.match(r'[-*+•]\s+(.*)$', line)
        number = re.match(r'\d{1,3}[.)]\s+(.*)$', line)
        if heading:
            end_para()
            end_list()
            out.append('<h3>%s</h3>' % inline(heading.group(1)))
        elif bullet or (number and (kind == 'ol' or not para)):
            end_para()
            new = 'ul' if bullet else 'ol'
            if kind and kind != new:
                end_list()
            kind = new
            items.append(inline((bullet or number).group(1)))
        elif items and raw.startswith((' ', '\t')):
            items[-1] += '<br />' + inline(line)          # a continued list item
        else:
            end_list()
            para.append(inline(line))
    end_para()
    end_list()
    return ''.join(out)


def apply_text(page, lang, entry, what):
    body = markdown(pick(entry, 'text', lang))
    if not body:
        raise Problem('%s is empty' % what)
    pattern = r'(<div field="text" class="t-text t-text_md[^"]*">).*?(</div>)'
    return swap(page, pattern, lambda m: m.group(1) + body + m.group(2), what)


# ---------------------------------------------------------------- search and share texts

def apply_seo(page, lang, entry, is_home):
    title, descr = pick(entry, 'title', lang), re.sub(r'\s+', ' ', pick(entry, 'description', lang))
    if not title:
        raise Problem('a page title is empty')
    t, d = esc(title), esc(descr)
    page = swap(page, r'<title>.*?</title>', lambda m: '<title>%s</title>' % t, 'the page title')
    for attr, value in (('name="description"', d), ('property="og:title"', t), ('property="og:description"', d)):
        page = swap(page, r'(<meta %s content=")[^"]*(")' % attr, lambda m, v=value: m.group(1) + v + m.group(2),
                    'the tag ' + attr)
    if is_home:
        def ld(m):
            try:
                data = json.loads(m.group(2))
            except ValueError:
                return m.group(0)
            data['description'] = descr
            return m.group(1) + json.dumps(data, ensure_ascii=False).replace('</', '<\\/') + m.group(3)
        page = re.sub(r'(<script type="application/ld\+json">)(.*?)(</script>)', ld, page, count=1, flags=re.S)
    return page


# ---------------------------------------------------------------- run

def main():
    contact, team, seo = load('contact'), load('team'), load('seo')
    texts = {key: load(key) for key in ('courses', 'terms', 'privacy')}
    changed = []
    results = {}
    for path, lang, key, root in PAGES:
        full = os.path.join(SITE, path)
        with open(full, encoding='utf-8') as f:
            before = f.read()
        page = apply_contact(before, lang, contact)
        if key == 'home':
            page = apply_team(page, lang, root, team)
        else:
            page = apply_text(page, lang, texts[key], 'the text of %s' % path)
        page = apply_seo(page, lang, seo.get(key) or {}, key == 'home')
        results[full] = (before, page)
    # write only when every page worked, so a mistake in the data never leaves half the site changed
    for full, (before, page) in results.items():
        if page != before:
            with open(full, 'w', encoding='utf-8') as f:
                f.write(page)
            changed.append(os.path.relpath(full, SITE))
    print('bestlab.md: %s' % ('updated ' + ', '.join(changed) if changed else 'nothing to change'))


if __name__ == '__main__':
    try:
        main()
    except Problem as err:
        print('bestlab.md content was NOT applied: %s' % err, file=sys.stderr)
        sys.exit(1)
