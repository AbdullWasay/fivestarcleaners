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

// Forms compose an email (static site, no server needed).
// To use a form service instead, set form.action and remove this handler.
document.querySelectorAll('form.form').forEach(function (f) {
  f.addEventListener('submit', function (e) {
    e.preventDefault();
    var lines = [];
    new FormData(f).forEach(function (v, k) { if (v) lines.push(k + ': ' + v); });
    var to = document.querySelector('a[href^="mailto:"]').getAttribute('href').replace('mailto:', '');
    location.href = 'mailto:' + to + '?subject=' + encodeURIComponent(f.dataset.subject) +
      '&body=' + encodeURIComponent(lines.join('\n'));
  });
});

// Scroll reveal
if ('IntersectionObserver' in window && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
  }, { threshold: .12 });
  document.querySelectorAll('.sec h2, .rows, .cols, .whys, .stats, .feat, .rvs, .steps, .split > *, .two > *, .perf, .why2').forEach(function (el) { el.classList.add('rv-on'); io.observe(el); });
}
