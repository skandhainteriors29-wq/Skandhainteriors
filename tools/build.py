#!/usr/bin/env python3
"""Skandha Interiors — static site generator.
Reads tools/site.config.json + tools/data/products.json and writes every page, sitemap.xml, robots.txt, llms.txt,
favicons, share images and the minified JS bundle into the site root.
Run:  python tools/build.py        (needs Python 3 + Pillow; optional: terser for JS minification)
Change the domain (or anything else in site.config.json) and just re-run it."""
import json, os, re, shutil, subprocess, sys, datetime, html
from urllib.parse import quote
from PIL import Image, ImageDraw, ImageFont

TOOLS = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(TOOLS)
CFG = json.load(open(os.path.join(TOOLS, 'site.config.json'), encoding='utf-8'))
DATA = json.load(open(os.path.join(TOOLS, 'data', 'products.json'), encoding='utf-8'))
PRODUCTS = DATA['products']
for _p in PRODUCTS:   # schema: Product { id, name, colours[], slideImages[], description?, price? }  (no prices are shown on the site)
    _p['images'] = _p.get('slideImages') or _p['images']
    _p['colours'] = _p.get('colours') or []
    _p['colourImages'] = _p.get('colourImages') or []   # one photo per colour, parallel to colours[]; shown when a colour is chosen
    _p['gallery'] = [i for i in _p['images'] if i not in _p['colourImages']] or _p['images'][:1]
    if not _p.get('code'):
        _n = len(_p['colours']); _p['code'] = '%d designs' % _n if _n > 1 else (_p['colours'][0] if _n == 1 else _p['material'])
DOMAIN = CFG['domain'].rstrip('/'); NAME = CFG['name']; TODAY = datetime.date.today().isoformat()
esc = lambda s: html.escape(str(s), quote=True)

def W(rel, content):
    p = os.path.join(ROOT, rel); os.makedirs(os.path.dirname(p) or ROOT, exist_ok=True)
    with open(p, 'w', encoding='utf-8', newline='\n') as f: f.write(content)

# ---------------------------------------------------------------- categories & slugs
SEGS = {'interior': dict(name='Interior Products', short='Interior', path='/products/interior/'), 'exterior': dict(name='Exterior Products', short='Exterior', path='/products/exterior/')}
P_ = 'assets/images/products/'
# One flat level of product-type categories directly under Interior / Exterior (no combined or nested categories).
# (key, segment, slug, name, short line, intro, hero image, hero alt)
_CAT_ROWS = [
 ('wall', 'interior', 'wall-panels', 'Wall Panels', 'PVC fluted and WPC wall panels', 'Fluted PVC and WPC wall panels for living rooms, TV walls, bedrooms and offices.', P_ + 'pvc-fluted-panels-gold-line-walnut.jpg', 'Walnut fluted wall panel with gold lines'),
 ('louvers', 'interior', 'louvers', 'Louvers', 'Charcoal panels and coloured louvers', 'Charcoal panels and louvers in over 140 wood, stone, marble, metallic and solid colours.', 'assets/images/products/groove-panel-9ft-1.jpg', 'Living room wall finished with charcoal groove panels'),
 ('pu', 'interior', 'pu-panels', 'PU Panels', 'Lightweight stone-effect panels', 'Lightweight PU stone-effect panels in 12 designs, including mirror-inlay styles.', P_ + 'pu-panels-feather-dark-grey.jpg', 'Living room wall finished with dark grey PU feather panels'),
 ('3d', 'interior', '3d-panels', '3D Panels', 'Sculpted 3D PVC wall panels', 'Sculpted 3D PVC wall panels, with or without acrylic inlay, including golden and platina tiles.', P_ + '3d-pvc-panels-dome.jpg', 'White and gold dome 3D wall panels'),
 ('7d', 'interior', '7d-panels', '7D Panels', 'Fluted artwork panels', 'Full-wall artwork printed on fluted louvers: spiritual, nature and abstract designs.', P_ + 'pvc-7d-fluted-panels-golden-buddha-meditation.jpg', 'Golden Buddha artwork on a 7D fluted panel'),
 ('metallic', 'interior', 'metallic-panels', 'Metallic Panels', 'Brushed metallic PVC panels', 'Heavy PVC panels with a brushed metallic finish for columns, lobbies and offices.', P_ + 'pvc-heavy-metallic-panels-room-1.jpg', 'Office corridor with metallic panel columns'),
 ('pastel', 'interior', 'pastel-panels', 'Pastel Panels', 'Soft pastel fluted WPC panels', 'Pastel fluted WPC panels in five soft colours for feature walls.', 'assets/images/gallery/pastel-room.jpg', 'Living room with pastel fluted wall panels'),
 ('marble', 'interior', 'marble-sheets', 'Marble Sheets', 'UV marble, gold foil and metal sheets', 'Self-adhesive UV marble sheets, gold foil sheets and metal colour sheets for walls and columns.', P_ + 'uv-marble-sheet-gold-foil-silver-silk-wave.jpg', 'Dining room wall finished with a silver and gold UV marble sheet'),
 ('mosaic', 'interior', 'mosaic', 'Mosaic', 'Mirror and acrylic mosaic tiles', 'Self-adhesive mirror and acrylic mosaic tiles in silver, gold, rose gold and copper.', P_ + 'glass-mosaic-tiles-gold-diamond-mirror.jpg', 'Living room with gold diamond mirror tiles'),
 ('ceiling', 'interior', 'ceiling-panels', 'Ceiling Panels', '3D ceiling tiles, baffles and soffits', 'Embossed 3D ceiling tiles, linear PVC baffles and wood-finish soffit panels.', P_ + '3d-ceiling-pvc-panels-room-1.jpg', 'Dining room ceiling finished with dark and gold 3D ceiling tiles'),
 ('plants', 'interior', 'artificial-plants', 'Artificial Plants', 'Plants, tall trees and bonsai', 'Lifelike artificial plants and trees for homes, offices, hotels and showrooms, with the height of every design listed.', P_ + 'artificial-plants-agrt-1005.jpg', 'Artificial plant in a black pot'),
 ('partition', 'interior', 'partition-panels', 'Partition Panels', 'Interlocking partition panels', 'Interlocking partition panels for office cabins, meeting rooms and room dividers.', P_ + 'partition-panels-room-2.jpg', 'Office cabin built with wood-finish partition panels'),
 ('tubes', 'interior', 'wpc-hollow-tubes', 'WPC Hollow Tubes', 'Tubes for partitions and jaali screens', 'WPC hollow tubes for room partitions, jaali screens, feature walls and ceiling baffles.', P_ + 'wpc-hollow-tube-room-1.jpg', 'Room partition made with WPC hollow tubes'),
 ('upvc', 'interior', 'upvc-profiles', 'UPVC Profiles', 'Furniture boards for kitchens and wardrobes', 'Water-proof, termite-proof UPVC boards for kitchens, wardrobes, TV units and wall cladding.', P_ + 'upvc-profile-golden-walnut-grain.jpg', 'Golden walnut grain UPVC profile board'),
 ('mouldings', 'interior', 'mouldings', 'Mouldings', 'Even and Classic wall mouldings', 'Paintable wall mouldings for panelled walls, doors and cabinets.', P_ + 'wall-mounting-room-2.jpg', 'Red panelled accent wall made with wall mouldings'),
 ('wallpaper', 'interior', 'wallpaper', 'Wallpaper', 'Designer silk wallpaper', 'Designer silk wallpaper with floral, leaf and abstract patterns and gold highlights.', 'assets/images/products/designer-wallpaper-1.jpg', 'Designer wallpaper on a feature wall'),
 ('carpet', 'interior', 'carpets', 'Carpets', 'Wall-to-wall loop pile carpets', 'Solution-dyed wall-to-wall carpets in five patterns and 25 colours.', P_ + 'carpet-collection-fort-blue.jpg', 'Blue patterned loop pile carpet'),
 ('hpl', 'exterior', 'hpl-panels', 'HPL Panels', 'Exterior grade compact laminate', 'Exterior grade HPL compact laminate panels for facades and cladding, in wood, stone, marble and solid colours.', P_ + 'hpl-panels-castano-walnut.jpg', 'Castano walnut HPL exterior panel'),
 ('cladding', 'exterior', 'exterior-panels', 'Exterior Cladding', 'Composite louvers, boards and trims', 'Composite exterior cladding louvers, siding boards and L-profile trims in natural timber finishes.', 'assets/images/products/cladding-louvers-xl-1.jpg', 'House facade finished with timber-look exterior cladding'),
 ('wpcext', 'exterior', 'wpc-exterior', 'WPC Exterior', 'WPC exterior louvre panels', 'WPC exterior louvre panels for facades, elevations and outdoor feature walls.', 'assets/images/gallery/wpc-exterior-house.jpg', 'House exterior finished with WPC louvre panels'),
 ('grass', 'exterior', 'artificial-grass', 'Artificial Grass', 'Turf in four pile heights', 'Artificial grass in 25, 35, 40 and 50 mm pile heights for lawns, terraces and balconies.', P_ + 'artificial-grass-room-1.jpg', 'Garden lawn finished with artificial grass'),
 ('vgarden', 'exterior', 'vertical-garden', 'Vertical Garden', 'Green wall mats and trellis', 'Artificial vertical garden mats, half panels and trellis for green walls.', P_ + 'vertical-garden-cover.jpg', 'Green wall with wooden slats and lights, made with artificial vertical garden mats'),
]
CATS = []
for _k, _s, _slug, _n, _short, _intro, _hero, _alt in _CAT_ROWS:
    _t = 'Shop %s in Salem' % _n
    _d = '%s in Salem: %s Delivered across India by Skandha Interiors.' % (_n, _intro[0].lower() + _intro[1:])
    if len(_d) > 160: _d = '%s in Salem: %s' % (_n, _intro[0].lower() + _intro[1:])
    if len(_d) > 160: _d = _d[:157].rsplit(' ', 1)[0] + '…'
    CATS.append(dict(key=_k, seg=_s, slug=_slug, name=_n, short=_short, title=_t, h1=_n, desc=_d, intro=_intro, hero=_hero, alt=_alt))
CAT = {c['key']: c for c in CATS}
for p in PRODUCTS:
    c = CAT[p['category']]; p['cat'] = c
    p['slug'] = p['id']
    p['path'] = '/products/%s/%s/' % (c['slug'], p['slug'])
    p['catpath'] = '/products/%s/' % c['slug']; p['seg'] = c['seg']; p['segpath'] = SEGS[c['seg']]['path']

# ---------------------------------------------------------------- images
def base(path): return os.path.basename(path)
import functools
@functools.lru_cache(maxsize=None)
def dims(rel):
    with Image.open(os.path.join(ROOT, rel)) as im: return im.size
def make_variant(src_rel, folder, width, q):
    out = 'assets/images/%s/%s' % (folder, base(src_rel)); op = os.path.join(ROOT, out)
    os.makedirs(os.path.dirname(op), exist_ok=True)
    if os.path.exists(op) and os.path.getmtime(op) >= os.path.getmtime(os.path.join(ROOT, src_rel)): return out   # up to date
    with Image.open(os.path.join(ROOT, src_rel)) as im:
        im = im.convert('RGB'); w, h = im.size
        if w > width: im = im.resize((width, round(h * width / w)), Image.LANCZOS)
        im.save(op, 'JPEG', quality=q, optimize=True, progressive=True)
    return out
VARS = {}
HERO_SET = {'assets/images/gallery/hero-maroon-panelled-living.jpg', 'assets/images/gallery/hero-green-wall-reception.jpg', 'assets/images/gallery/hero-wood-baffle-ceiling.jpg'}
all_src = set(i for p in PRODUCTS for i in p['gallery']) | set(c['hero'] for c in CATS) | {'assets/images/products/uv-marble-sheet-gold-foil-silver-silk-wave.jpg', 'assets/images/gallery/pastel-room.jpg', 'assets/images/gallery/wpc-exterior-house.jpg'} | HERO_SET
for s in sorted(all_src):
    VARS[s] = dict(card=make_variant(s, 'cards', 640, 80), thumb=make_variant(s, 'thumbs', 160, 76))
