// Form handler for the static sites in this repository.
// A site's form posts here in the background (fetch) and gets a JSON answer.
// We check where the request comes from, verify the Turnstile token, drop honeypot hits,
// email the message to the site's office address and send the visitor a short
// confirmation in their language.

/** One entry per site. `hosts` are the addresses the form may be shown on. */
const SITES = {
  'pelete.md': {
    name: 'Pelete.md',
    url: 'https://pelete.md',
    to: 'info@landresource.md',
    from: 'Pelete.md <website@landresource.md>',
    hosts: ['pelete.md', 'www.pelete.md', 'aventurine-tech.github.io'],
    color: '#e2541b',
  },
  'landresource.md': {
    name: 'Land Resource',
    url: 'https://landresource.md',
    to: 'info@landresource.md',
    from: 'Land Resource <website@landresource.md>',
    hosts: ['landresource.md', 'www.landresource.md', 'aventurine-tech.github.io'],
    color: '#1c9547',
  },
  'bestlab.md': {
    name: 'BestLab',
    url: 'https://bestlab.md',
    to: 'info@bestlab.md',
    from: 'BestLab <website@bestlab.md>',
    hosts: ['bestlab.md', 'www.bestlab.md', 'aventurine-tech.github.io'],
    color: '#05a84b',
    allowEmailOnly: true,
  },
};

const LIMITS = { name: 120, company: 160, phone: 40, email: 200, product: 120, quantity: 20, town: 120, message: 5000 };

/** Confirmation email sent to the visitor. It never repeats what they typed,
 *  so the form can't be used to send someone else arbitrary text. */
const CONFIRM = {
  ro: {
    subject: (site) => `Am primit mesajul dumneavoastră | ${site}`,
    hello: (name) => `Bună ziua, ${name},`,
    body: [
      'Vă mulțumim că ne-ați scris. Am primit mesajul dumneavoastră și vă vom răspunde în cel mai scurt timp.',
      'Dacă doriți să adăugați ceva, răspundeți direct la acest email.',
    ],
    sign: (site) => `Cu stimă,\nEchipa ${site}`,
  },
  ru: {
    subject: (site) => `Мы получили ваше сообщение | ${site}`,
    hello: (name) => `Здравствуйте, ${name}!`,
    body: [
      'Спасибо, что написали нам. Мы получили ваше сообщение и ответим в ближайшее время.',
      'Если хотите что-то добавить, просто ответьте на это письмо.',
    ],
    sign: (site) => `С уважением,\nкоманда ${site}`,
  },
};

const escapeHtml = (s) =>
  s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

function confirmation(lang, name, site) {
  const c = CONFIRM[lang] ?? CONFIRM.ro;
  const paragraphs = [c.hello(name), ...c.body, c.sign(site.name)];
  const text = `${paragraphs.join('\n\n')}\n\n${site.url}`;
  const html = `<!doctype html><html><body style="margin:0;padding:24px;background:#faf6f0;font-family:Arial,Helvetica,sans-serif;color:#1b1714">
<div style="max-width:560px;margin:0 auto;background:#fff;border-radius:12px;overflow:hidden;border:1px solid #e8dfd3">
<div style="background:#17120f;border-bottom:4px solid ${site.color};padding:18px 24px;color:#fff;font-size:20px;font-weight:bold">${escapeHtml(site.name)}</div>
<div style="padding:24px;font-size:15px;line-height:1.55">
${paragraphs.map((p) => `<p style="margin:0 0 14px">${escapeHtml(p).replace(/\n/g, '<br>')}</p>`).join('\n')}
</div>
<div style="padding:14px 24px;border-top:1px solid #e8dfd3;font-size:13px;color:#7a7068"><a href="${site.url}" style="color:${site.color}">${site.url.replace(/^https:\/\//, '')}</a></div>
</div></body></html>`;
  return { subject: c.subject(site.name), text, html };
}

async function sendEmail(env, payload) {
  const res = await fetch('https://api.resend.com/emails', {
    method: 'POST',
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  }).catch(() => null);
  if (res && !res.ok) console.log(JSON.stringify({ resend: res.status, detail: (await res.text()).slice(0, 300) }));
  return Boolean(res && res.ok);
}

/** Server-side Turnstile check (siteverify). Fails closed: a missing secret, a
 *  missing token, a network error or a token issued on another site all reject. */
