/* Lead submission layer.
   MODE 1 (real): if the optional Node server (server/server.js) is running, the form is POSTed to /api/lead with a CSRF token
                  (double-submit cookie). Leads are appended to data/leads.json.
   MODE 2 (mock): on any static host (or opening index.html directly) the lead is only saved in this browser (localStorage)
                  so the form can be demonstrated without a backend.
   TO GO LIVE ON A STATIC HOST: replace the body of mockSubmit() with a fetch() to your real endpoint
   (e.g. a form service, Google Apps Script, Formspree) — keep the same payload shape and still send over HTTPS.
   Client-side checks are for convenience only; always validate again on the server. */
(function () {
  'use strict';
  var API = { csrf: '/api/csrf', lead: '/api/lead' };       // <-- change if your backend lives elsewhere
  var MOCK_KEY = 'skandha_leads_mock_v1', RL_KEY = 'skandha_lead_rl_v1';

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
  function mockSubmit(lead) {
    return new Promise(function (resolve) {
      var all = []; try { all = JSON.parse(localStorage.getItem(MOCK_KEY)) || []; } catch (e) {}
      lead.receivedAt = new Date().toISOString(); all.push(lead);
      try { localStorage.setItem(MOCK_KEY, JSON.stringify(all.slice(-50))); } catch (e) {}
      setTimeout(function () { resolve({ ok: true, mode: 'mock' }); }, 400);
    });
  }
  function serverSubmit(lead) {
    return fetch(API.csrf, { credentials: 'same-origin', headers: { Accept: 'application/json' } })
      .then(function (r) { if (!r.ok) throw new Error('no-server'); return r.json(); })
      .then(function (t) {
        return fetch(API.lead, { method: 'POST', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': t.token }, body: JSON.stringify(lead) });
      })
      .then(function (r) { return r.json().then(function (j) { if (!r.ok) throw new Error(j.error || 'failed'); return { ok: true, mode: 'server' }; }); });
  }
  window.LeadHandler = {
    sanitize: sanitize,
    submit: function (payload) {
      if (payload.website) return Promise.resolve({ ok: true, mode: 'ignored' });     // honeypot hit: pretend success
      if (!rateOk()) return Promise.reject(new Error('Too many enquiries in a short time. Please wait a few minutes or WhatsApp us.'));
      var lead = sanitize(payload);
      if (!/^https?:$/.test(location.protocol) || typeof fetch !== 'function') return mockSubmit(lead);
      return serverSubmit(lead).catch(function (e) { if (e && e.message === 'no-server' || e instanceof TypeError) return mockSubmit(lead); throw e; });
    }
  };
})();
