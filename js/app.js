/* Skandha Interiors — front-end. DOM is built with textContent / setAttribute only (no innerHTML with data) => XSS-safe. */
(function () {
  'use strict';
  var S = window.SITE || {}, PRODUCTS = window.PRODUCTS || [], CATS = window.CATEGORIES || [];
  function $(id) { return document.getElementById(id); }
  function el(tag, attrs, text) {
    var n = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) { n.setAttribute(k, attrs[k]); });
    if (text != null) n.textContent = text; return n;
  }
  function safeUrl(u) { return /^https:\/\/[^\s"'<>]+$/.test(String(u || '')) ? u : ''; }
  function waLink(msg) { return 'https://wa.me/' + S.wa + '?text=' + encodeURIComponent(msg); }
  /* Inline SVG icons (built with createElementNS — no external files, CSP-safe). */
  var NS = 'http://www.w3.org/2000/svg';
  var ICONS = {
    instagram: { stroke: true, shapes: [['rect', { x: 3, y: 3, width: 18, height: 18, rx: 5 }], ['circle', { cx: 12, cy: 12, r: 4 }], ['circle', { cx: 17.4, cy: 6.6, r: .6 }]] },
    facebook: { fill: true, shapes: [['path', { d: 'M13.5 21v-7.5h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.6-1.5h1.5V4.4c-.3 0-1.2-.1-2.2-.1-2.3 0-3.9 1.4-3.9 4v2.2H8v3h2.5V21h3z' }]] },
    whatsapp: { fill: true, shapes: [['path', { d: 'M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.3-.15-1.263-.465-2.403-1.485-.888-.795-1.484-1.77-1.66-2.07-.174-.3-.019-.465.13-.615.136-.135.301-.345.451-.52.146-.181.194-.301.297-.497.1-.21.05-.375-.025-.524-.075-.15-.672-1.62-.922-2.206-.24-.584-.487-.51-.672-.51-.172-.015-.371-.015-.571-.015-.2 0-.523.074-.797.359-.273.3-1.045 1.02-1.045 2.475s1.07 2.865 1.219 3.075c.149.18 2.095 3.195 5.076 4.483.709.3 1.263.489 1.694.626.712.226 1.36.194 1.872.118.571-.085 1.758-.719 2.006-1.413.248-.695.248-1.29.173-1.414-.074-.123-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413z' }]] }
  };
  function icon(name) {
    var d = ICONS[name], svg = document.createElementNS(NS, 'svg');
    svg.setAttribute('viewBox', '0 0 24 24'); svg.setAttribute('aria-hidden', 'true'); svg.setAttribute('focusable', 'false'); svg.setAttribute('class', 'ico');
    if (d.stroke) { svg.setAttribute('fill', 'none'); svg.setAttribute('stroke', 'currentColor'); svg.setAttribute('stroke-width', '1.8'); }
    else svg.setAttribute('fill', 'currentColor');
    d.shapes.forEach(function (sh) { var n = document.createElementNS(NS, sh[0]); Object.keys(sh[1]).forEach(function (k) { n.setAttribute(k, sh[1][k]); }); if (d.stroke && sh[1].r === .6) { n.setAttribute('fill', 'currentColor'); } svg.appendChild(n); });
    return svg;
  }
  function localPath(p) { return /^assets\/[\w\-\/]+\.(jpg|jpeg|png|webp)$/.test(p) ? p : ''; }

  /* ---------- WhatsApp buttons (persistent + inline) ---------- */
  document.querySelectorAll('[data-wa]').forEach(function (a) {
    a.setAttribute('href', waLink('Hi Skandha Interiors, I would like to enquire about your products.'));
    if (a.hasAttribute('data-icon')) a.insertBefore(icon('whatsapp'), a.firstChild);
  });

  /* ---------- social links + Instagram pop-up ---------- */
  var igUrl = safeUrl(S.social && S.social.instagram), fbUrl = safeUrl(S.social && S.social.facebook);
  document.querySelectorAll('[data-social]').forEach(function (box) {
    var a;
    if (igUrl) { a = el('a', { class: 'soc soc-ig', href: igUrl, 'data-ig': '1', target: '_blank', rel: 'noopener noreferrer', 'aria-label': 'Skandha Interiors on Instagram', title: 'Instagram' }); a.appendChild(icon('instagram')); box.appendChild(a); }
    if (fbUrl) { a = el('a', { class: 'soc soc-fb', href: fbUrl, target: '_blank', rel: 'noopener noreferrer', 'aria-label': 'Skandha Interiors on Facebook', title: 'Facebook' }); a.appendChild(icon('facebook')); box.appendChild(a); }
    a = el('a', { class: 'soc soc-wa', href: waLink('Hi Skandha Interiors, I would like to enquire about your products.'), target: '_blank', rel: 'noopener noreferrer', 'aria-label': 'Chat with Skandha Interiors on WhatsApp', title: 'WhatsApp' }); a.appendChild(icon('whatsapp')); box.appendChild(a);
  });
  var igPop = $('ig-pop'), lastFocus = null;
  function openLayer(layer, focusEl) { lastFocus = document.activeElement; layer.hidden = false; document.body.classList.add('lock'); (focusEl || layer.querySelector('button')).focus(); }
  function closeLayer(layer) { layer.hidden = true; document.body.classList.remove('lock'); if (lastFocus && lastFocus.focus) lastFocus.focus(); }
  if (igUrl) {
    $('ig-follow').setAttribute('href', igUrl); $('ig-follow').insertBefore(icon('instagram'), $('ig-follow').firstChild);
    document.querySelectorAll('a[data-ig]').forEach(function (a) { a.addEventListener('click', function (e) { e.preventDefault(); openLayer(igPop, $('ig-follow')); }); });
    $('ig-close').addEventListener('click', function () { closeLayer(igPop); });
    $('ig-later').addEventListener('click', function () { closeLayer(igPop); });
    $('ig-follow').addEventListener('click', function () { closeLayer(igPop); });
  }

  /* ---------- nav ---------- */
  var navBtn = $('nav-toggle'), nav = $('main-nav');
  navBtn.addEventListener('click', function () { var o = nav.classList.toggle('open'); navBtn.setAttribute('aria-expanded', o ? 'true' : 'false'); });
  nav.addEventListener('click', function (e) { if (e.target.closest('a')) { nav.classList.remove('open'); navBtn.setAttribute('aria-expanded', 'false'); } });
  $('year').textContent = new Date().getFullYear();

  /* ---------- products grid ---------- */
  var catName = {}; CATS.forEach(function (c) { catName[c[0]] = c[1]; });
  var activeCat = 'all';
  function renderTabs() {
    var wrap = $('filter-tabs'); wrap.textContent = '';
    CATS.forEach(function (c) {
      var b = el('button', { type: 'button', 'data-cat': c[0], 'aria-pressed': c[0] === activeCat ? 'true' : 'false' }, c[1]);
      b.addEventListener('click', function () { setCat(c[0]); }); wrap.appendChild(b);
    });
  }
  function setCat(c) { activeCat = c; renderTabs(); renderGrid(); }
  function renderGrid() {
    var grid = $('product-grid'); grid.textContent = '';
    var list = PRODUCTS.filter(function (p) { return activeCat === 'all' || p.category === activeCat; });
    list.forEach(function (p) {
      var card = el('article', { class: 'pcard' });
      var imgBtn = el('button', { class: 'pimg', type: 'button', 'aria-label': 'View photos of ' + p.name });
      imgBtn.appendChild(el('img', { src: localPath(p.images[0]), alt: p.name + ' — ' + p.size, loading: 'lazy', width: '400', height: '300' }));
      imgBtn.addEventListener('click', function () { openProduct(p); });
      var body = el('div', { class: 'pbody' });
      body.appendChild(el('span', { class: 'pcat' }, (catName[p.category] || '') + ' · ' + p.code));
      body.appendChild(el('h3', null, p.name));
      body.appendChild(el('p', null, p.summary));
      var acts = el('div', { class: 'pactions' });
      var v = el('button', { class: 'link-more', type: 'button' }, 'View details'); v.addEventListener('click', function () { openProduct(p); });
      var w = el('a', { class: 'icon-btn wa', href: waLink('Hi Skandha Interiors, I would like to enquire about: ' + p.name + ' (' + p.code + ', ' + p.size + ').'), target: '_blank', rel: 'noopener noreferrer', 'aria-label': 'Enquire about ' + p.name + ' on WhatsApp', title: 'Enquire on WhatsApp' }); w.appendChild(icon('whatsapp'));
      acts.appendChild(v); acts.appendChild(w);
      body.appendChild(acts); card.appendChild(imgBtn); card.appendChild(body); grid.appendChild(card);
    });
    $('result-count').textContent = list.length + (list.length === 1 ? ' product' : ' products');
  }
  document.querySelectorAll('[data-cat-link]').forEach(function (a) { a.addEventListener('click', function () { setCat(a.getAttribute('data-cat-link')); }); });
  renderTabs(); renderGrid();

  /* ---------- product slideshow dialog ---------- */
  var modal = $('modal'), cur = null, idx = 0;
  function show(i) {
    var imgs = cur.images; idx = (i + imgs.length) % imgs.length;
    var im = $('m-img'); im.setAttribute('src', localPath(imgs[idx])); im.setAttribute('alt', cur.name + ' — photo ' + (idx + 1) + ' of ' + imgs.length);
    $('m-count').textContent = 'Photo ' + (idx + 1) + ' of ' + imgs.length;
    $('m-thumbs').querySelectorAll('button').forEach(function (b, n) { b.setAttribute('aria-current', n === idx ? 'true' : 'false'); });
    var multi = imgs.length > 1; $('m-prev').hidden = !multi; $('m-next').hidden = !multi; $('m-thumbs').hidden = !multi;
  }
  function openProduct(p) {
    cur = p; $('m-cat').textContent = (catName[p.category] || '') + ' · ' + p.code; $('m-title').textContent = p.name; $('m-desc').textContent = p.description;
    var sp = $('m-specs'); sp.textContent = '';
    p.specs.forEach(function (r) { var tr = el('tr'); tr.appendChild(el('td', null, r[0])); tr.appendChild(el('td', null, r[1])); sp.appendChild(tr); });
    var ft = $('m-features'); ft.textContent = ''; p.features.forEach(function (f) { ft.appendChild(el('li', null, f)); });
    var th = $('m-thumbs'); th.textContent = '';
    p.images.forEach(function (src, n) { var b = el('button', { type: 'button', 'aria-label': 'Show photo ' + (n + 1) }); b.appendChild(el('img', { src: localPath(src), alt: '', loading: 'lazy', width: '64', height: '64' })); b.addEventListener('click', function () { show(n); }); th.appendChild(b); });
    $('m-wa').setAttribute('href', waLink('Hi Skandha Interiors, I would like to enquire about: ' + p.name + ' (' + p.code + ', ' + p.size + ').\nMy requirement: '));
    var mw = $('m-wa'); if (!mw.querySelector('svg')) mw.insertBefore(icon('whatsapp'), mw.firstChild);
    show(0); openLayer(modal, $('m-close'));
  }
  $('m-close').addEventListener('click', function () { closeLayer(modal); });
  $('m-prev').addEventListener('click', function () { show(idx - 1); });
  $('m-next').addEventListener('click', function () { show(idx + 1); });
  modal.addEventListener('click', function (e) { if (e.target === modal) closeLayer(modal); });
  (function swipe() { var x0 = null, f = $('m-img').parentElement;
    f.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    f.addEventListener('touchend', function (e) { if (x0 == null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) show(idx + (dx < 0 ? 1 : -1)); x0 = null; }, { passive: true }); })();
  document.addEventListener('keydown', function (e) {
    var layer = !modal.hidden ? modal : (igPop && !igPop.hidden ? igPop : null); if (!layer) return;
    if (e.key === 'Escape') closeLayer(layer);
    else if (layer === modal && e.key === 'ArrowRight') show(idx + 1);
    else if (layer === modal && e.key === 'ArrowLeft') show(idx - 1);
    else if (e.key === 'Tab') { // focus trap
      var f = layer.querySelectorAll('button:not([hidden]),a[href],input,textarea'); f = Array.prototype.filter.call(f, function (n) { return !n.hidden && n.offsetParent !== null; });
      if (!f.length) return; var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); } else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  });

  /* ---------- FAQ ---------- */
  var FAQ = [
    ['What is the difference between PVC, UPVC and WPC?', 'PVC panels are light and moisture-resistant, ideal for interior walls and ceilings. UPVC is a rigid, weather-resistant form used for exterior work. WPC (wood plastic composite) combines wood fibre and polymer for a wood-like look that resists water and termites.'],
    ['Can WPC exterior panels be used outdoors?', 'Yes. Our WPC exterior louvre panels (RAWE series) are made for facades and outdoor feature walls and are termite-resistant and waterproof.'],
    ['Do you supply only, or also install?', 'Both. We can measure your site, supply the panels and install them — or supply only if you have your own team.'],
    ['What sizes do the panels come in?', 'Seamless panels: 12 inches × 10 ft (3 panels attached). Pastel panels: 6 inches × 9.5 ft. WPC exterior: 8 inches × 9.5 ft. Mouldings: 8 ft lengths in several widths.'],
    ['Will the colour match the photos exactly?', 'Colours may vary slightly from photos because of lighting, screen settings and production variations. Ask us for a sample or visit our store to confirm the shade.'],
    ['How do I get a price?', 'Pricing depends on the product, area and quantity. Send an enquiry on WhatsApp or use the form and we will share a quote after confirming details.'],
    ['Do you work with architects, contractors and dealers?', 'Yes — trade and bulk enquiries are welcome. Mention your project size in the enquiry.'],
    ['Which areas do you serve?', 'We are based in Dadagapatty, Salem, and serve Salem and nearby districts. Message us your location to confirm.']
  ];
  var fl = $('faq-list');
  FAQ.forEach(function (qa, n) {
    var it = el('div', { class: 'faq-item' }), q = el('button', { class: 'faq-q', type: 'button', 'aria-expanded': 'false', 'aria-controls': 'faq-a' + n, id: 'faq-q' + n });
    q.appendChild(document.createTextNode(qa[0])); q.appendChild(el('span', { 'aria-hidden': 'true' }, '+'));
    var a = el('div', { class: 'faq-a', id: 'faq-a' + n, role: 'region', 'aria-labelledby': 'faq-q' + n }); a.appendChild(el('p', null, qa[1]));
    q.addEventListener('click', function () { var open = it.classList.toggle('open'); q.setAttribute('aria-expanded', open ? 'true' : 'false'); });
    it.appendChild(q); it.appendChild(a); fl.appendChild(it);
  });

  /* ---------- lead form ---------- */
  var form = $('lead-form'), status = $('form-status');
  function setErr(name, msg) { var f = form.elements[name].closest('.field'); $('e-' + name).textContent = msg || ''; f.setAttribute('data-invalid', msg ? 'true' : 'false'); form.elements[name].setAttribute('aria-invalid', msg ? 'true' : 'false'); return !msg; }
  function validate() {
    var v = function (n) { return form.elements[n].value.trim(); }, ok = true, first = null;
    function chk(n, msg) { var good = setErr(n, msg); if (!good && !first) first = n; ok = ok && good; }
    chk('name', v('name').length < 2 ? 'Please enter your name.' : '');
    chk('email', /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v('email')) ? '' : 'Please enter a valid email address.');
    chk('phone', /^(\+?\d[\d\s\-]{7,16})$/.test(v('phone')) ? '' : 'Please enter a valid phone number.');
    chk('message', v('message').length < 10 ? 'Please tell us a little more (at least 10 characters).' : '');
    chk('consent', form.elements.consent.checked ? '' : 'Please tick to give your consent.');
    if (first) form.elements[first].focus(); return ok;
  }
  form.addEventListener('submit', function (e) {
    e.preventDefault(); status.className = 'form-status'; status.textContent = '';
    if (!validate()) return;
    var btn = $('lead-submit'); btn.disabled = true; btn.textContent = 'Sending…';
    window.LeadHandler.submit({ name: form.elements.name.value, email: form.elements.email.value, phone: form.elements.phone.value,
      message: form.elements.message.value, consent: form.elements.consent.checked, website: form.elements.website.value })
      .then(function () { status.className = 'form-status ok'; status.textContent = 'Thank you! Your enquiry has been received. We will contact you shortly.'; form.reset(); })
      .catch(function (err) { status.className = 'form-status bad'; status.textContent = (err && err.message) || 'Something went wrong. Please try WhatsApp instead.'; })
      .then(function () { btn.disabled = false; btn.textContent = 'Send enquiry'; });
  });
})();
