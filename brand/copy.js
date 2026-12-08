// Copy-to-clipboard for any element with data-copy="<text>" (src/View/Seo.sky).
// A same-origin file, so it runs under the strict Content-Security-Policy.
document.addEventListener('click', function (e) {
  var btn = e.target && e.target.closest && e.target.closest('[data-copy]');
  if (!btn) return;
  e.preventDefault();
  var text = btn.getAttribute('data-copy') || '';
  if (!navigator.clipboard) return;
  navigator.clipboard.writeText(text).then(function () {
    var original = btn.textContent;
    btn.textContent = 'Copied!';
    setTimeout(function () { btn.textContent = original; }, 1500);
  }).catch(function () {});
});
