// Section links: a click or tap on a heading's link icon also copies that
// section's full address. The listener sits on document, so it outlives
// hydration and in-site page changes. publish.yml loads this file on every
// page; the icon itself is styled there too.
document.addEventListener('click', function (e) {
  var a = e.target.closest && e.target.closest('a.anchor-heading');
  if (!a || !navigator.clipboard || e.metaKey || e.ctrlKey || e.shiftKey) return;
  navigator.clipboard.writeText(a.href).then(function () {
    a.classList.add('shko-copied');
    setTimeout(function () { a.classList.remove('shko-copied'); }, 1600);
  }, function () {});
});
