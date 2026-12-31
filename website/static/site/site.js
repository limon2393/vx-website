(function () {
  var b = document.querySelector('.menu-btn'), n = document.getElementById('nav');
  b.addEventListener('click', function () { var open = b.getAttribute('aria-expanded') !== 'true'; b.setAttribute('aria-expanded', open); n.classList.toggle('is-open', open); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && n.classList.contains('is-open')) { b.click(); b.focus(); } });
  document.querySelectorAll('input[name=system]').forEach(function (r) { r.addEventListener('change', function () {
    document.querySelectorAll('.sys-text p').forEach(function (p) { p.hidden = p.dataset.for !== r.value; });
    document.dispatchEvent(new CustomEvent('vx:system', { detail: r.value })); }); });
  document.querySelectorAll('input[name=cat]').forEach(function (r) { r.addEventListener('change', function () {
    document.querySelectorAll('.projs-page .proj').forEach(function (p) { p.hidden = r.value !== '' && p.dataset.cat !== r.value; }); }); });
})();
