# Skandha Interiors — website

Static multi-page site (plain HTML / CSS / JS, no framework, no runtime dependencies, no external requests).
Pages are generated from one script so titles, canonical tags, schema, sitemap and share images always stay in sync.

## Structure
```
/                         home                      /products/                all products
/products/<collection>/   4 collection pages        /products/<collection>/<product>/   19 product pages
/about/  /faq/  /contact/  /privacy/                404.html  (custom 404)
robots.txt  sitemap.xml  llms.txt  site.webmanifest  favicon.ico  apple-touch-icon.png
css/styles.css   js/site.min.js (single minified bundle, no source maps)   assets/ (logo, images, og/ share images)
tools/   build.py + site.config.json + data/products.json + js-src/   <- the editable sources
server/  optional Node server        data/  leads store for that server
```
Edit **tools/**, then run `python tools/build.py` to regenerate the site (needs Python 3 + Pillow; optional `terser` for JS minification).

## Set the real domain (do this first)
`tools/site.config.json` → `"domain"`. It is used for canonical tags, share-image URLs, structured data, sitemap.xml, robots.txt and llms.txt.
Currently `https://www.skandhainteriors.com` — change it if the GoDaddy domain differs, then re-run `python tools/build.py`.

## Put it online on the GoDaddy domain
* **Netlify / Cloudflare Pages / GitHub Pages (free):** upload or connect this folder (the `server/`, `data/` and `tools/` folders are not needed). Add the domain in the host's dashboard, then in GoDaddy → DNS add the records the host shows. HTTPS is automatic. `_headers` applies the security headers on Netlify/Cloudflare.
* **GoDaddy cPanel hosting:** upload everything except `server/`, `data/`, `tools/` into `public_html`. `.htaccess` forces HTTPS, serves `404.html` and sets the security headers.
* Then submit `https://<domain>/sitemap.xml` in Google Search Console and add the Google Business Profile for the Salem address.

## Enquiry form
`"formMode": "whatsapp"` (default): the form validates, then opens a pre-filled chat to the business number; the visitor presses Send. Works on any static host, no backend.
`"formMode": "server"`: posts to `server/server.js` (CSRF token, rate limit, validation, saved to `data/leads.json`); replace `saveLead()` there with email/CRM. Rebuild after changing the mode.

## Run locally
`node server/server.js` → http://localhost:3000 (clean URLs, real 404, security headers). Opening files by double-click does not work because links are root-relative (`/products/...`).

## Adding products
Add an entry to `tools/data/products.json` (images go in `assets/images/...`), run `python tools/build.py`. The product page, collection listing, sitemap, llms.txt, schema and share image are created automatically.

## SEO / GEO included
Unique title + description per page, one H1, canonical, breadcrumbs (visible + BreadcrumbList), LocalBusiness (HomeGoodsStore) + WebSite + Product + CollectionPage + FAQPage schema, Open Graph/Twitter share image for every page, alt text on every image, `llms.txt`, favicon set + manifest, internal links between pages.

## Security
Strict CSP (no inline scripts), security headers (`_headers`, `.htaccess`, `server.js`), XSS-safe DOM code, honeypot, client + server validation, optional CSRF/rate-limited API, private folders blocked. No keys, passwords, database or admin area.
