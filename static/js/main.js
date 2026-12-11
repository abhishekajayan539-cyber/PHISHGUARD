document.querySelectorAll('.pg-tab').forEach(function (tab) {
  tab.addEventListener('click', function () {
    document.querySelectorAll('.pg-tab').forEach(function (t) { t.classList.remove('active'); });
    document.querySelectorAll('.pg-pane').forEach(function (p) { p.hidden = true; });
    tab.classList.add('active');
    document.getElementById(tab.dataset.target).hidden = false;
  });
});
