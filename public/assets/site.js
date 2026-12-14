// Mobile menu
var btn = document.querySelector('.menu-btn'), nav = document.getElementById('nav');
if (btn) btn.addEventListener('click', function () {
  var open = nav.classList.toggle('open');
  btn.setAttribute('aria-expanded', open);
});

// Pre-fill contact form from ?type=&service=&sector=
var p = new URLSearchParams(location.search);
['type', 'service', 'sector'].forEach(function (k) {
  var el = document.getElementById('f-' + k);
  if (el && p.get(k)) el.value = p.get(k);
});

// Forms post to /api/enquiry, which emails the FSC inbox. If the service is
// unavailable the visitor is offered an email fallback instead of losing their message.
var CONTACT_EMAIL = 'info@fivestarcleaners.uk', CONTACT_TEL = '020 8064 3560';
document.querySelectorAll('form.form').forEach(function (f) {
  var status = document.createElement('div');
  status.className = 'form-status'; status.setAttribute('role', 'status'); status.setAttribute('aria-live', 'polite'); status.hidden = true;
  f.appendChild(status);
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var btn = f.querySelector('button[type=submit]'), label = btn.textContent;
    var fields = {}, website = '';
    new FormData(f).forEach(function (v, k) { if (k === 'website') website = v; else if (v) fields[k] = fields[k] ? fields[k] + ', ' + v : v; });
    var subject = f.dataset.subject;
    btn.disabled = true; btn.textContent = 'Sending…'; status.hidden = true; status.className = 'form-status';
    fetch('/api/enquiry', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ subject: subject, fields: fields, website: website }) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (d) { return { ok: r.ok, d: d }; }); })
      .then(function (res) {
        if (!res.ok) throw res.d;
        f.reset();
        status.innerHTML = '<h3>Thank you, your enquiry has been sent.</h3><p>We will reply as soon as we can. If it is urgent, call <a href="tel:' + CONTACT_TEL.replace(/ /g, '') + '">' + CONTACT_TEL + '</a> or email <a href="mailto:' + CONTACT_EMAIL + '">' + CONTACT_EMAIL + '</a>.</p>';
        status.hidden = false; status.scrollIntoView({ behavior: 'smooth', block: 'center' });
      })
      .catch(function (d) {
        var body = Object.keys(fields).map(function (k) { return k + ': ' + fields[k]; }).join('\n');
        var mail = 'mailto:' + CONTACT_EMAIL + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
        status.className = 'form-status err';
        status.innerHTML = '<h3>Sorry, we could not send that automatically.</h3><p>' + ((d && d.message) || 'Please try again, or contact us directly:') + '</p><p><a href="' + mail + '">Email your enquiry to ' + CONTACT_EMAIL + '</a> or call <a href="tel:' + CONTACT_TEL.replace(/ /g, '') + '">' + CONTACT_TEL + '</a>.</p>';
        status.hidden = false;
      })
      .then(function () { btn.disabled = false; btn.textContent = label; });
  });
});

// Scroll reveal
if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: .12 });
  document.querySelectorAll('.sec h2, .rows, .cols, .whys, .stats, .feat, .rvs, .steps, .split > *, .two > *, .perf, .why2').forEach(function (el) { el.classList.add('rv-on'); io.observe(el); });
}
