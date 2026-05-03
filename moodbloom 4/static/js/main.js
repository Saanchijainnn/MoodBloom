// main.js — Shared utilities

// Date display
(function () {
  const el = document.getElementById('current-date');
  if (el) {
    const now = new Date();
    el.textContent = now.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
  }
})();

// Toast notification
function showToast(msg, duration = 3000) {
  const t = document.getElementById('toast');
  if (!t) return;
  t.textContent = msg;
  t.classList.add('show');
  setTimeout(() => t.classList.remove('show'), duration);
}

// Fetch streak for sidebar badge
async function loadStreak() {
  try {
    const res = await fetch('/api/dashboard');
    const data = await res.json();
    const el = document.getElementById('streak-count');
    if (el) el.textContent = data.streak || 0;
    const stat = document.getElementById('stat-streak');
    if (stat) stat.textContent = data.streak || 0;
  } catch (_) {}
}
loadStreak();
