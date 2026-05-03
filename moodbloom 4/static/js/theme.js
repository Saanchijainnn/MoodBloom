// theme.js — Dark Mode Toggle with LocalStorage
(function () {
  const saved = localStorage.getItem('moodbloom-theme') || 'light';
  document.body.setAttribute('data-theme', saved);
  updateIcon(saved);

  function updateIcon(theme) {
    const el = document.getElementById('theme-icon');
    if (el) el.textContent = theme === 'dark' ? '☀️' : '🌙';
  }

  window.toggleTheme = function () {
    const current = document.body.getAttribute('data-theme');
    const next = current === 'dark' ? 'light' : 'dark';
    document.body.setAttribute('data-theme', next);
    localStorage.setItem('moodbloom-theme', next);
    updateIcon(next);
  };
})();
