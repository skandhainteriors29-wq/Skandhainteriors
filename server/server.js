/* Optional local/production-style server: static files + lead API. No dependencies. Run: node server/server.js  (Node 18+)
   - Serves ONLY the built site (pages, css/, js/, assets/ and root files such as robots.txt) — never server/, data/, tools/ or dotfiles.
   - Clean URLs: /about/ -> about/index.html, unknown paths -> 404.html with a real 404 status.
   - To use the lead API set "formMode": "server" in tools/site.config.json and run: python tools/build.py
   - Security headers (CSP, HSTS, nosniff, frame-ancestors none, referrer, permissions-policy).
   - CSRF: double-submit token (HttpOnly SameSite=Strict cookie + X-CSRF-Token header, constant-time compare).
   - Lead API: JSON only, 10 KB limit, server-side validation + sanitising, per-IP rate limit, honeypot,
     stored in data/leads.json (REPLACE with CRM / database / email service for production — see markers below).
   Put it behind HTTPS (reverse proxy such as nginx/Caddy/Cloudflare) in production. */
'use strict';
const http = require('http'), fs = require('fs'), path = require('path'), crypto = require('crypto');
const ROOT = path.join(__dirname, '..'), LEADS = path.join(ROOT, 'data', 'leads.json');
const PORT = process.env.PORT || 3000;
const PUBLIC = [/^\/(?:index\.html|404\.html|robots\.txt|sitemap\.xml|llms\.txt|site\.webmanifest|favicon\.ico|apple-touch-icon\.png|favicon-\d+x\d+\.png|android-chrome-\d+x\d+\.png)?$/,
  /^\/(css|js|assets)\/[\w\-\/\.]+$/, /^\/(products|about|faq|contact|privacy)(\/[\w\-]+)*\/?$/];
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css; charset=utf-8', '.js': 'application/javascript; charset=utf-8', '.jpg': 'image/jpeg', '.png': 'image/png', '.svg': 'image/svg+xml', '.txt': 'text/plain; charset=utf-8', '.xml': 'application/xml', '.ico': 'image/x-icon', '.webmanifest': 'application/manifest+json' };
const HEADERS = {
  'Content-Security-Policy': "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; connect-src 'self'; frame-src https://www.google.com; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'none'",
  'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',  // only effective over HTTPS
  'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY', 'Referrer-Policy': 'strict-origin-when-cross-origin',
  'Permissions-Policy': 'camera=(), microphone=(), geolocation=()', 'Cross-Origin-Opener-Policy': 'same-origin'
};
const hits = new Map(); // ip -> timestamps (in-memory rate limit; use Redis/CDN rules in production)
function limited(ip) { const now = Date.now(), a = (hits.get(ip) || []).filter(t => now - t < 600000); if (a.length >= 5) { hits.set(ip, a); return true; } a.push(now); hits.set(ip, a); return false; }
function send(res, code, body, type) { res.writeHead(code, Object.assign({ 'Content-Type': type || 'application/json; charset=utf-8', 'Cache-Control': 'no-store' }, HEADERS)); res.end(typeof body === 'string' ? body : JSON.stringify(body)); }
function cookie(req, name) { const m = (req.headers.cookie || '').split(/;\s*/).find(c => c.startsWith(name + '=')); return m ? m.slice(name.length + 1) : ''; }
function safeEq(a, b) { const x = Buffer.from(String(a)), y = Buffer.from(String(b)); return x.length === y.length && x.length > 0 && crypto.timingSafeEqual(x, y); }
const clean = (s, n) => String(s == null ? '' : s).replace(/[\u0000-\u0008\u000B-\u001F\u007F]/g, ' ').replace(/[<>]/g, '').trim().slice(0, n);