@functools.lru_cache(maxsize=None)
def swatch_img(src_rel, size=280, folder='dz'):   # square tile of a design photo for the design grid and strip
    out = 'assets/images/%s/%s' % (folder, base(src_rel)); op = os.path.join(ROOT, out); os.makedirs(os.path.dirname(op), exist_ok=True)
    if os.path.exists(op) and os.path.getmtime(op) >= max(os.path.getmtime(os.path.join(ROOT, src_rel)), os.path.getmtime(__file__)): return out
    from PIL import ImageChops
    with Image.open(os.path.join(ROOT, src_rel)) as im:
        im = im.convert('RGB')
        bb = ImageChops.difference(im, Image.new('RGB', im.size, (255, 255, 255))).convert('L').point(lambda v: 255 if v > 24 else 0).getbbox()
        if bb: im = im.crop(bb)                                   # drop white page margins
        w, h = im.size; b = base(src_rel)
        if b.startswith(('pastel-fluted-panel', 'wpc-exterior-panel', 'wpc-hollow-tube')): im = im.crop((0, 0, int(w * 0.3), h)); w, h = im.size   # first panel of a product sheet
        room = b.startswith(('uv-marble', 'glass-mosaic', 'pu-panels', '3d-pvc-panels'))   # photos of a whole room: take the wall
        s = int(min(w, h) * (0.5 if room else 0.8)); cx, cy = w // 2, int(h * ((0.22 if b.startswith('glass-mosaic') else 0.3) if room else 0.45))
        x0 = max(0, min(w - s, cx - s // 2)); y0 = max(0, min(h - s, cy - s // 2))
        im.crop((x0, y0, x0 + s, y0 + s)).resize((size, size), Image.LANCZOS).save(op, 'JPEG', quality=74, optimize=True, progressive=True)
    return out
def imgtag(rel, alt, cls='', lazy=True, variant=None):
    r = VARS[rel][variant] if variant else rel; w, h = dims(r)
    return '<img%s src="/%s" alt="%s" width="%d" height="%d"%s>' % (' class="%s"' % cls if cls else '', r, esc(alt), w, h, ' loading="lazy" decoding="async"' if lazy else '')

# ---------------------------------------------------------------- favicons + share images
LOGO = Image.open(os.path.join(ROOT, 'assets', 'logo.png')).convert('RGBA')
def favicons():
    LOGO.resize((256, 256), Image.LANCZOS).save(os.path.join(ROOT, 'favicon.ico'), sizes=[(16, 16), (32, 32), (48, 48)])
    for n, s in (('favicon-32x32.png', 32), ('favicon-16x16.png', 16), ('android-chrome-192x192.png', 192), ('android-chrome-512x512.png', 512)):
        LOGO.resize((s, s), Image.LANCZOS).save(os.path.join(ROOT, n), optimize=True)
    ap = Image.new('RGB', (180, 180), '#FAF8F4'); lg = LOGO.resize((150, 150), Image.LANCZOS); ap.paste(lg, (15, 15), lg); ap.save(os.path.join(ROOT, 'apple-touch-icon.png'), optimize=True)
favicons()
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'; SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(p, s):
    try: return ImageFont.truetype(p, s)
    except Exception: return ImageFont.load_default()
def cover(im, w, h, cy=0.5):
    r = max(w / im.width, h / im.height); im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
    x = (im.width - w) // 2; y = round((im.height - h) * cy); return im.crop((x, y, x + w, y + h))
def band(canvas, title, sub):
    d = ImageDraw.Draw(canvas, 'RGBA'); d.rectangle((0, 470, 1200, 630), fill=(7, 18, 56, 235))
    lg = LOGO.resize((96, 96), Image.LANCZOS); canvas.paste(lg, (48, 502), lg)
    d.text((170, 506), title, font=font(SERIF, 38), fill='#FFFFFF'); d.text((170, 560), sub, font=font(SANS, 24), fill='#B8C7EA')
def save_og(c, out):
    op = os.path.join(ROOT, out); os.makedirs(os.path.dirname(op), exist_ok=True); c.save(op, 'JPEG', quality=84, optimize=True, progressive=True)
def og_cover(out, src, title, sub, cy=0.5):
    with Image.open(os.path.join(ROOT, src)) as im: c = cover(im.convert('RGB'), 1200, 630, cy)
    band(c, title, sub); save_og(c, out)
def og_product(out, src, title, sub):
    c = Image.new('RGB', (1200, 630), '#F1EEE7')
    with Image.open(os.path.join(ROOT, src)) as im:
        im = im.convert('RGB'); r = min(640 / im.width, 560 / im.height); im = im.resize((round(im.width * r), round(im.height * r)), Image.LANCZOS)
        c.paste(im, (40 + (640 - im.width) // 2, (630 - im.height) // 2))
    d = ImageDraw.Draw(c); d.rectangle((720, 0, 1200, 630), fill='#0A1B4D')
    lg = LOGO.resize((84, 84), Image.LANCZOS); c.paste(lg, (760, 60), lg)
    d.text((760, 170), 'SKANDHA INTERIORS', font=font(SANS, 22), fill='#8FB6F5')
    lines, cur = [], ''
    for w_ in title.split():
        t = (cur + ' ' + w_).strip()
        if d.textlength(t, font=font(SERIF, 40)) > 400 and cur: lines.append(cur); cur = w_
        else: cur = t
    lines.append(cur)
    for i, l in enumerate(lines[:4]): d.text((760, 220 + i * 54), l, font=font(SERIF, 40), fill='#FFFFFF')
    d.text((760, 540), sub, font=font(SANS, 22), fill='#B8C7EA'); save_og(c, out)
og_cover('assets/og/home.jpg', 'assets/images/gallery/hero-maroon-panelled-living.jpg', NAME, 'Interior & Exterior Products  |  All India Delivery', 0.35)
og_cover('assets/og/products.jpg', 'assets/images/gallery/pastel-room.jpg', 'Product range', 'Wall, ceiling, exterior and garden', 0.4)
og_cover('assets/og/about.jpg', 'assets/images/gallery/wpc-exterior-house.jpg', 'About ' + NAME, 'Salem, Tamil Nadu', 0.4)
og_cover('assets/og/contact.jpg', 'assets/images/gallery/pastel-room.jpg', 'Contact ' + NAME, 'Dadagapatty, Salem', 0.4)
og_cover('assets/og/faq.jpg', 'assets/images/products/wall-mounting-room-2.jpg', 'Questions and answers', NAME, 0.3)
for c in CATS: og_cover('assets/og/%s.jpg' % c['slug'], c.get('og', c['hero']), c['name'], NAME + '  |  Salem', 0.4)
for p in PRODUCTS: og_product('assets/og/%s.jpg' % p['slug'], p['images'][0], p['name'], p['cat']['name'])

# ---------------------------------------------------------------- icons (inline SVG, no external files)
WA_PATH = 'M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.3-.15-1.263-.465-2.403-1.485-.888-.795-1.484-1.77-1.66-2.07-.174-.3-.019-.465.13-.615.136-.135.301-.345.451-.52.146-.181.194-.301.297-.497.1-.21.05-.375-.025-.524-.075-.15-.672-1.62-.922-2.206-.24-.584-.487-.51-.672-.51-.172-.015-.371-.015-.571-.015-.2 0-.523.074-.797.359-.273.3-1.045 1.02-1.045 2.475s1.07 2.865 1.219 3.075c.149.18 2.095 3.195 5.076 4.483.709.3 1.263.489 1.694.626.712.226 1.36.194 1.872.118.571-.085 1.758-.719 2.006-1.413.248-.695.248-1.29.173-1.414-.074-.123-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z'
SVG_WA = '<svg class="ico" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="%s"/></svg>' % WA_PATH
SVG_IG = '<svg class="ico" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true" focusable="false"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.4" cy="6.6" r=".6" fill="currentColor"/></svg>'
SVG_FB = '<svg class="ico" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true" focusable="false"><path d="M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.6-1.5h1.5V4.4c-.3 0-1.2-.1-2.2-.1-2.3 0-3.9 1.4-3.9 4v2.2H8v3h2.5V21h3z"/></svg>'
def wa_url(msg): return 'https://wa.me/%s?text=%s' % (CFG['wa'], quote(msg, safe=''))
WA_DEFAULT = wa_url('Hi Skandha Interiors, I would like to enquire about your products.')
def socials(extra=''):
    s = CFG['social']; out = ['<div class="social-list%s" aria-label="Social media">' % extra]
    if s.get('instagram'): out.append('<a class="soc soc-ig" href="%s" target="_blank" rel="noopener noreferrer" aria-label="%s on Instagram" title="Instagram">%s</a>' % (esc(s['instagram']), NAME, SVG_IG))
    if s.get('facebook'): out.append('<a class="soc soc-fb" href="%s" target="_blank" rel="noopener noreferrer" aria-label="%s on Facebook" title="Facebook">%s</a>' % (esc(s['facebook']), NAME, SVG_FB))
    out.append('<a class="soc soc-wa" href="%s" target="_blank" rel="noopener noreferrer" aria-label="Chat with %s on WhatsApp" title="WhatsApp">%s</a>' % (esc(WA_DEFAULT), NAME, SVG_WA))
    out.append('</div>'); return ''.join(out)

# ---------------------------------------------------------------- shared layout
GA = CFG.get('ga_id', '').strip()     # optional GA4 measurement ID loaded directly, e.g. G-ABCDE12345 (empty = off). Not needed when GA4 runs inside GTM.
GTM = CFG.get('gtm_id', '').strip()   # optional Google Tag Manager container ID, e.g. GTM-ABC1234 (empty = off). Copy it from tagmanager.google.com.
if GA and not re.fullmatch(r'G-[A-Z0-9]{6,12}', GA): sys.exit('ga_id must look like G-XXXXXXXXXX')
if GTM and not re.fullmatch(r'GTM-[A-Z0-9]{4,10}', GTM): sys.exit('gtm_id must look like GTM-XXXXXXX')
# Google domains allowed by the CSP. Taken from Google's "Using Google Tag Manager with a Content Security Policy" guide
# (GTM, GA4, Google Ads conversion/remarketing, Tag Assistant preview mode). No 'unsafe-inline' or 'unsafe-eval':
# the GTM loader is an external file (/js/gtm-init.js), so no inline script is needed.
G_SCRIPT = ('https://www.googletagmanager.com https://*.googletagmanager.com https://tagmanager.google.com https://tagassistant.google.com '
            'https://www.google-analytics.com https://ssl.google-analytics.com https://www.googleadservices.com https://googleads.g.doubleclick.net https://www.google.com')
G_STYLE = 'https://www.googletagmanager.com https://tagmanager.google.com https://fonts.googleapis.com'            # Tag Assistant preview UI
G_FONT = 'https://fonts.gstatic.com'
G_IMG = ('https://*.google-analytics.com https://*.googletagmanager.com https://ssl.gstatic.com https://www.gstatic.com '
         'https://googleads.g.doubleclick.net https://*.g.doubleclick.net https://td.doubleclick.net https://www.googleadservices.com '
         'https://www.google.com https://www.google.co.in')
G_CONNECT = ('https://*.google-analytics.com https://*.analytics.google.com https://*.googletagmanager.com https://tagassistant.google.com '
             'https://www.google.com https://google.com https://www.google.co.in https://googleads.g.doubleclick.net https://*.g.doubleclick.net '
             'https://pagead2.googlesyndication.com https://www.googleadservices.com')
G_FRAME = 'https://www.googletagmanager.com https://tagassistant.google.com https://td.doubleclick.net https://bid.g.doubleclick.net'
def csp(headers=False):
    sc = "'self' " + G_SCRIPT
    return ("default-src 'self'; script-src %s; script-src-elem %s; style-src 'self' %s; font-src 'self' data: %s; img-src 'self' data: %s; connect-src 'self' %s; "
            "frame-src https://www.google.com %s; object-src 'none'; base-uri 'self'; form-action 'self'%s") % (sc, sc, G_STYLE, G_FONT, G_IMG, G_CONNECT, G_FRAME, "; frame-ancestors 'none'" if headers else '')
CSP = csp()
NAV = [('/', 'Home'), ('/about/', 'About'), ('/products/interior/', 'Interior'), ('/products/exterior/', 'Exterior'), ('/products/', 'All products'), ('/faq/', 'FAQ'), ('/contact/', 'Contact')]
EMAIL = CFG.get('email', '').strip()
EMAIL_LI = ('<li><b>Email</b><span><a href="mailto:%s">%s</a></span></li>' % (esc(EMAIL), esc(EMAIL))) if EMAIL else ''
ADDR_TEXT = '%s, %s – %s, %s' % (CFG['street'], CFG['city'], CFG['postal'], CFG['region'])
def _menu_data(seg):
    return [(c, [p for p in PRODUCTS if p['category'] == c['key']]) for c in CATS if c['seg'] == seg and any(p['category'] == c['key'] for p in PRODUCTS)]
def _dd(seg):   # desktop drop-down: every category of one side with its products
    cols = ''.join('<div class="dd-col"><a class="dd-cat" href="/products/%s/">%s</a><ul>%s</ul></div>' % (c['slug'], esc(c['name']), ''.join(
        '<li><a href="%s">%s</a></li>' % (p['path'], esc(p['name'])) for p in ps)) for c, ps in _menu_data(seg))
    return '<div class="dd-panel" role="group" aria-label="%s">%s</div>' % (SEGS[seg]['name'], cols)
def _mmenu():   # mobile / tablet: Products > INTERIOR / EXTERIOR > category (+/-) > products
    out = '<details class="m-prod"><summary>Products</summary><div class="m-body">'
    for seg in ('interior', 'exterior'):
        out += '<p class="m-seg"><a href="%s">%s</a></p>' % (SEGS[seg]['path'], SEGS[seg]['name'].upper())
        for c, ps in _menu_data(seg):
            out += '<details class="m-cat"><summary>%s</summary><ul><li><a href="/products/%s/">All %s</a></li>%s</ul></details>' % (
                esc(c['name']), c['slug'], esc(c['name'].lower()), ''.join('<li><a href="%s">%s</a></li>' % (p['path'], esc(p['name'])) for p in ps))
    return out + '<p class="m-seg"><a href="/products/">ALL PRODUCTS</a></p></div></details>'
def header(active):
    items = ''
    for h, t in NAV:
        cur = ' aria-current="page"' if active == h else ''
        if h in ('/products/interior/', '/products/exterior/'):
            items += '<div class="nav-dd"><a class="dd-top" href="%s"%s>%s</a>%s</div>' % (h, cur, t, _dd('interior' if 'interior' in h else 'exterior'))
        elif h == '/about/':
            items += '<a class="nav-l" href="/about/"%s>%s</a>%s' % (cur, t, _mmenu())
        else:
            items += '<a class="%s" href="%s"%s>%s</a>' % ('nav-all' if h == '/products/' else 'nav-l', h, cur, t)
    return ('<a class="skip" href="#main">Skip to content</a>\n<header class="site-header"><div class="container header-row">'
        '<a href="/" class="brand" aria-label="%s — home"><img src="/assets/logo-120.png" alt="Skandha Interiors logo" width="52" height="52"><span class="brand-text"><b>SKANDHA <i>INTERIORS</i></b><small>Interior &amp; Exterior Products</small></span></a>'
        '<nav id="main-nav" class="main-nav" aria-label="Main">%s<div class="nav-extra"><a class="btn btn-primary" href="/contact/">Get a quote</a><a class="nav-call" href="tel:%s">Call %s</a>%s</div></nav>'
        '<div class="header-actions">%s<a class="btn btn-primary btn-sm hide-sm" href="/contact/">Get a quote</a>'
        '<button id="nav-toggle" class="nav-toggle" type="button" aria-label="Menu" aria-expanded="false" aria-controls="main-nav"><span></span><span></span><span></span></button></div></div></header>') % (NAME, items, CFG['phone1_tel'], CFG['phone1'], socials(), socials())
SVG_PIN = '<svg class="ico" viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path fill="#EA4335" d="M12 2a7 7 0 0 0-7 7c0 5.2 7 13 7 13s7-7.8 7-13a7 7 0 0 0-7-7z"/><circle cx="12" cy="9" r="2.6" fill="#fff"/></svg>'
def footer():
    order = [p for c in CATS for p in PRODUCTS if p['category'] == c['key']]
    cl = ''.join('<li><a href="%s">%s</a></li>' % (p['path'], esc(p['name'])) for p in order)
    return ('<footer class="site-footer"><div class="container footer-grid">'
        '<div><a href="/" class="brand brand-dark" aria-label="%s"><img src="/assets/logo-120.png" alt="Skandha Interiors logo" width="52" height="52" loading="lazy"><span class="brand-text"><b>SKANDHA <i>INTERIORS</i></b><small>Interior &amp; Exterior Products</small></span></a>'
        '<p class="foot-note">Every interior and exterior product in one place. Delivered across India. Fitting available in and around Salem.</p></div>'
        '<div class="foot-products"><h2 class="foot-h">Products</h2><ul class="foot-links foot-cols">%s</ul></div>'
        '<div><h2 class="foot-h">Company</h2><ul class="foot-links"><li><a href="/about/">About us</a></li><li><a href="/faq/">Questions and answers</a></li><li><a href="/contact/">Contact</a></li><li><a href="/privacy/">Privacy policy</a></li></ul></div>'
        '<div><h2 class="foot-h">Visit or call</h2><p>%s</p><p><a href="tel:%s">%s</a><br><a href="tel:%s">%s</a>%s</p>%s</div>'
        '</div><div class="container foot-bottom"><span>© %s %s. All rights reserved.</span><span>Salem, Tamil Nadu · Delivering across India</span></div></footer>'
        '<a class="map-float" href="%s" target="_blank" rel="noopener noreferrer" aria-label="Open our shop location in Google Maps" title="Our shop on Google Maps">%s</a>'
        '<a class="ig-float" href="%s" target="_blank" rel="noopener noreferrer" aria-label="Instagram" title="Instagram">%s</a>'
        '<a class="wa-float" href="%s" target="_blank" rel="noopener noreferrer" aria-label="Chat on WhatsApp" title="Chat on WhatsApp">%s</a>') % (
        NAME, cl, esc(ADDR_TEXT), CFG['phone1_tel'], CFG['phone1'], CFG['phone2_tel'], CFG['phone2'], ('<br><a href="mailto:%s">%s</a>' % (esc(EMAIL), esc(EMAIL))) if EMAIL else '', socials(), TODAY[:4], NAME, esc(MAP_DIR), SVG_PIN, esc(CFG['social']['instagram']), SVG_IG, esc(WA_DEFAULT), SVG_WA)
IGPOP = ''   # social icons open the profile directly; no pop-up
def crumbs(trail):
    lis = []
    for i, (n, p) in enumerate(trail):
        lis.append('<li>%s</li>' % ('<a href="%s">%s</a>' % (p, esc(n)) if i < len(trail) - 1 else '<span aria-current="page">%s</span>' % esc(n)))
    return '<nav class="crumbs" aria-label="Breadcrumb"><div class="container"><ol>%s</ol></div></nav>' % ''.join(lis)
def crumb_ld(trail):
    return {'@type': 'BreadcrumbList', '@id': DOMAIN + trail[-1][1] + '#breadcrumb', 'itemListElement': [
        {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': DOMAIN + p} for i, (n, p) in enumerate(trail)]}
def jsonld(objs):
    out = []
    for o in objs:
        o = dict(o); o.setdefault('@context', 'https://schema.org')
        out.append('<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    return '\n'.join(out)
ORG_ID = DOMAIN + '/#business'
def business_ld():
    sa = [u for u in CFG['social'].values() if u]
    return {'@type': 'HomeGoodsStore', '@id': ORG_ID, 'name': NAME, 'url': DOMAIN + '/',
        'keywords': 'interior products in Salem, Salem interior products, interior shop in Salem, interior designer materials Salem',
        'description': 'One-stop supplier of interior and exterior products — charcoal panels, PVC fluted and 7D panels, PU and 3D panels, UV marble sheets, mosaic tiles, ceiling panels, exterior cladding, WPC, UPVC profiles, carpets, artificial grass, vertical garden, wallpaper and mouldings — based in Salem, Tamil Nadu and delivering across India to homeowners and businesses.',
        'hasMap': MAP_DIR, 'logo': DOMAIN + '/android-chrome-512x512.png', 'image': [DOMAIN + '/assets/og/home.jpg'], 'telephone': CFG['phone1_tel'],
        **({'email': EMAIL} if EMAIL else {}),
        'address': {'@type': 'PostalAddress', 'streetAddress': CFG['street'], 'addressLocality': CFG['city'], 'postalCode': CFG['postal'], 'addressRegion': CFG['region'], 'addressCountry': 'IN'},
        'areaServed': [{'@type': 'Country', 'name': 'India'}, {'@type': 'City', 'name': 'Salem'}],
        'contactPoint': [{'@type': 'ContactPoint', 'telephone': CFG['phone1_tel'], 'contactType': 'sales', 'areaServed': 'IN', 'availableLanguage': ['English', 'Tamil']},
                         {'@type': 'ContactPoint', 'telephone': CFG['phone2_tel'], 'contactType': 'sales', 'areaServed': 'IN', 'availableLanguage': ['English', 'Tamil']}],
        'openingHoursSpecification': [
            {'@type': 'OpeningHoursSpecification', 'dayOfWeek': ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'], 'opens': '09:00', 'closes': '20:00'},
            {'@type': 'OpeningHoursSpecification', 'dayOfWeek': 'Sunday', 'opens': '09:00', 'closes': '18:00'}],
        'sameAs': sa,
        'hasOfferCatalog': {'@type': 'OfferCatalog', 'name': 'Products', 'itemListElement': [{'@type': 'OfferCatalog', 'name': c['name'], 'url': DOMAIN + '/products/%s/' % c['slug']} for c in CATS]}}
WEBSITE_LD = {'@type': 'WebSite', '@id': DOMAIN + '/#website', 'url': DOMAIN + '/', 'name': NAME, 'inLanguage': 'en-IN', 'publisher': {'@id': ORG_ID}}

ANALYTICS = ('<script async src="https://www.googletagmanager.com/gtag/js?id=%s"></script>\n<script src="/js/ga-init.js"></script>\n' % GA) if GA else ''
GTM_HEAD = ('<script src="/js/gtm-init.js"></script>\n<script async src="https://www.googletagmanager.com/gtm.js?id=%s"></script>' % GTM) if GTM else ''   # Google tag: init file first (CSP blocks inline scripts), then the loader   # GTM asks for its loader as high in <head> as possible
GTM_BODY = ('<noscript><iframe src="https://www.googletagmanager.com/ns.html?id=%s" height="0" width="0" class="gtm-ns" title="Google Tag Manager"></iframe></noscript>\n' % GTM) if GTM else ''
SITEMAP = []
BASE_KW = ['interior products in Salem', 'Salem interior products', 'interior shop in Salem', 'interior designer in Salem', 'interior materials in Salem', 'wall panels in Salem', 'PVC wall panels Salem',
           'louvers in Salem', 'flooring in Salem', 'exterior cladding in Salem', 'ceiling panels in Salem', 'artificial grass in Salem', 'wallpaper in Salem', 'interior and exterior products',
           'interior products delivered across India', 'Skandha Interiors']
def page(path, title, desc, body, active='', og='assets/og/home.jpg', og_alt='', ld=None, noindex=False, trail=None, ig=True, kw=None):
    canon = DOMAIN + path if path != '/404.html' else DOMAIN + '/'
    assert len(title) <= 66, (title, len(title)); assert len(desc) <= 165, (desc, len(desc))
    objs = list(ld or [])
    if trail: objs.append(crumb_ld(trail))
    is_prod = path.startswith('/products/') and path.count('/') == 4
    head = ['<!DOCTYPE html>', '<html lang="en-IN">', '<head>', '<meta charset="UTF-8">', '<meta name="viewport" content="width=device-width, initial-scale=1">',
        '<title>%s</title>' % esc(title), '<meta name="description" content="%s">' % esc(desc), '<meta name="keywords" content="%s">' % esc(', '.join(list(kw or []) + BASE_KW)),
        '<meta name="robots" content="%s">' % ('noindex, follow' if noindex else 'index, follow, max-image-preview:large'),
        ('<link rel="canonical" href="%s">' % canon) if not noindex else '',
        '<meta name="theme-color" content="#0A1B4D">', '<meta name="referrer" content="strict-origin-when-cross-origin">',
        '<meta http-equiv="Content-Security-Policy" content="%s">' % CSP, GTM_HEAD,
        '<link rel="icon" href="/favicon.ico" sizes="any">', '<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32x32.png">',
        '<link rel="icon" type="image/png" sizes="16x16" href="/favicon-16x16.png">', '<link rel="apple-touch-icon" href="/apple-touch-icon.png">',
        '<link rel="manifest" href="/site.webmanifest">',
        '<meta property="og:type" content="%s">' % ('product' if is_prod else 'website'),
        '<meta property="og:site_name" content="%s">' % NAME, '<meta property="og:locale" content="en_IN">',
        '<meta property="og:title" content="%s">' % esc(title), '<meta property="og:description" content="%s">' % esc(desc), '<meta property="og:url" content="%s">' % canon,
        '<meta property="og:image" content="%s/%s">' % (DOMAIN, og), '<meta property="og:image:width" content="1200">', '<meta property="og:image:height" content="630">',
        '<meta property="og:image:alt" content="%s">' % esc(og_alt or title),
        '<meta name="twitter:card" content="summary_large_image">', '<meta name="twitter:title" content="%s">' % esc(title), '<meta name="twitter:description" content="%s">' % esc(desc),
        '<meta name="twitter:image" content="%s/%s">' % (DOMAIN, og), '<meta name="twitter:image:alt" content="%s">' % esc(og_alt or title),
        '<link rel="stylesheet" href="/css/styles.css">', jsonld(objs), '</head>']
    doc = '\n'.join(head) + '\n<body>\n' + GTM_BODY + header(active) + '\n' + (crumbs(trail) if trail and len(trail) > 1 else '') + '\n<main id="main">\n' + body + '\n</main>\n' + footer() + '\n' + (IGPOP if ig else '') + '\n' + ANALYTICS + '<script src="/js/site.min.js" defer></script>\n</body>\n</html>\n'
    rel = '404.html' if path == '/404.html' else (path.strip('/') + '/index.html' if path != '/' else 'index.html')
    W(rel, doc)
    if not noindex: SITEMAP.append((canon, path))

# ---------------------------------------------------------------- shared components
def wa_msg_for(p): return 'Hi Skandha Interiors, I would like to enquire about: %s (%s, %s).' % (p['name'], p['code'], p['size'])
HERO_IMGS = {'assets/images/gallery/wpc-exterior-house.jpg', 'assets/images/gallery/hero-maroon-panelled-living.jpg', 'assets/images/gallery/hero-green-wall-reception.jpg'}
def card_cover(p): return next((i for i in p['images'] if i not in HERO_IMGS), p['images'][0])   # product cards never reuse the home-page banner photos
def pcard(p):
    a = '%s — %s' % (p['name'], p['size'])
    return ('<article class="pcard"><a class="pimg" href="%s" aria-label="View %s">%s</a><div class="pbody"><span class="pcat"><a href="%s">%s</a> · %s</span>'
        '<h3><a href="%s">%s</a></h3><p>%s</p><div class="pactions"><a class="link-more" href="%s">View details</a>'
        '<a class="icon-btn wa" href="%s" target="_blank" rel="noopener noreferrer" aria-label="Enquire about %s on WhatsApp" title="Enquire on WhatsApp">%s</a></div></div></article>') % (
        p['path'], esc(p['name']), imgtag(card_cover(p), a, variant='card'), p['catpath'], esc(p['cat']['name']), esc(p['code']), p['path'], esc(p['name']), esc(p['summary']), p['path'],
        esc(wa_url(wa_msg_for(p))), esc(p['name']), SVG_WA)
def formblock():
    return ('<form id="lead-form" novalidate autocomplete="on"><div class="hp" aria-hidden="true"><label>Leave blank <input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>'
     '<div class="field"><label for="f-name">Name <span class="req">*</span></label><input id="f-name" name="name" type="text" maxlength="80" autocomplete="name" required aria-describedby="e-name"><span class="err" id="e-name" role="alert"></span></div>'
     '<div class="field"><label for="f-email">Email <span class="req">*</span></label><input id="f-email" name="email" type="email" maxlength="120" autocomplete="email" required aria-describedby="e-email"><span class="err" id="e-email" role="alert"></span></div>'
     '<div class="field"><label for="f-phone">Phone <span class="req">*</span></label><input id="f-phone" name="phone" type="tel" maxlength="18" autocomplete="tel" required aria-describedby="e-phone"><span class="err" id="e-phone" role="alert"></span></div>'
     '<div class="field"><label for="f-message">Message <span class="req">*</span></label><textarea id="f-message" name="message" rows="4" maxlength="1000" required aria-describedby="e-message"></textarea><span class="err" id="e-message" role="alert"></span></div>'
     '<div class="field check"><input id="f-consent" name="consent" type="checkbox" required aria-describedby="e-consent"><label for="f-consent">I agree that Skandha Interiors may contact me about this enquiry. See the <a href="/privacy/">privacy policy</a>. <span class="req">*</span></label><span class="err" id="e-consent" role="alert"></span></div>'
     '<button class="btn btn-primary btn-block" type="submit" id="lead-submit">Send enquiry</button><p id="form-status" class="form-status" role="status" aria-live="polite"></p></form>')
FAQ = [
 ('Where can I buy interior products in Salem?', 'Skandha Interiors is an interior and exterior products shop at 23/216 Trichy Main Road, Dadagapatty, Salem 636006. You can find wall panels, UV marble sheets, ceiling panels, exterior panels, UPVC profiles, carpets, artificial grass, vertical garden and wallpaper in one place. Call or WhatsApp us before you visit.'),
 ('Do you supply interior designers and contractors in Salem?', 'Yes. Interior designers, architects and contractors in Salem and across India buy from us for client projects. Share the quantity and timeline for a trade quote.'),
 ('What is the difference between PVC, UPVC and WPC?', 'PVC panels are light and moisture-resistant, ideal for interior walls and ceilings. UPVC is a rigid, weather-resistant form used for exterior work. WPC (wood plastic composite) combines wood fibre and polymer for a wood-like look that resists water and termites.'),
 ('Can WPC exterior panels be used outdoors?', 'Yes. Our WPC exterior panels and WPC hollow tubes are made for facades and outdoor feature walls and are termite-resistant and waterproof.'),
 ('Do you supply only, or also install?', 'Both near Salem: we can measure your site, supply the products and fit them, or supply only if you have your own team. Anywhere else in India we supply and deliver.'),
 ('What sizes do the panels come in?', 'Charcoal panels: 1 ft × 9.5 ft, 1 ft × 8 ft, 10 in × 9.5 ft and 4.75 in × 8 ft. PVC fluted panels: 1 × 10 ft and 1 × 12 ft. PU panels: mostly 2 × 4 ft. 3D PVC panels: 20 × 20 in. WPC exterior: 8 in × 9.5 ft. Wall mouldings: 8 ft lengths. Each product page lists its exact sizes.'),
 ('Will the colour match the photos exactly?', 'Colours may vary slightly from photos because of lighting, screen settings and production variations. Ask us for a sample or visit our store to confirm the shade.'),
 ('How do I get a price?', 'Pricing depends on the product, area and quantity. Send an enquiry with the green chat button or the enquiry form and we will share a quote after confirming details.'),
 ('Do you deliver across India?', 'Yes. We deliver our interior and exterior products all over India. Message us your city or pin code with the products you need and we will confirm delivery and share a quote.'),
 ('Is fitting available?', 'Yes, in and around Salem our team can measure your site and fit the products. Outside Salem we supply and deliver the material, and you can use your own installer.'),
 ('Do you sell to businesses and to individuals?', 'Both. We sell business to customer (homeowners and individuals) and business to business (architects, interior designers, contractors and dealers), from a single room to a full project.'),
 ('What products can I buy from Skandha Interiors?', 'Charcoal panels, PVC fluted, gold line and 7D panels, PU and 3D panels, UV marble sheets, glass mosaic tiles, ceiling tiles, baffles and soffits, exterior panels, WPC, UPVC profiles, carpets, artificial grass, vertical garden, wallpaper and wall mouldings. You can choose interior and exterior products in one place instead of searching shop to shop.'),
]
def faq_html(items):
    return '<div class="faq">%s</div>' % ''.join('<details class="faq-item"><summary>%s<span aria-hidden="true">+</span></summary><div class="faq-a"><p>%s</p></div></details>' % (esc(q), esc(a)) for q, a in items)
def faq_ld(items): return {'@type': 'FAQPage', '@id': DOMAIN + '/faq/#faq', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in items]}
def cta_band(h='Planning a wall or facade?', t='Tell us the space and size. We will suggest the right product and send a quote.'):
    return '<section class="cta-band"><div class="container cta-inner"><div><h2>%s</h2><p>%s</p></div><a class="btn btn-light" href="/contact/">Request a quote</a></div></section>' % (esc(h), esc(t))
def phead(h1, lede): return '<section class="page-head"><div class="container"><h1>%s</h1><p class="lede">%s</p></div></section>' % (esc(h1), esc(lede))

MAPQ = '%s, %s, %s, %s %s' % (NAME, CFG['street'], CFG['city'], CFG['region'], CFG['postal'])
MAP_DIR = 'https://www.google.com/maps/search/?api=1&query=' + quote(MAPQ)
MAP_EMBED = 'https://www.google.com/maps?q=' + quote(MAPQ) + '&hl=en&z=16&output=embed'
def shopmap(h='Visit our shop in Salem'):
    return ('<section id="shop" class="soft"><div class="container split"><div><h2>%s</h2><p class="lede">Come and see the products in person. Our shop is on Trichy Main Road in Dadagapatty, Salem.</p>'
            '<ul class="contact-list"><li><b>Address</b><span>%s</span></li><li><b>Hours</b><span>%s<br>%s</span></li></ul>'
            '<p><a class="btn btn-primary" href="%s" target="_blank" rel="noopener noreferrer">Get directions</a> <a class="btn btn-outline" href="tel:%s">Call the shop</a></p></div>'
            '<div class="map-wrap"><iframe class="map-frame" src="%s" title="Map showing the Skandha Interiors shop in Dadagapatty, Salem" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div></div></section>'
            ) % (esc(h), esc(ADDR_TEXT), esc(CFG['hours_text'][0]), esc(CFG['hours_text'][1]), esc(MAP_DIR), CFG['phone1_tel'], esc(MAP_EMBED))
# ---------------------------------------------------------------- HOME
feat_ids = ['pvc-fluted-panels', 'pvc-7d-fluted-panels', 'upvc-profile', 'pvc-heavy-metallic-panels', 'wpc-pastel-panels', 'soffit-panels', 'wpc-panel-24mm', 'wpc-panel-15mm', 'wpc-rws-series']   # Top products, in the client's order
feat = [p for i in feat_ids for p in PRODUCTS if p['id'] == i]; assert len(feat) == len(feat_ids), 'priority product missing'
HOME_INT = feat + [p for c in CATS if c['seg'] == 'interior' for p in PRODUCTS if p['category'] == c['key'] and p not in feat]   # client's priority products first, then every other interior product, each once
HOME_EXT = [p for c in CATS if c['seg'] == 'exterior' for p in PRODUCTS if p['category'] == c['key']]
def _tiles(seg): return ''.join('<a class="tile" href="/products/%s/">%s<span class="tile-label"><b>%s</b><small>%s</small></span></a>' % (c['slug'], imgtag(c['hero'], c['alt'], variant='card'), esc(c['name']), esc(c['short'])) for c in CATS if c['seg'] == seg)
POP = [('pvc-7d-fluted-panels', 6), ('uv-marble-sheet-gold-foil', 0), ('pu-panels', 12), ('pvc-fluted-panels-gold-line', 0), ('3d-pvc-panels', 2), ('glass-mosaic-tiles', 1),
       ('3d-ceiling-pvc-panels', 1), ('uv-marble-sheet', 0), ('charcoal-panels', 60), ('vertical-garden', 38), ('wall-decor', 4), ('carpet-collection', 12)]
_PI = {p['id']: p for p in PRODUCTS}
def _pop(pid, k):
    p = _PI[pid]; k = min(k, len(p['colours']) - 1); n = p['colours'][k]
    return '<a class="pop" href="%s#d-%s"><img src="/%s" alt="%s" width="280" height="280" loading="lazy" decoding="async"><span><b>%s</b><small>%s</small></span></a>' % (
        p['path'], re.sub(r'[^a-z0-9]+', '-', n.lower()).strip('-'), swatch_img(p['colourImages'][k]), esc('%s — %s' % (p['name'], n)), esc(n), esc(p['name']))
POPULAR = ''.join(_pop(*x) for x in POP)
B2B = ('<section class="b2b"><div class="container b2b-inner"><div><h2>Interior designers, contractors and dealers</h2><p>Bulk and project orders for homes, offices, hotels and showrooms. Share the product, quantity and site location, and we will send a trade quote.</p></div>'
       '<div class="b2b-actions"><a class="btn btn-wa" href="%s" target="_blank" rel="noopener noreferrer">%s<span>Bulk enquiry on WhatsApp</span></a><a class="btn btn-light" href="/contact/">Request a trade quote</a></div></div></section>') % (
       esc(wa_url('Hi Skandha Interiors, I have a bulk / project requirement.\nProduct:\nQuantity:\nSite location:')), SVG_WA)
SALEM_LINKS = ''.join('<li><a href="/products/%s/">%s in Salem</a></li>' % (c['slug'], esc(c['name'])) for c in CATS)
home = '''<section id="top" class="hero"><div class="container hero-grid"><div class="hero-copy">
<p class="kicker">Salem, Tamil Nadu · Delivering across India</p><h1>Every interior and exterior product, in one place.</h1>
<p class="lede">Charcoal and fluted wall panels, PU and 3D panels, UV marble sheets, ceilings, exterior cladding, carpets, artificial grass and vertical gardens. No more searching shop after shop for your home: choose it all here, and we deliver anywhere in India.</p>
<div class="hero-cta"><a class="btn btn-primary" href="/products/">Explore products</a><a class="btn btn-outline" href="/contact/">Request a quote</a>
<a class="icon-btn wa lg" href="%s" target="_blank" rel="noopener noreferrer" aria-label="Chat on WhatsApp" title="Chat on WhatsApp">%s</a></div>
<dl class="facts"><div><dt>All India</dt><dd>Delivery to every state</dd></div><div><dt>B2B + B2C</dt><dd>Retail and trade</dd></div><div><dt>Salem</dt><dd>Fitting available</dd></div></dl></div>
<div class="hero-media">%s%s%s</div></div></section>
<section class="dark"><div class="container why-grid"><div><h2>About Skandha Interiors</h2><p class="kicker on-dark-k">Everything for your interiors and exteriors, under one roof</p><p class="lede">Planning a home or a project usually means visiting many shops for walls, ceilings, floors and facades. Skandha Interiors brings all of it together in one catalogue, with one team to talk to, and ships it to wherever you are in India. <a class="on-dark" href="/about/">About Skandha Interiors</a></p></div>
<ul class="why-list"><li><h3>One place for everything</h3><p>Interior walls, ceilings, floors, gardens and exterior facades from a single supplier.</p></li><li><h3>Delivery across India</h3><p>Order from any state. We pack and dispatch to your site or shop.</p></li>
<li><h3>Retail and trade</h3><p>Homeowners (B2C) and architects, designers, contractors and dealers (B2B), from one room to a full project.</p></li><li><h3>Fitting near Salem</h3><p>In and around Salem our team measures and fits the products for you.</p></li></ul></div></section>
<section><div class="container"><div class="section-head"><h2>Interior products</h2><p class="lede">Open any product to see every design, size and colour.</p></div>
<div class="product-grid">%s</div><p class="more"><a class="btn btn-outline" href="/products/interior/">All interior products</a></p></div></section>
<section class="soft"><div class="container"><div class="section-head"><h2>Exterior products</h2><p class="lede">For facades, elevations, terraces and gardens.</p></div>
<div class="product-grid">%s</div><p class="more"><a class="btn btn-outline" href="/products/exterior/">All exterior products</a></p></div></section>
%s
<section class="soft"><div class="container narrow"><div class="section-head"><h2>Interior products in Salem, delivered across India</h2></div>
<p class="lede">Looking for interior products in Salem? Skandha Interiors on Trichy Main Road, Dadagapatty, is a one-stop shop for Salem interior products: wall panels, UV marble sheets, mosaic tiles, ceiling panels, exterior panels, UPVC profiles, carpets, artificial grass, vertical garden, wallpaper and mouldings. We supply homeowners, and also interior designers, architects and contractors in Salem who need dependable materials for their projects.</p>
<p>Outside Salem? We deliver interior products to every state in India, so you can order from wherever your site is.</p></div></section>
<section><div class="container"><div class="section-head"><h2>How we work</h2></div><ol class="steps"><li><span>01</span><h3>Enquire</h3><p>Message us or fill the form. Share photos of the space.</p></li><li><span>02</span><h3>Consult</h3><p>We confirm material and colour, then measure the site.</p></li><li><span>03</span><h3>Quote</h3><p>A clear quote based on area and quantity.</p></li><li><span>04</span><h3>Install</h3><p>Delivery and installation by our team, or supply only.</p></li></ol></div></section>
<section id="enquiry" class="soft"><div class="container split"><div><h2>Tell us what you need</h2><p class="lede">Send your details and we will get back to you. You can also reach us directly.</p>
<ul class="contact-list"><li><b>Phone</b><span><a href="tel:%s">%s</a><br><a href="tel:%s">%s</a></span></li><li><b>Address</b><span>%s</span></li>%s<li><b>Hours</b><span>%s<br>%s</span></li></ul></div>
<div class="form-card">%s</div></div></section>
%s<section><div class="container narrow"><div class="section-head"><h2>Common questions</h2></div>%s<p class="more"><a class="link-more" href="/faq/">See all questions and answers</a></p></div></section>''' % (
    esc(WA_DEFAULT), SVG_WA,
    imgtag('assets/images/gallery/wpc-exterior-house.jpg', 'Modern house exterior finished with wood-look WPC cladding', 'm1', lazy=False, variant='card'),
    imgtag('assets/images/gallery/hero-maroon-panelled-living.jpg', 'Living room with a maroon panelled wall made with wall mouldings', 'm2', lazy=False, variant='card'),
    imgtag('assets/images/gallery/hero-green-wall-reception.jpg', 'Reception with a vertical garden green wall and wooden louvers', 'm3', lazy=False, variant='card'),
    ''.join(pcard(p) for p in HOME_INT), ''.join(pcard(p) for p in HOME_EXT), B2B,
    CFG['phone1_tel'], CFG['phone1'], CFG['phone2_tel'], CFG['phone2'], esc(ADDR_TEXT), EMAIL_LI, esc(CFG['hours_text'][0]), esc(CFG['hours_text'][1]), formblock(), shopmap(), faq_html(FAQ[:4]))
page('/', 'Interior Products in Salem | Skandha Interiors',
     'Interior products and interior designer materials in Salem: wall panels, marble sheets, ceilings, exterior, carpets, grass. Delivered across India.',
     home, og='assets/og/home.jpg', og_alt='Living room with a maroon panelled wall — Skandha Interiors, Salem',
     ld=[business_ld(), WEBSITE_LD, {'@type': 'WebPage', '@id': DOMAIN + '/#webpage', 'url': DOMAIN + '/', 'name': 'Interior Products in Salem | Skandha Interiors', 'isPartOf': {'@id': DOMAIN + '/#website'}, 'about': {'@id': ORG_ID}, 'inLanguage': 'en-IN'}])

# ---------------------------------------------------------------- PRODUCTS INDEX + INTERIOR / EXTERIOR PAGES
def cat_tile(c):
    n = len([p for p in PRODUCTS if p['category'] == c['key']])
    return '<a class="tile" href="/products/%s/">%s<span class="tile-label"><b>%s</b><small>%s · %d product%s</small></span></a>' % (
        c['slug'], imgtag(c['hero'], c['alt'], variant='card'), esc(c['name']), esc(c['short']), n, '' if n == 1 else 's')
def seg_sections(seg):
    out = ''
    for c in [c for c in CATS if c['seg'] == seg]:
        ps = [p for p in PRODUCTS if p['category'] == c['key']]
        out += '<section class="prod-sec" id="%s"><div class="container"><div class="sec-title"><h2><a href="/products/%s/">%s</a></h2><a class="link-more" href="/products/%s/">View category</a></div><div class="product-grid">%s</div></div></section>' % (
            c['slug'], c['slug'], esc(c['name']), c['slug'], ''.join(pcard(p) for p in ps))
    return out
def itemlist(ps): return {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i + 1, 'url': DOMAIN + p['path'], 'name': p['name']} for i, p in enumerate(ps)]}
segnav = ('<section class="tight"><div class="container seg-switch"><a class="seg-card" href="/products/interior/"><b>Interior products</b><span>Walls, sheets, ceilings, mouldings, UPVC, carpets</span></a>'
          '<a class="seg-card" href="/products/exterior/"><b>Exterior products</b><span>Cladding, WPC, artificial grass, vertical garden</span></a></div></section>')
page('/products/', 'Interior & Exterior Products in Salem | Skandha Interiors',
     'Buy interior and exterior products in Salem: wall panels, marble sheets, ceiling panels, exterior panels, carpets, grass, decor. Delivered across India.',
     phead('All products', '%d products in %d categories, grouped into interior and exterior. Open any product to see every design.' % (len(PRODUCTS), len(CATS))) + segnav
     + '<div class="seg-head container"><h2 id="interior">Interior products</h2></div>' + seg_sections('interior')
     + '<div class="seg-head container"><h2 id="exterior">Exterior products</h2></div>' + seg_sections('exterior') + cta_band(),
     active='/products/', og='assets/og/products.jpg', og_alt='Room with pastel fluted wall panels — Skandha Interiors product range', trail=[('Home', '/'), ('Products', '/products/')],
     ld=[{'@type': 'CollectionPage', '@id': DOMAIN + '/products/#page', 'url': DOMAIN + '/products/', 'name': 'All products', 'isPartOf': {'@id': DOMAIN + '/#website'}, 'about': {'@id': ORG_ID}, 'mainEntity': itemlist(PRODUCTS)}])
SEGTXT = {'interior': ('Interior Products Shop in Salem | Skandha Interiors', 'Interior products in Salem: wall panels and louvers, PU and 3D panels, UV marble sheets, mosaic tiles, ceilings, mouldings, UPVC, carpets.',
                       'Interior products', 'Everything for walls, ceilings, furniture and floors inside your home, office or shop.'),
          'exterior': ('Exterior Products in Salem | Skandha Interiors', 'Exterior products in Salem: exterior cladding, WPC exterior panels, WPC hollow tubes, artificial grass and vertical garden. Delivered across India.',
                       'Exterior products', 'Weather-ready cladding, WPC and green products for facades, elevations, terraces and gardens.')}
for seg in ('interior', 'exterior'):
    tt, dd, h1, lede = SEGTXT[seg]; cs = [c for c in CATS if c['seg'] == seg]; path = SEGS[seg]['path']
    other = 'exterior' if seg == 'interior' else 'interior'
    body = phead(h1, lede) + '<section class="tight"><div class="container"><div class="tiles">%s</div></div></section>' % ''.join(cat_tile(c) for c in cs) + seg_sections(seg)
    body += '<section class="soft tight"><div class="container"><p class="more">Looking for %s products? <a class="link-more" href="%s">See %s products</a></p></div></section>' % (other, SEGS[other]['path'], other) + cta_band()
    page(path, tt, dd, body, active=path, og='assets/og/products.jpg', og_alt=h1 + ' — Skandha Interiors', trail=[('Home', '/'), ('Products', '/products/'), (h1, path)],
         ld=[{'@type': 'CollectionPage', '@id': DOMAIN + path + '#page', 'url': DOMAIN + path, 'name': h1, 'isPartOf': {'@id': DOMAIN + '/#website'}, 'about': {'@id': ORG_ID},
              'mainEntity': itemlist([p for p in PRODUCTS if p['seg'] == seg])}])

# ---------------------------------------------------------------- CATEGORY PAGES
for c in CATS:
    ps = [p for p in PRODUCTS if p['category'] == c['key']]; path = '/products/%s/' % c['slug']; sg = SEGS[c['seg']]
    others = ''.join('<li><a href="/products/%s/">%s</a></li>' % (o['slug'], esc(o['name'])) for o in CATS if o is not c and o['seg'] == c['seg'])
    body = phead(c['h1'], c['intro']) + '<section class="prod-sec"><div class="container"><div class="product-grid">%s</div></div></section>' % ''.join(pcard(p) for p in ps)
    body += '<section class="soft tight"><div class="container"><h2 class="h3like">More %s categories</h2><ul class="inline-links">%s<li><a href="%s">All %s products</a></li></ul></div></section>' % (
        sg['short'].lower(), others, sg['path'], sg['short'].lower()) + cta_band()
    page(path, '%s | Skandha Interiors' % c['title'], c['desc'], body, active=sg['path'], kw=['%s in Salem' % c['name'].lower(), '%s Salem' % c['h1'].lower()], og='assets/og/%s.jpg' % c['slug'], og_alt=c['alt'],
         trail=[('Home', '/'), (sg['name'], sg['path']), (c['name'], path)],
         ld=[{'@type': 'CollectionPage', '@id': DOMAIN + path + '#page', 'url': DOMAIN + path, 'name': c['h1'], 'description': c['desc'], 'isPartOf': {'@id': DOMAIN + '/#website'}, 'about': {'@id': ORG_ID}, 'mainEntity': itemlist(ps)}])

# ---------------------------------------------------------------- PRODUCT PAGES
_BYID = {q['id']: q for q in PRODUCTS}
for _q in PRODUCTS:   # data and category must agree on Interior / Exterior
    assert _q.get('application', _q['seg'].title()).lower() == _q['seg'], (_q['id'], _q.get('application'), _q['seg'])
def related(p, n=4):
    """Related products from the data's 'related' list (same subcategory first, then same application).
    Guard: anything from the other application, the product itself or a duplicate is dropped; fewer is better than unrelated."""
    ids = p.get('related') or [q['id'] for q in PRODUCTS if q['category'] == p['category']] + [q['id'] for q in PRODUCTS if q['seg'] == p['seg']]
    out = []
    for i in ids:
        q = _BYID.get(i)
        if q and q is not p and q['seg'] == p['seg'] and q not in out: out.append(q)
    return out[:n]
CALL_SVG = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z"/></svg>'
for p in PRODUCTS:
    c = p['cat']; sg = SEGS[p['seg']]; cl = p['colours']; ci = p['colourImages']; gr = p.get('groups') or [''] * len(cl); N = len(cl)
    rooms = [i for i in p['gallery'] if i not in ci]; notes = p.get('notes') or []
    assert N == len(ci) and N > 0, p['id']
    w0, h0 = dims(ci[0]); first_alt = '%s — %s' % (p['name'], cl[0])
    groups = []
    for g in gr:
        if g and g not in groups: groups.append(g)
    base_msg = 'Hi Skandha Interiors, I would like to enquire about %s' % p['name']
    def dbtn(i, cls, size):
        wi, hi = dims(ci[i])
        nt = notes[i] if i < len(notes) else ''
        label = ('<span class="dname">%s</span>%s%s' % (esc(cl[i]), '<span class="dnote">%s</span>' % esc(nt) if nt else '', '<span class="dgrp">%s</span>' % esc(gr[i]) if gr[i] and not nt else '')) if cls == 'dcard' else ''
        return ('<button type="button" class="%s" data-i="%d" data-g="%s" data-src="/%s" data-w="%d" data-h="%d" data-name="%s" data-note="%s" data-alt="%s" aria-pressed="%s" aria-label="%s">'
                '<img src="/%s" alt="" width="%d" height="%d" loading="lazy" decoding="async">%s</button>') % (
            cls, i, esc(gr[i]), ci[i], wi, hi, esc(cl[i]), esc(nt), esc('%s — %s' % (p['name'], cl[i])), 'true' if i == 0 else 'false', esc(cl[i]),
            swatch_img(ci[i]), size, size, label)
    tabs = ''
    if len(groups) > 1:
        tabs = '<div class="pg-tabs" role="group" aria-label="Filter designs"><button type="button" class="pg-tab" data-g="" aria-pressed="true">All <span>%d</span></button>%s</div>' % (
            N, ''.join('<button type="button" class="pg-tab" data-g="%s" aria-pressed="false">%s <span>%d</span></button>' % (esc(g), esc(g), gr.count(g)) for g in groups))
    strip = ('<div class="pg-strip" aria-label="Designs">%s</div>' % ''.join(dbtn(i, 'dthumb', 64) for i in range(N))) if N > 1 else ''
    nav = '<button type="button" class="pg-btn pg-prev" aria-label="Previous design">‹</button><button type="button" class="pg-btn pg-next" aria-label="Next design">›</button>' if N > 1 else ''
    wa0 = wa_url('%s – design: %s.\nMy requirement: ' % (base_msg, cl[0]))
    specs = ''.join('<tr><th scope="row">%s</th><td>%s</td></tr>' % (esc(k), esc(v)) for k, v in [['Category', '%s · %s' % (sg['short'], c['name'])], ['Size', p['size']], ['Material', p['material']]] + p['specs'])
    feats = ''.join('<li>%s</li>' % esc(f) for f in p['features'])
    apps = ''.join('<li>%s</li>' % esc(a) for a in p.get('applications', []))
    rel = related(p)
    top = ('<section class="pp" data-pg data-wa="%s"><div class="container pp-grid">'
        '<div class="pp-head"><p class="pcat"><a href="%s">%s</a> › <a href="%s">%s</a></p><h1>%s</h1><p class="lede">%s</p></div>'
        '<div class="pp-gal"><div class="pg-main"><img id="pg-img" src="/%s" alt="%s" width="%d" height="%d" fetchpriority="high">%s</div>'
        '<p class="pg-cap"><span><b id="pg-name">%s</b> <span id="pg-note" class="muted">%s</span></span><span id="pg-count" class="muted">%s</span></p></div>'
        '<div class="pp-info">%s%s'
        '<div class="p-actions"><a id="pg-wa" class="btn btn-wa" href="%s" target="_blank" rel="noopener noreferrer">%s<span>Enquire on WhatsApp</span></a><a class="btn btn-outline" href="tel:%s">%s<span>Call %s</span></a></div>'
        '<ul class="service-note"><li><b>Fitting available</b> in and around Salem by our own team.</li><li><b>Delivery anywhere</b> in Tamil Nadu, other districts and all states of India.</li><li>Price on request, based on area and quantity.</li></ul>'
        '%s</div></div></section>') % (
        esc(base_msg), sg['path'], esc(sg['short']), p['catpath'], esc(c['name']), esc(p['name']), esc(p['summary']),
        ci[0], esc(first_alt), w0, h0, nav, esc(cl[0]), esc(notes[0] if notes else ''), ('Design 1 of %d' % N) if N > 1 else '',
        tabs, strip, esc(wa0), SVG_WA, CFG['phone1_tel'], CALL_SVG, CFG['phone1'],
        ('<a class="link-more" href="#designs">See all %d designs</a>' % N) if N > 1 else '')
    grid = ('<section id="designs" class="pp-designs"><div class="container"><div class="sec-title"><h2>All %d designs</h2><p class="muted small">Tap a design to see it large and enquire about it.</p></div>'
            '<div class="dgrid">%s</div></div></section>') % (N, ''.join(dbtn(i, 'dcard', 280) for i in range(N))) if N > 1 else ''
    roomsec = ('<section class="soft"><div class="container"><h2>%s in use</h2><div class="rooms">%s</div></div></section>' % (esc(p['name']), ''.join(
        '<figure>%s</figure>' % imgtag(r, '%s — application photo %d' % (p['name'], k + 1), variant='card') for k, r in enumerate(rooms)))) if rooms else ''
    info = ('<section><div class="container pp-more"><div><h2>About %s</h2><p>%s</p><h3 class="h3like">Highlights</h3><ul class="ticks">%s</ul>%s</div>'
            '<div><h2>Specifications</h2><table class="spec"><tbody>%s</tbody></table></div></div></section>') % (
            esc(p['name']), esc(p['description']), feats, ('<h3 class="h3like">Where it is used</h3><ul class="chips">%s</ul>' % apps) if apps else '', specs)
    relsec = ('<section class="soft"><div class="container"><div class="sec-title"><h2>Related %s products</h2><a class="link-more" href="%s">All %s</a></div><div class="product-grid">%s</div></div></section>' % (
        sg['short'].lower(), p['catpath'], esc(c['name'].lower()), ''.join(pcard(q) for q in rel))) if rel else ''
    pbar = '<div class="pbar"><a id="pbar-wa" class="btn btn-wa" href="%s" target="_blank" rel="noopener noreferrer">%s<span>Enquire</span></a><a class="btn btn-outline" href="tel:%s">%s<span>Call</span></a></div>' % (
        esc(wa0), SVG_WA, CFG['phone1_tel'], CALL_SVG)
    body = top + grid + roomsec + info + relsec + pbar
    desc = '%s Buy in Salem, delivered across India.' % p['summary']
    if len(desc) > 160: desc = '%s In Salem.' % p['summary']
    if len(desc) > 160: desc = desc[:157].rsplit(' ', 1)[0] + '…'
    title = '%s in Salem | Skandha Interiors' % p['name']
    if len(title) > 66: title = '%s | Skandha Interiors' % p['name']
    trail = [('Home', '/'), (sg['name'], sg['path']), (c['name'], p['catpath']), (p['name'], p['path'])]
    if c['name'] == p['name']: trail = [('Home', '/'), (sg['name'], sg['path']), (p['name'], p['path'])]   # no 'Artificial Plants / Artificial Plants'
    prod_ld = {'@type': 'Product', '@id': DOMAIN + p['path'] + '#product', 'name': p['name'], 'description': p['description'], 'sku': p['id'], 'url': DOMAIN + p['path'],
        'image': [DOMAIN + '/' + i for i in (rooms + ci)[:20]], 'category': c['name'], 'material': p['material'], 'brand': {'@type': 'Brand', 'name': NAME},
        'additionalProperty': [{'@type': 'PropertyValue', 'name': k, 'value': v} for k, v in p['specs']], 'manufacturer': {'@id': ORG_ID}, 'color': ', '.join(cl)}
    page(p['path'], title, desc, body, active=sg['path'], kw=['%s in Salem' % p['name'].lower(), '%s Salem' % c['name'].lower()], og='assets/og/%s.jpg' % p['slug'], og_alt='%s — %s' % (p['name'], c['name']), trail=trail, ld=[prod_ld])

# ---------------------------------------------------------------- ABOUT
about = phead('About Skandha Interiors', 'One place for every interior and exterior product, delivered across India, with fitting in and around Salem.') + '''
<section><div class="container about-grid"><div class="prose"><h2>Who we are</h2>
<p>Skandha Interiors is an interior and exterior products business based at %s. We supply charcoal panels, PVC fluted and 7D panels, PU and 3D panels, UV marble sheets, mosaic tiles, ceiling panels, exterior cladding, WPC, UPVC profiles, carpets, artificial grass, vertical garden, wallpaper and mouldings.</p>
<h2>Why we exist</h2>
<p>Finishing a house or a project normally means going from shop to shop: one for wall panels, another for flooring, another for facade material, another for ceilings. We built Skandha Interiors so you do not have to. Everything for the inside and outside of a building is in one place, with one team to ask, one quote to compare and one delivery to plan.</p>
<h2>What makes us different</h2>
<p><b>One place for everything.</b> Interior walls, ceilings, floors, gardens and exterior facades, all in one catalogue.</p>
<p><b>Delivery across India.</b> We deliver our products all over India, so you can order from wherever your site is.</p>
<p><b>Retail and trade.</b> We sell business to customer for homeowners and business to business for architects, interior designers, contractors and dealers, for a single room or a full project.</p>
<p><b>Fitting in and around Salem.</b> Near Salem our team measures your site and fits the products. Anywhere else in India we supply and deliver, and you can use your own installer.</p>
<h2>How we help</h2>
<p>Tell us the room or facade, the approximate area and the look you want. We suggest suitable products, confirm colours and sizes, and share a quote. For bulk or project orders, mention the quantity and timeline when you get in touch.</p>
<p><a class="btn btn-primary" href="/products/">Explore products</a> <a class="btn btn-outline" href="/contact/">Contact us</a></p></div>
<aside class="about-side">%s<dl class="facts stacked"><div><dt>All India</dt><dd>Delivery to every state</dd></div><div><dt>B2B + B2C</dt><dd>Retail and trade</dd></div><div><dt>%s</dt><dd>Fitting in and around Salem</dd></div></dl></aside></div></section>''' % (
    esc(ADDR_TEXT), imgtag('assets/images/gallery/wpc-exterior-house.jpg', 'House exterior finished with WPC louvre panels', variant='card'), CFG['city']) + cta_band()
page('/about/', 'About Skandha Interiors | Interior Shop in Salem', 'Skandha Interiors is an interior and exterior products shop in Salem. We supply homeowners, interior designers and contractors, and deliver across India.',
     about, active='/about/', og='assets/og/about.jpg', og_alt='House exterior with WPC louvre panels — About Skandha Interiors', trail=[('Home', '/'), ('About', '/about/')],
     ld=[{'@type': 'AboutPage', '@id': DOMAIN + '/about/#page', 'url': DOMAIN + '/about/', 'name': 'About Skandha Interiors', 'isPartOf': {'@id': DOMAIN + '/#website'}, 'about': {'@id': ORG_ID}}])

# ---------------------------------------------------------------- FAQ
page('/faq/', 'Interior Products in Salem: FAQ | Skandha Interiors', 'Where to buy interior products in Salem, delivery across India, fitting, trade orders for interior designers, colours, sizes and pricing.',
     phead('Questions and answers', 'Quick answers about our products, sizes, installation and pricing.') + '<section><div class="container narrow">%s<p class="more">Still have a question? <a class="link-more" href="/contact/">Contact us</a></p></div></section>' % faq_html(FAQ) + cta_band(),
     active='/faq/', og='assets/og/faq.jpg', og_alt='Panelled accent wall made with wall mouldings — questions and answers', trail=[('Home', '/'), ('Questions and answers', '/faq/')], ld=[faq_ld(FAQ)])

# ---------------------------------------------------------------- CONTACT
maps = 'https://www.google.com/maps/search/?api=1&query=' + quote('%s, %s, %s' % (NAME, CFG['street'], CFG['city']))
contact = phead('Contact Skandha Interiors', 'Visit the store, call us, or send an enquiry and we will get back to you.') + '''
<section><div class="container split"><div><h2>Store details</h2><ul class="contact-list"><li><b>Phone</b><span><a href="tel:%s">%s</a><br><a href="tel:%s">%s</a></span></li>
<li><b>Address</b><span>%s<br><a class="link-more" href="%s" target="_blank" rel="noopener noreferrer">Get directions</a></span></li>%s<li><b>Hours</b><span>%s<br>%s</span></li></ul>
<p class="muted">Find us on social media</p>%s</div><div class="form-card" id="enquiry"><h2 class="h3like">Send an enquiry</h2>%s</div></div></section>''' % (
    CFG['phone1_tel'], CFG['phone1'], CFG['phone2_tel'], CFG['phone2'], esc(ADDR_TEXT), esc(maps), EMAIL_LI, esc(CFG['hours_text'][0]), esc(CFG['hours_text'][1]), socials(' big'), formblock()) + shopmap('Find our shop on the map')
page('/contact/', 'Contact Skandha Interiors | Interior Shop in Salem', 'Interior products shop in Salem: 23/216 Trichy Main Road, Dadagapatty, Salem 636006. Call, visit or send an enquiry. Open Monday to Sunday.',
     contact, active='/contact/', og='assets/og/contact.jpg', og_alt='Room with pastel fluted wall panels — contact Skandha Interiors', trail=[('Home', '/'), ('Contact', '/contact/')],
     ld=[{'@type': 'ContactPage', '@id': DOMAIN + '/contact/#page', 'url': DOMAIN + '/contact/', 'name': 'Contact Skandha Interiors', 'isPartOf': {'@id': DOMAIN + '/#website'}, 'about': {'@id': ORG_ID}}])

# ---------------------------------------------------------------- PRIVACY
COOKIES_P = ('<p>This website uses Google Tag Manager and Google Analytics to count visits and see which pages are useful, and may use Google Ads measurement to see which ads bring enquiries. These Google services set cookies and receive anonymous usage data (pages viewed, approximate location, device type). They do not receive your name or phone number this way. You can block analytics cookies in your browser settings or with a browser add-on. The shop location map on the home and contact pages is loaded from Google Maps, so Google may set its own cookies when you view it. Social media icons are ordinary links: nothing is shared with those services unless you click them.</p>' if (GA or GTM) else '<p>This website does not use advertising or analytics cookies, and it does not load third-party trackers or fonts. Social media icons are ordinary links: nothing is shared with those services unless you click them.</p>')
privacy = phead('Privacy policy', 'How Skandha Interiors handles the details you share with us. Last updated %s.' % datetime.date.fromisoformat(TODAY).strftime('%d %B %Y').lstrip('0')) + '''
<section><div class="container narrow prose">
<h2>What we collect</h2><p>When you use the enquiry form we receive the name, email address, phone number and message you type. We use these only to reply to your enquiry and to prepare a quote.</p>
<h2>How the enquiry reaches us</h2><p>On this website the enquiry form opens a pre-filled chat message addressed to our business number. The message is sent only when you press Send in the messaging app, and that app's own terms and privacy policy apply to the chat. Calling us or visiting the store involves no website data at all.</p>
<h2>Cookies and tracking</h2>%s
<h2>Sharing and retention</h2><p>We do not sell or rent your details. We share them only with people who help us serve your enquiry, such as installers, and only when needed. We keep enquiry details for as long as the enquiry or project is active, then delete them when they are no longer needed.</p>
<h2>Your choices</h2><p>You can ask us to show, correct or delete the details we hold about you, or to stop contacting you, at any time by calling, emailing or messaging us, or visiting the store.</p>
<h2>Contact</h2><p>%s, %s<br>Phone: <a href="tel:%s">%s</a> · <a href="tel:%s">%s</a>%s</p>
</div></section>''' % (COOKIES_P, NAME, esc(ADDR_TEXT), CFG['phone1_tel'], CFG['phone1'], CFG['phone2_tel'], CFG['phone2'], ('<br>Email: <a href="mailto:%s">%s</a>' % (esc(EMAIL), esc(EMAIL))) if EMAIL else '')
page('/privacy/', 'Privacy Policy | Skandha Interiors', ('How Skandha Interiors handles the details you share through the enquiry form, and how Google Tag Manager, Google Analytics and the shop map use cookies.' if (GA or GTM) else 'How Skandha Interiors collects, uses and protects the details you share through the enquiry form. No advertising cookies or trackers are used on this site.'),
     privacy, og='assets/og/home.jpg', og_alt='Skandha Interiors, Salem', trail=[('Home', '/'), ('Privacy policy', '/privacy/')], ig=False)

# ---------------------------------------------------------------- 404
nf = ('<section class="nf"><div class="container narrow"><p class="kicker">Error 404</p><h1>This page could not be found</h1>'
      '<p class="lede">The link may be old or mistyped. Try one of these instead.</p><ul class="inline-links big">'
      '<li><a class="btn btn-primary" href="/">Back to home</a></li><li><a class="btn btn-outline" href="/products/">Browse products</a></li><li><a class="btn btn-outline" href="/contact/">Contact us</a></li></ul>'
      '<h2 class="h3like">Collections</h2><ul class="inline-links">%s</ul></div></section>') % ''.join('<li><a href="/products/%s/">%s</a></li>' % (c['slug'], esc(c['name'])) for c in CATS)
page('/404.html', 'Page not found | Skandha Interiors', 'The page you are looking for does not exist. Browse the Skandha Interiors product range or contact us.', nf, noindex=True, ig=False)

# ---------------------------------------------------------------- sitemap / robots / llms / manifest
_PIMG = {p['path']: p for p in PRODUCTS}
def _imgs(path):   # image sitemap: every design photo is findable in Google Images
    p = _PIMG.get(path)
    if not p: return ''
    pairs = [(i, '%s %s' % (p['name'], n)) for n, i in zip(p['colours'], p['colourImages'])] + [(i, p['name']) for i in p['gallery'] if i not in p['colourImages']]
    return ''.join('<image:image><image:loc>%s/%s</image:loc><image:title>%s</image:title></image:image>' % (DOMAIN, i, esc(tt)) for i, tt in pairs[:1000])
urls = ''.join('  <url><loc>%s</loc><lastmod>%s</lastmod><priority>%s</priority>%s</url>\n' % (u, TODAY, '1.0' if p == '/' else ('0.8' if p.count('/') <= 2 else '0.6'), _imgs(p)) for u, p in SITEMAP)
W('sitemap.xml', '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n%s</urlset>\n' % urls)
W('robots.txt', 'User-agent: *\nAllow: /\nDisallow: /api/\n\nSitemap: %s/sitemap.xml\n' % DOMAIN)
llms = ['# %s' % NAME, '', '> One-stop supplier of interior and exterior products (charcoal panels, PVC fluted and 7D panels, PU and 3D panels, UV marble sheets, mosaic tiles, ceiling panels, exterior cladding, WPC, UPVC profiles, carpets, artificial grass, vertical garden, wallpaper and mouldings) based in Salem, Tamil Nadu, India. Delivers across India. Sells to homeowners (B2C) and to architects, contractors and dealers (B2B). Fitting is available in and around Salem. Prices are on request.', '',
         '## Key pages', '', '- [Home](%s/): overview of the business and featured products' % DOMAIN, '- [Products](%s/products/): all collections and products' % DOMAIN]
llms += ['- [%s](%s/products/%s/): %s' % (c['name'], DOMAIN, c['slug'], c['desc']) for c in CATS]
llms += ['- [About](%s/about/): who we are and how we work' % DOMAIN, '- [Questions and answers](%s/faq/): PVC vs UPVC vs WPC, sizes, installation, pricing' % DOMAIN, '- [Contact](%s/contact/): address, phone numbers, opening hours, enquiry form' % DOMAIN, '', '## Products', '']
llms += ['- [%s](%s%s): %s Size: %s.' % (p['name'], DOMAIN, p['path'], p['summary'], p['size']) for p in PRODUCTS]
llms += ['', '## Business details', '', '- Address: %s' % ADDR_TEXT, '- Phone: %s, %s' % (CFG['phone1'], CFG['phone2']), '- Hours: %s; %s' % tuple(CFG['hours_text']), '- Delivery: all over India. Fitting: in and around Salem', '']
W('llms.txt', '\n'.join(llms))
W('.well-known/security.txt', 'Contact: mailto:%s\nExpires: 2027-11-05T00:00:00.000Z\nPreferred-Languages: en, ta\nCanonical: %s/.well-known/security.txt\n' % (EMAIL or 'skandhainteriors29@gmail.com', DOMAIN))
W('site.webmanifest', json.dumps({'name': NAME, 'short_name': 'Skandha', 'description': 'Interior and exterior products delivered across India, from Salem', 'start_url': '/', 'display': 'browser',
    'background_color': '#FAF8F4', 'theme_color': '#0A1B4D', 'icons': [{'src': '/android-chrome-192x192.png', 'sizes': '192x192', 'type': 'image/png'}, {'src': '/android-chrome-512x512.png', 'sizes': '512x512', 'type': 'image/png'}]}, indent=1) + '\n')

# ---------------------------------------------------------------- analytics init, security header files (all share one CSP)
if GTM: W('js/gtm-init.js', "window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments);}gtag('js',new Date());dataLayer.push({'gtm.start':new Date().getTime(),event:'gtm.js'});\n")
elif os.path.exists(os.path.join(ROOT, 'js', 'gtm-init.js')): os.remove(os.path.join(ROOT, 'js', 'gtm-init.js'))
if GA: W('js/ga-init.js', "window.dataLayer=window.dataLayer||[];function gtag(){dataLayer.push(arguments)}gtag('js',new Date());gtag('config','%s',{anonymize_ip:true});\n" % GA)
elif os.path.exists(os.path.join(ROOT, 'js', 'ga-init.js')): os.remove(os.path.join(ROOT, 'js', 'ga-init.js'))
def patch(rel, pattern, repl):
    pth = os.path.join(ROOT, rel); t = open(pth, encoding='utf-8').read(); t2 = re.sub(pattern, lambda m: repl(m), t, count=1)
    if t2 == t and not re.search(pattern, t): print('WARN: pattern not found in', rel, file=sys.stderr)
    open(pth, 'w', encoding='utf-8', newline='\n').write(t2)
patch('_headers', r"(Content-Security-Policy: )[^\n]*", lambda m: m.group(1) + csp(True))
patch('.htaccess', r'(Header always set Content-Security-Policy ")[^"]*(")', lambda m: m.group(1) + csp(True) + m.group(2))

# Vercel does not read _headers or .htaccess, so write the same headers in vercel.json
sec = [('Content-Security-Policy', csp(True)), ('Strict-Transport-Security', 'max-age=31536000; includeSubDomains'), ('X-Content-Type-Options', 'nosniff'), ('X-Frame-Options', 'DENY'),
       ('Referrer-Policy', 'strict-origin-when-cross-origin'), ('Permissions-Policy', 'camera=(), microphone=(), geolocation=()'), ('Cross-Origin-Opener-Policy', 'same-origin')]
# old product URLs (colours are now merged into one product each) keep working
_V1 = json.load(open(os.path.join(TOOLS, 'data', 'products_v1.json'), encoding='utf-8'))['products']
_V1CAT = {'seamless': 'seamless-pvc-panels', 'pastel': 'pastel-panels', 'wpc-exterior': 'wpc-exterior-panels', 'moulding': 'mouldings', 'louvers': 'ps-louvers', 'ceiling': 'ceiling-panels',
          'groove': 'metal-groove-panels', 'cladding': 'exterior-cladding', 'flooring': 'flooring-and-carpets', 'garden': 'turf-and-garden-mats', 'decor': 'wall-decor'}
_MOVE = {'groove-panel-9ft': 'charcoal-panels', 'groove-panel-8ft': 'charcoal-panels', 'louver-wide-10in': 'charcoal-panels', 'louver-master-8ft': 'charcoal-panels',
         'louver-parametric-10in': 'charcoal-panels', 'louver-coloured-6in': 'coloured-charcoal-panels', 'pastel-fluted-panel': 'wpc-pastel-panels', 'wpc-exterior-panel': 'wpc-exterior-panels',
         'soffit-ceiling-panel': 'soffit-panels', 'decorative-ceiling-tile': '3d-ceiling-pvc-panels', 'carpet-loop-pile-block': 'carpet-collection', 'carpet-loop-pile-pattern': 'carpet-collection',
         'artificial-turf': 'artificial-grass', 'vertical-garden-mat': 'vertical-garden', 'designer-wallpaper': 'wall-decor', 'pu-stone-panel': 'pu-panels',
         'accent-wall-moulding': 'wall-mounting', 'moulding-full-round': 'wall-mounting', 'moulding-half-round-22-38': 'wall-mounting', 'moulding-half-round-45-65': 'wall-mounting',
         'decorative-wall-panel-2x2': 'wall-mounting', 'lvt-flooring': 'carpet-collection'}
_NEWP = {p['id']: p['path'] for p in PRODUCTS}
def _dest(oid):
    if oid in _MOVE: return _NEWP[_MOVE[oid]]
    if oid.startswith('cladding-'): return _NEWP['exterior-panels']
    return '/products/wall-panels/'
REDIRECTS = [('/products/%s/%s/' % (_V1CAT[o['category']], o['id']), _dest(o['id'])) for o in _V1]
REDIRECTS += [('/products/pastel-panels/%s/' % i, _NEWP['wpc-pastel-panels']) for i in ('pastel-butterfly-blue', 'pastel-soft-white', 'pastel-mint-green', 'pastel-ivory', 'pastel-slate-grey')]
# (old supplier-series URLs from the first version are no longer redirected: they carried a supplier code)
_OLDCATS = {'seamless-pvc-panels': 'wall-panels', 'wpc-exterior-panels': 'exterior-panels', 'pastel-panels': 'wall-panels', 'mouldings': 'mouldings', 'ps-louvers': 'wall-panels',
            'metal-groove-panels': 'wall-panels', 'exterior-cladding': 'exterior-panels', 'flooring-and-carpets': 'carpets', 'turf-and-garden-mats': 'artificial-grass',
            'wall-decor': 'mouldings', 'flooring-and-garden': 'artificial-grass', 'decor-and-profiles': 'mouldings'}
_V2 = {'pu-panels': 'wall-panels', '3d-pvc-panels': 'wall-panels', 'carpet-collection': 'flooring-and-garden', 'artificial-grass': 'flooring-and-garden', 'vertical-garden': 'flooring-and-garden',
       'upvc-profile': 'decor-and-profiles', 'wall-decor': 'decor-and-profiles', 'wall-mounting': 'decor-and-profiles'}   # product URLs of the 6-collection version
REDIRECTS += [('/products/%s/%s/' % (oc, pid), _NEWP[pid]) for pid, oc in _V2.items()]
REDIRECTS += [('/products/%s/' % a, '/products/%s/' % b) for a, b in _OLDCATS.items()]
REDIRECTS += [('/inspiration/', '/products/')]   # page removed at the client's request
_V3 = json.load(open(os.path.join(TOOLS, 'data', 'products_v3.json'), encoding='utf-8'))['products']   # URLs of the interior/exterior redesign
_V3SLUG = {'wall': 'wall-panels', 'stone3d': 'pu-and-3d-panels', 'sheets': 'marble-and-mosaic-sheets', 'ceiling': 'ceiling-panels', 'mouldings': 'mouldings-and-wallpaper',
           'upvc': 'upvc-profiles', 'carpet': 'carpets', 'exterior': 'exterior-panels', 'garden': 'grass-and-garden'}
REDIRECTS += [('/products/%s/%s/' % (_V3SLUG[o['category']], o['id']), _NEWP[o['id']]) for o in _V3 if o['id'] in _NEWP]
REDIRECTS += [('/products/wpc-exterior/wpc-hollow-tube/', _NEWP['wpc-hollow-tube'])]   # moved to interior
REDIRECTS += [('/products/pu-and-3d-panels/', '/products/pu-panels/'), ('/products/marble-and-mosaic-sheets/', '/products/marble-sheets/'),
              ('/products/mouldings-and-wallpaper/', '/products/mouldings/'), ('/products/grass-and-garden/', '/products/artificial-grass/')]
_seen = set(); REDIRECTS = [r for r in REDIRECTS if not (r[0] in _seen or _seen.add(r[0]))]
REDIRECTS = [r for r in REDIRECTS if r[0] != r[1] and r[0] not in set(_NEWP.values()) and not any(r[0] == '/products/%s/' % c['slug'] for c in CATS)]
W('vercel.json', json.dumps({'trailingSlash': True, 'redirects': [{'source': s, 'destination': d, 'permanent': True} for s, d in REDIRECTS], 'headers': [
    {'source': '/(.*)', 'headers': [{'key': k, 'value': v} for k, v in sec]},
    {'source': '/assets/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=31536000, immutable'}]},
    {'source': '/(css|js)/(.*)', 'headers': [{'key': 'Cache-Control', 'value': 'public, max-age=31536000, immutable'}]}]}, indent=2) + '\n')

# ---------------------------------------------------------------- JS bundle (no source maps)
parts = ['window.SITE=%s;\n' % json.dumps({'wa': CFG['wa'], 'formMode': CFG['formMode']})]
if CFG['formMode'] == 'server': parts.append(open(os.path.join(TOOLS, 'js-src', 'form-handler.js'), encoding='utf-8').read())
parts.append(open(os.path.join(TOOLS, 'js-src', 'app.js'), encoding='utf-8').read())
bundle_src = os.path.join(TOOLS, '_bundle.tmp.js'); open(bundle_src, 'w', encoding='utf-8').write('\n'.join(parts))
out = os.path.join(ROOT, 'js', 'site.min.js'); os.makedirs(os.path.dirname(out), exist_ok=True)
terser = os.environ.get('TERSER') or shutil.which('terser')
try:
    if not terser: raise FileNotFoundError
    subprocess.run([terser, bundle_src, '-c', 'passes=2', '-m', '--comments', 'false', '-o', out], check=True)
except Exception:
    print('terser not found: writing unminified bundle (set TERSER=/path/to/terser to minify)', file=sys.stderr); shutil.copy(bundle_src, out)
os.remove(bundle_src)
print('built %d pages, %d bytes JS' % (len(SITEMAP) + 1, os.path.getsize(out)))

# ---------------------------------------------------------------- cache busting: /css/styles.css?v=<hash> so phones never keep an old stylesheet
import hashlib
def _h(rel): return hashlib.md5(open(os.path.join(ROOT, rel), 'rb').read()).hexdigest()[:8]
_V = {'/css/styles.css': _h('css/styles.css'), '/js/site.min.js': _h('js/site.min.js')}
for _img in ('assets/logo-120.png', 'favicon.ico', 'favicon-32x32.png', 'favicon-16x16.png', 'apple-touch-icon.png'): _V['/' + _img] = _h(_img)   # new logo must not be hidden by cached copies
if GA: _V['/js/ga-init.js'] = _h('js/ga-init.js')
if GTM: _V['/js/gtm-init.js'] = _h('js/gtm-init.js')
_IMGV = {}
def _imgv(m):   # cache-busting for photos: /assets/... -> /assets/...?v=<mtime-size>, so a replaced photo is never hidden by an old cached copy
    u = m.group(1)
    if u not in _IMGV:
        try: st = os.stat(os.path.join(ROOT, u.lstrip('/'))); _IMGV[u] = '%x%x' % (int(st.st_mtime), st.st_size % 4096)
        except OSError: _IMGV[u] = ''
    return '"%s%s"' % (u, ('?v=' + _IMGV[u]) if _IMGV[u] else '')
for _dp, _dn, _fs in os.walk(ROOT):
    _dn[:] = [d for d in _dn if d not in ('.git', 'local-only', 'server', 'data', 'tools', 'assets', 'css', 'js', 'product img pdf', 'node_modules')]
    for _f in _fs:
        if _f.endswith('.html') and not re.match(r'^google[0-9a-f]+\.html$', _f):
            _p = os.path.join(_dp, _f); _t = open(_p, encoding='utf-8').read()
            for _u, _v in _V.items(): _t = _t.replace('"%s"' % _u, '"%s?v=%s"' % (_u, _v))
            _t = re.sub(r'"(/assets/images/[^"?]+\.(?:jpg|png))"', _imgv, _t)
            open(_p, 'w', encoding='utf-8', newline='\n').write(_t)

# ---------------------------------------------------------------- offline copy: double-click OPEN-WEBSITE.html to browse without a server
# Pages are re-written with relative links and live in local-only/ (not published); css/js/assets are shared with the real site.
def offline_copy():
    O = os.path.join(ROOT, 'local-only', 'offline-preview'); shutil.rmtree(O, ignore_errors=True)
    # assets, css and js are read from the project folder itself (no copy, so the build stays fast)
    n = 0
    for dp, dn, fs in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in ('.git', 'local-only', 'server', 'data', 'tools', 'assets', 'css', 'js', 'product img pdf', 'node_modules')]
        for f in fs:
            if not f.endswith('.html') or f == 'OPEN-WEBSITE.html' or re.match(r'^google[0-9a-f]+\.html$', f): continue   # Search Console verification file stays untouched
            rel = os.path.relpath(dp, ROOT); depth = 0 if rel == '.' else rel.count(os.sep) + 1
            od = O if rel == '.' else os.path.join(O, rel); os.makedirs(od, exist_ok=True)
            pre = '../' * depth; site = '../' * (depth + 2)
            t = open(os.path.join(dp, f), encoding='utf-8').read()
            t = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?', '', t)   # CSP is for the hosted site; file:// pages do not need it
            t = t.replace('href="/"', 'href="%sindex.html"' % pre)
            def fix(m):
                a, pth = m.group(1), m.group(2)
                if pth.startswith(('assets/', 'css/', 'js/')) or re.match(r'^[\w\-]+\.(png|ico|webmanifest)$', pth): return '%s="%s%s"' % (a, site, pth)
                return '%s="%s%s"' % (a, pre, pth)
            t = re.sub(r'(href|src)="/(?!/)([^"]*)"', fix, t)
            t = re.sub(r'href="((?:\.\./)*(?:[\w\-]+/)+)"', lambda m: 'href="' + m.group(1) + 'index.html"', t)
            t = t.replace('href="404.html"', 'href="%s404.html"' % pre)
            open(os.path.join(od, f), 'w', encoding='utf-8', newline='\n').write(t); n += 1
    W('OPEN-WEBSITE.html', '<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><meta http-equiv="refresh" content="0;url=local-only/offline-preview/index.html"><title>Skandha Interiors</title></head><body><p><a href="local-only/offline-preview/index.html">Open the Skandha Interiors website</a></p></body></html>\n')
    return n
print('offline copy: %d pages (double-click OPEN-WEBSITE.html)' % offline_copy())