async function verifyTurnstile(env, form, request, hosts) {
  if (!env.TURNSTILE_SECRET) return { ok: false, reason: 'missing-secret' };
  const token = String(form.get('cf-turnstile-response') ?? '');
  if (!token || token.length > 2048) return { ok: false, reason: 'missing-token' };

  const body = new URLSearchParams({ secret: env.TURNSTILE_SECRET, response: token });
  const ip = request.headers.get('CF-Connecting-IP');
  if (ip) body.set('remoteip', ip);

  const result = await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body })
    .then((r) => r.json())
    .catch(() => null);
  if (!result) return { ok: false, reason: 'siteverify-unreachable' };
  if (!result.success) return { ok: false, reason: (result['error-codes'] ?? []).join(',') || 'failed' };
  if (!hosts.includes(result.hostname)) return { ok: false, reason: `hostname:${result.hostname}` };
  return { ok: true };
}

/** The browser origin, if it is one of the addresses any site's form may be shown on. */
function allowedOrigin(request) {
  const origin = request.headers.get('Origin') ?? '';
  let host = '';
  try {
    host = new URL(origin).hostname;
  } catch {
    return '';
  }
  return Object.values(SITES).some((s) => s.hosts.includes(host)) ? origin : '';
}

export default {
  async fetch(request, env, ctx) {
    const origin = allowedOrigin(request);
    const cors = origin ? { 'Access-Control-Allow-Origin': origin, Vary: 'Origin' } : {};
    const json = (status, body) =>
      new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json', ...cors } });

    if (request.method === 'OPTIONS') {
      return new Response(null, {
        status: 204,
        headers: { ...cors, 'Access-Control-Allow-Methods': 'POST', 'Access-Control-Allow-Headers': 'Accept', 'Access-Control-Max-Age': '86400' },
      });
    }
    if (request.method !== 'POST') {
      return new Response('Method not allowed', { status: 405, headers: { Allow: 'POST' } });
    }

    let form;
    try {
      form = await request.formData();
    } catch {
      return json(400, { success: false, reason: 'invalid' });
    }

    const key = String(form.get('site') ?? '');
    const site = Object.hasOwn(SITES, key) ? SITES[key] : null;
    if (!site) return json(400, { success: false, reason: 'invalid' });

    // Honeypot: real people never see or fill this field. Pretend it worked.
    if (form.get('website')) return json(200, { success: true });

    const verify = await verifyTurnstile(env, form, request, site.hosts);
    if (!verify.ok) {
      console.log(JSON.stringify({ turnstile: 'rejected', site: key, reason: verify.reason }));
      return json(403, { success: false, reason: 'captcha' });
    }

    const f = {};
    for (const [field, max] of Object.entries(LIMITS)) {
      f[field] = String(form.get(field) ?? '').trim().slice(0, max);
    }
    const lang = Object.hasOwn(CONFIRM, form.get('lang')) ? form.get('lang') : 'ro';
    const oneLine = (s) => s.replace(/[\r\n]+/g, ' ');
    const emailOk = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(f.email);
    const phoneOk = (f.phone.match(/\d/g) ?? []).length >= 6;
    // A name and a phone number are enough; the email is optional. A site whose form
    // has one free "contact" field (allowEmailOnly) may send an email address instead.
    const reachable = phoneOk || (site.allowEmailOnly && emailOk && !f.phone);
    if (!f.name || !reachable || (f.email && !emailOk)) return json(422, { success: false, reason: 'invalid' });

    const text = [
      `Mesaj din formularul de pe ${site.name}`,
      '',
      `Nume: ${oneLine(f.name)}`,
      ...(f.company ? [`Companie: ${oneLine(f.company)}`] : []),
      `Telefon: ${oneLine(f.phone) || '-'}`,
      `Email: ${f.email || '-'}`,
      `Produs: ${oneLine(f.product) || '-'}`,
      ...(f.quantity ? [`Cantitate (tone): ${oneLine(f.quantity)}`] : []),
      ...(f.town ? [`Localitate: ${oneLine(f.town)}`] : []),
      `Limba site-ului: ${lang}`,
      '',
      f.message || '(fără mesaj)',
    ].join('\n');

    const ok = await sendEmail(env, {
      from: site.from,
      to: [site.to],
      ...(f.email ? { reply_to: f.email } : {}),
      subject: oneLine(`Cerere de ofertă: ${f.name} (${f.phone || f.email})`),
      text,
    });
    if (!ok) return json(502, { success: false, reason: 'error' });

    // Confirmation to the visitor; a failure here must not lose the message above.
    if (f.email) {
      const c = confirmation(lang, oneLine(f.name), site);
      const confirm = sendEmail(env, { from: site.from, to: [f.email], reply_to: site.to, ...c });
      if (ctx && ctx.waitUntil) ctx.waitUntil(confirm);
      else await confirm;
    }

    return json(200, { success: true });
  },
};