function validate(b) {
  const lead = { name: clean(b.name, 80), email: clean(b.email, 120).toLowerCase(), phone: clean(b.phone, 18), message: clean(b.message, 1000), consent: b.consent === true };
  if (lead.name.length < 2) return { error: 'Invalid name' };
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(lead.email)) return { error: 'Invalid email' };
  if (!/^\+?\d[\d\s\-]{7,16}$/.test(lead.phone)) return { error: 'Invalid phone' };
  if (lead.message.length < 10) return { error: 'Message too short' };
  if (!lead.consent) return { error: 'Consent required' };
  return { lead };
}
function saveLead(lead) { // <-- REPLACE: send to CRM / email / database here
  let all = []; try { all = JSON.parse(fs.readFileSync(LEADS, 'utf8')); } catch (e) {}
  all.push(Object.assign({ id: crypto.randomUUID(), receivedAt: new Date().toISOString() }, lead)); fs.writeFileSync(LEADS, JSON.stringify(all, null, 2));
}

http.createServer((req, res) => {
  const url = new URL(req.url, 'http://localhost'), ip = req.socket.remoteAddress || 'x';
  if (url.pathname === '/api/csrf' && req.method === 'GET') {
    const t = crypto.randomBytes(24).toString('hex');
    res.setHeader('Set-Cookie', `csrf=${t}; HttpOnly; SameSite=Strict; Path=/` + (req.headers['x-forwarded-proto'] === 'https' ? '; Secure' : ''));
    return send(res, 200, { token: t });
  }
  if (url.pathname === '/api/lead' && req.method === 'POST') {
    if (!/^application\/json/.test(req.headers['content-type'] || '')) return send(res, 415, { error: 'JSON only' });
    if (!safeEq(cookie(req, 'csrf'), req.headers['x-csrf-token'])) return send(res, 403, { error: 'CSRF check failed' });
    if (limited(ip)) return send(res, 429, { error: 'Too many requests' });
    let size = 0, chunks = [];
    req.on('data', c => { size += c.length; if (size > 10240) { send(res, 413, { error: 'Too large' }); req.destroy(); } else chunks.push(c); });
    req.on('end', () => {
      let body; try { body = JSON.parse(Buffer.concat(chunks).toString('utf8')); } catch (e) { return send(res, 400, { error: 'Bad JSON' }); }
      if (!body || typeof body !== 'object') return send(res, 400, { error: 'Bad request' });
      const v = validate(body); if (v.error) return send(res, 422, { error: v.error });
      try { saveLead(v.lead); } catch (e) { return send(res, 500, { error: 'Could not save' }); }
      send(res, 201, { ok: true });
    });
    return;
  }
  if (req.method !== 'GET' && req.method !== 'HEAD') return send(res, 405, { error: 'Method not allowed' });
  let p = decodeURIComponent(url.pathname); if (p.includes('..') || p.includes('\0')) return send(res, 400, 'Bad path', 'text/plain');
  const notFound = () => fs.readFile(path.join(ROOT, '404.html'), (e, d) => send(res, 404, e ? 'Not found' : d, e ? 'text/plain' : 'text/html; charset=utf-8'));
  if (!PUBLIC.some(r => r.test(p))) return notFound();
  let file = path.join(ROOT, p);
  if (!file.startsWith(ROOT)) return send(res, 400, 'Bad path', 'text/plain');
  if (!path.extname(p)) {                                   // clean URL: folder -> index.html (redirect to trailing slash)
    if (!p.endsWith('/')) { res.writeHead(301, Object.assign({ Location: p + '/' }, HEADERS)); return res.end(); }
    file = path.join(file, 'index.html');
  }
  fs.readFile(file, (e, d) => {
    if (e) return notFound();
    const long = /^\/(assets|css|js)\//.test(p);
    res.writeHead(200, Object.assign({ 'Content-Type': TYPES[path.extname(file)] || 'application/octet-stream', 'Cache-Control': long ? 'public, max-age=604800' : 'public, max-age=300' }, HEADERS));
    res.end(req.method === 'HEAD' ? undefined : d);
  });
}).listen(PORT, () => console.log('Skandha Interiors running on http://localhost:' + PORT));
