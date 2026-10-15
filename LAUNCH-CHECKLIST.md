# Launch checklist — Skandha Interiors

## Before going live
1. **Domain** — put the real domain in `tools/site.config.json` ("domain"), run `python tools/build.py`, commit, push.
2. **Hosting + HTTPS padlock** — Netlify (drag the folder minus `server/ data/ tools/ local-only/ .git`) or GoDaddy cPanel. Add the domain; turn on the free SSL certificate (Netlify: automatic; cPanel: "SSL/TLS Status" → Run AutoSSL). Open `https://<domain>` and confirm the padlock; `http://` must redirect to `https://`.
3. **Contact form** — on the live site send a real enquiry from your phone; confirm it opens the chat with the message filled in, press Send, and confirm it arrives on +91 93637 77836.
4. **Phone test** — open every page on a real Android and iPhone (Chrome + Safari): menu, product gallery swipe, call links, chat button, form.

## Analytics + Google
- Google Analytics 4: analytics.google.com → create property → copy the Measurement ID (`G-XXXXXXXXXX`) → put it in `tools/site.config.json` as `"ga_id"` → rebuild → push. (Security headers and the privacy policy update automatically.)
- Google Search Console: search.google.com/search-console → add the domain → verify via the DNS record GoDaddy shows → Sitemaps → submit `sitemap.xml`.
- Google Business Profile for the Salem address (biggest local-search win).

## Domain email (e.g. hello@yourdomain)
GoDaddy sells Microsoft 365 / Professional Email, or use Google Workspace. After it exists, put the address in `tools/site.config.json` ("email"), rebuild, push.

## Backups
GitHub already keeps every version (this repo). Also: keep a copy of the folder in Google Drive/OneDrive, and turn on your host's backups (cPanel → Backup; Netlify keeps every deploy).

## WhatsApp link preview
WhatsApp shows the site's `og:image`/title/description (already set on every page, images under 300 KB). It caches previews: after going live, test by sending the link to yourself; if it looks old, add `?v=2` to the link or use Facebook's Sharing Debugger (developers.facebook.com/tools/debug) → "Scrape again".
