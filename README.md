# Skandha Interiors — website

Plain HTML / CSS / JavaScript. No framework, no build step, no external requests (system fonts, all images local).
Everything lives in this folder.

```
skandha interiors/
├─ index.html              single-page site: home, products, process, enquiry form, Q&A
├─ css/styles.css
├─ js/
│  ├─ site-data.js         business details + social links  <-- edit here
│  ├─ products-data.js     19 products from the supplied PDFs (no prices)
│  ├─ form-handler.js      lead form: real server mode + mock mode
│  └─ app.js               slideshow, filters, FAQ, validation, WhatsApp, Instagram pop-up
├─ assets/  logo.png, favicon.png, images/products/*, images/gallery/*  (cropped from the 4 PDFs)
├─ server/server.js        optional Node server (static + lead API + CSRF + rate limit + headers)
└─ data/leads.json         where the optional server stores leads
```

## Run
* **Quickest:** double-click `index.html`. Works offline. The enquiry form runs in **mock mode** (lead saved only in your browser).
* **With the lead API (Node 18+):** `node server/server.js` → open http://localhost:3000 . Leads are appended to `data/leads.json`.
* **Any static host** (Netlify Drop, cPanel `public_html`, Cloudflare Pages): upload the folder **contents except `server/` and `data/`**. Form stays in mock mode until you connect a real endpoint (below).

## Things to edit before going live
1. `js/site-data.js` → paste the client's **Instagram and Facebook page URLs** (must start with `https://`). Until then those icons and the Instagram pop-up stay hidden — they were not supplied.
2. `js/form-handler.js` → to go live on a static host, replace `mockSubmit()` with a `fetch()` to your real endpoint (form service, Google Apps Script, CRM). Payload: `{name,email,phone,message,consent,source}`. Keep HTTPS.
3. `server/server.js` → replace `saveLead()` with email/CRM/database. Run it behind HTTPS (nginx/Caddy/Cloudflare).
4. Add/edit products in `js/products-data.js` (put photos in `assets/images/...`, list them in `images`).

## Security (what is and isn't covered)
* No inline scripts or inline event handlers; strict **Content-Security-Policy** (meta tag in the page + real headers from `server.js`).
* All dynamic text is inserted with `textContent` (XSS-safe); image paths are whitelisted.
* Form: client-side validation, input stripping (`<`, `>`, control characters), honeypot field, 3-per-10-min client limit.
* Server (optional): JSON-only, 10 KB limit, **CSRF double-submit token** (HttpOnly + SameSite=Strict cookie), constant-time compare, per-IP rate limit (5/10 min), server-side validation, only `index.html`, `css/`, `js/`, `assets/` are reachable (`server/`, `data/`, dotfiles return 404), HSTS/nosniff/frame-ancestors/Referrer-Policy/Permissions-Policy headers.
* No API keys, no database, no admin area, no passwords — nothing to leak. In mock mode there is no server, so CSRF/rate-limit are not applicable; real rate limiting must be done by the host/CDN.
* Static hosts: add the same headers via `_headers` (Netlify/Cloudflare) or `.htaccess` (Apache) — copy values from `HEADERS` in `server/server.js`.
* `data/leads.json` holds personal data: keep it out of the public web root and back it up.

## Accessibility
Skip link, landmarks, labelled form fields with inline `role="alert"` errors, keyboard-operable slideshow (← → Esc, focus trap), `aria-pressed` filters, `aria-expanded` FAQ, reduced-motion support, responsive layout.

## Product data
Products, sizes, codes and feature lists come only from the four supplied PDFs. Supplier branding was cropped out of every image. Prices are intentionally not shown.
