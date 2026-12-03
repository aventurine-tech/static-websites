# static-websites

Static sites, one folder per domain. Each folder is the web root for that domain and can be served by any web server as plain files.

| Folder | Status |
|---|---|
| `pelete.md/` | Redesign draft (RO + RU). Not live yet. Form posts to the form worker. |
| `landresource.md/` | Redesign draft (RO + RU). Not live yet. Form posts to the form handler on the server (`https://aventurine.tech/static-forms/`). |
| `bestlab.md/` | Original Tilda design, kept as it was (RO + RU). Pages moved into folders named after their addresses (`ru/`, `instruiri/`, `termeni-si-conditii/` and so on) with relative links. The contact form is still drawn by the Tilda scripts; `js/bestlab-form.js` sends it to the form worker. Not live yet. |
| `agosgreen.com/` | Original Tilda design, kept as it was (RO + EN). Built from the Tilda export by a script (kept with the project files, `agosgreen/build.py`): pages in folders named after their addresses, one plain header, self-hosted font, no calls to Tilda. The two forms are still drawn by the Tilda scripts; `js/agos-form.js` sends them to the form handler on the server. Draft: the pages carry noindex until go-live. |

`deploy/static_preview.sh` puts a zipped site folder on the server's preview port (8088) without touching the live sites.

Preview of the `dev` branch: https://aventurine-tech.github.io/static-websites/

## Forms

The sites' forms post to one small Cloudflare Worker in `form-worker/` (same approach as
logitrade.md). It checks Cloudflare Turnstile, ignores honeypot hits, emails the message to
the site's office address through Resend and sends the visitor a short confirmation in their
language. Per-site settings (recipient, sender, allowed addresses) are in `form-worker/src/index.js`.

To turn it on, add these under Settings > Secrets and variables > Actions:

| Kind | Name | Value |
| --- | --- | --- |
| Secret | `CLOUDFLARE_API_TOKEN` | Cloudflare API token with "Edit Cloudflare Workers" |
| Secret | `CLOUDFLARE_ACCOUNT_ID` | Cloudflare account ID |
| Secret | `TURNSTILE_SECRET` | Turnstile widget secret key |
| Secret | `RESEND_API_KEY` | Resend API key |
| Variable | `FORM_WORKER_ENABLED` | `true` |

Then run the "Deploy form worker" workflow. The Turnstile widget must list every address a
form is shown on, and each sender domain must be verified in Resend.

Work happens on `dev`.
