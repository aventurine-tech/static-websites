# static-websites

Static sites, one folder per domain. Each folder is the web root for that domain and can be served by any web server as plain files.

| Folder | Status |
|---|---|
| `pelete.md/` | Redesign draft (RO + RU). Not live yet. Form posts to the form handler on the server (`https://aventurine.tech/static-forms/`). The two pages are generated: `build/pelete.md.py` fills the templates in `build/pelete.md/` with the content in `content/pelete.md/` (contact details, offers, prices, questions; edited in Pages CMS). |
| `landresource.md/` | Sales site of Land Resource (RO + RU), live from the server. Form posts to the form handler on the server (`https://aventurine.tech/static-forms/`). Both languages are written by `build/landresource.md.py` from the content in `content/landresource.md/*.json` (contact details, products with optional prices, offer banner, numbers, questions, search and share texts, cookie page), edited in Pages CMS (`.pages.yml`); the workflow `.github/workflows/build-pages.yml` writes the pages again after each change. |
| `bestlab.md/` | Original Tilda design, kept as it was (RO + RU). Pages moved into folders named after their addresses (`ru/`, `instruiri/`, `termeni-si-conditii/` and so on) with relative links. The contact form is still drawn by the Tilda scripts; `js/bestlab-form.js` sends it to the form handler on the server (`https://aventurine.tech/static-forms/`). Not live yet. Editable content (contact details and hours, team, courses page, legal pages, search texts) is in `content/bestlab.md/*.json`, edited in Pages CMS; `content/apply_bestlab.py` writes it into the pages and the workflow `bestlab-content.yml` runs it after every save. |
| `agosgreen.com/` | Original Tilda design, kept as it was (RO + EN). Built from the Tilda export by a script (kept with the project files, `agosgreen/build.py`): pages in folders named after their addresses, one plain header, self-hosted font, no calls to Tilda. The two forms are still drawn by the Tilda scripts; `js/agos-form.js` sends them to the form handler on the server. Editable content (Pages CMS, `.pages.yml`): contact details, search and sharing texts and the legal pages are in `content/agosgreen.com/`; `content/apply_agosgreen.py` writes them into the pages, and the workflow `agosgreen.com content` runs it after every save. Job vacancies are content: `agosgreen.com/data/jobs.json`, edited in Pages CMS (`.pages.yml` in the repo root); `js/agos-jobs.js` draws the cards and hides the list when it is empty. Draft: the pages carry noindex until go-live. |
| `tutunmoldova.md/` | Site of the association Tutun Moldova (RO + RU), rebuilt as one static page per language from the earlier WordPress theme: same brown and gold look, logo, photos and texts. Both pages are written by a script kept with the project files (`tutunmoldova/build.py`). Content edited in Pages CMS: `data/news.json` (the News section, hidden while empty), `data/members.json` and `data/contact.json`, with uploaded images in `img/uploads/`; `js/content.js` draws them in the browser. Form posts to the form handler on the server. |
| `ernocom.md/` | Site of the natural gas supplier ernocom (RO + RU), rebuilt as one static page per language from the earlier one-page WordPress site: same texts, new look. Both pages are written by `build/ernocom.md.py`; styles and scripts are plain files in the folder. Contact details, questions, the list of laws and the search texts are content in `content/ernocom.md/*.json`, edited in Pages CMS (`.pages.yml`); the workflow `.github/workflows/build-pages.yml` writes the pages again after each change. Form posts to the form handler on the server. Draft: the pages carry noindex until go-live. |
| `cantemirone.md/` | Site of the office building Cantemir One (earlier name: Global Business Center), bd. Dimitrie Cantemir 1/1, Chișinău (RO + RU), one page per language. Both pages are written by `build/cantemirone.md.py`; styles and scripts are plain files in the folder. Contact details, the list of free spaces, photos and the search texts are content in `content/cantemirone.md/*.json`; the workflow `.github/workflows/build-pages.yml` writes the pages again after each change. Form posts to the form handler on the server. Draft: the pages carry noindex until go-live, and a 3D model of the building (`js/building.js`, three.js) with stills rendered from it stands in for the photos. |

## Hosting on the server

`deploy/host_site.sh <domain>` serves one folder of this repository on its own domain from the server
that also runs the Django sites: a clone in `/opt/static-websites` (branch `dev`) and one nginx file per
domain, made from the templates in `deploy/nginx/`. Step 1 (`bash host_site.sh pelete.md`) works before
DNS is changed and already answers over HTTPS with a temporary self-signed certificate, which is enough
behind Cloudflare in Full or Flexible mode; step 2 (`--tls`) gets the Let's Encrypt certificate once the
domain points to the server. To publish
later changes, run the script for that domain again (it pulls the newest files). On the real domain nginx
takes the `noindex` tag out of the pages, so the preview copy stays hidden from search engines while the
live site is indexed.

`deploy/static_preview.sh` puts a zipped site folder on the server's preview port (8088) without touching the live sites.

Preview of the `dev` branch: https://aventurine-tech.github.io/static-websites/

## Forms

The sites' forms post to the form handler on the server, `https://aventurine.tech/static-forms/`
(the `staticforms` app in the django-websites repository, described there in `deploy/STATICFORMS.md`).
It checks Cloudflare Turnstile, ignores honeypot hits, emails the message to the site's office
address from `noreply@<site domain>` and sends the visitor a short confirmation in their language.
Per-site settings (recipient, sender, allowed addresses) are in that app's `sites.py`.

Work happens on `dev`.
