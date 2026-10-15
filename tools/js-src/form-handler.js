/* Lead submission layer (used only when site.config.json has "formMode": "server").
   Posts the enquiry to the Node server in server/server.js: GET /api/csrf, then POST /api/lead with the token
   (double-submit cookie CSRF protection). To use a different backend (CRM, form service, serverless function),
   change API below — or replace the body of submit() — and keep sending over HTTPS.
   Client-side checks are for convenience only; always validate again on the server. */
(function () {
  'use strict';
  var API = { csrf: '/api/csrf', lead: '/api/lead' };
  var RL_KEY = 'skandha_lead_rl_v1';

  function clean(s, max) { return String(s == null ? '' : s).replace(/[\u0000-\u0008\u000B-\u001F\u007F]/g, ' ').replace(/[<>]/g, '').trim().slice(0, max); }
  function sanitize(p) {
    return { name: clean(p.name, 80), email: clean(p.email, 120).toLowerCase(), phone: clean(p.phone, 18),
             message: clean(p.message, 1000), consent: p.consent === true, source: 'website' };
  }
  function rateOk() {
    var now = Date.now(), a = [];
    try { a = JSON.parse(localStorage.getItem(RL_KEY)) || []; } catch (e) { a = []; }
    a = a.filter(function (t) { return now - t < 600000; });
    if (a.length >= 3) return false;
    a.push(now); try { localStorage.setItem(RL_KEY, JSON.stringify(a)); } catch (e) {}
    return true;
  }
  window.LeadHandler = {
    sanitize: sanitize,
    submit: function (payload) {
      if (payload.website) return Promise.resolve({ ok: true });                       // honeypot hit: pretend success
      if (!rateOk()) return Promise.reject(new Error('Too many enquiries in a short time. Please wait a few minutes or call us.'));
      var lead = sanitize(payload);
      return fetch(API.csrf, { credentials: 'same-origin', headers: { Accept: 'application/json' } })
        .then(function (r) { if (!r.ok) throw new Error('Enquiry service unavailable. Please call us instead.'); return r.json(); })
        .then(function (t) {
          return fetch(API.lead, { method: 'POST', credentials: 'same-origin',
            headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': t.token }, body: JSON.stringify(lead) });
        })
        .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || 'Could not send. Please call us instead.'); return { ok: true }; }); });
    }
  };
})();
