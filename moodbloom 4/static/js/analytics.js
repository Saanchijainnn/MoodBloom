// analytics.js

const MOOD_COLORS = { happy: '#B8EAD9', sad: '#A7C7E7', anxious: '#FFD6CC', neutral: '#E8E8E8' };
const MOOD_NUMS = { happy: 4, neutral: 3, anxious: 2, sad: 1 };

async function loadAnalytics() {
  try {
    const res = await fetch('/api/dashboard');
    const data = await res.json();

    renderLineChart(data.mood_history || []);
    renderPieChart(data.mood_distribution || {});
    renderStressChart(data.stress_data || []);
    renderInsights(data);

  } catch (err) {
    console.error('Analytics error:', err);
  }
}

function chartDefaults() {
  const dark = document.body.getAttribute('data-theme') === 'dark';
  return {
    grid: dark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)',
    text: dark ? '#8A9DBB' : '#718096'
  };
}

function renderLineChart(history) {
  const canvas = document.getElementById('analyticsLineChart');
  if (!canvas) return;
  const { grid, text } = chartDefaults();

  const labels = history.map(d => new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }));
  const values = history.map(d => MOOD_NUMS[d.mood] || 3);
  const confs = history.map(d => (d.confidence || 0.7) * 100);

  new Chart(canvas, {
    type: 'line',
    data: {
      labels,
      datasets: [
        {
          label: 'Mood Score',
          data: values,
          borderColor: '#7EB8D9',
          backgroundColor: 'rgba(126,184,217,0.12)',
          tension: 0.4, fill: true,
          pointBackgroundColor: values.map(v => v === 4 ? '#6EC4A8' : v === 1 ? '#FF8B94' : v === 2 ? '#FFB5A7' : '#A7C7E7'),
          pointRadius: 5, yAxisID: 'y'
        },
        {
          label: 'Confidence %',
          data: confs,
          borderColor: '#D5C8F0',
          backgroundColor: 'rgba(213,200,240,0.1)',
          tension: 0.4, fill: false,
          borderDash: [5, 5], pointRadius: 3, yAxisID: 'y2'
        }
      ]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { labels: { color: text, font: { family: "'Sora', sans-serif" } } } },
      scales: {
        y: { min: 0, max: 5, ticks: { color: text, callback: v => ({ 1: 'Sad', 2: 'Anx', 3: 'Neutral', 4: 'Happy' }[v] || '') }, grid: { color: grid } },
        y2: { min: 0, max: 100, position: 'right', ticks: { color: text, callback: v => v + '%' }, grid: { display: false } },
        x: { ticks: { color: text, maxTicksLimit: 10 }, grid: { color: grid } }
      }
    }
  });
}

function renderPieChart(dist) {
  const canvas = document.getElementById('analyticsPieChart');
  if (!canvas) return;
  const { text } = chartDefaults();

  const labels = Object.keys(dist);
  const values = Object.values(dist);
  const colors = labels.map(l => MOOD_COLORS[l] || '#ccc');

  new Chart(canvas, {
    type: 'doughnut',
    data: {
      labels: labels.map(l => l.charAt(0).toUpperCase() + l.slice(1)),
      datasets: [{ data: values, backgroundColor: colors, borderWidth: 0, hoverOffset: 8 }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } }
    }
  });

  // Custom legend
  const legend = document.getElementById('pie-legend');
  if (legend) {
    legend.innerHTML = labels.map((l, i) =>
      `<div class="pie-leg-item">
        <div class="pie-leg-dot" style="background:${colors[i]}"></div>
        <span>${l.charAt(0).toUpperCase() + l.slice(1)}: ${values[i]}</span>
      </div>`
    ).join('');
  }
}

function renderStressChart(stressData) {
  const canvas = document.getElementById('analyticsStressChart');
  if (!canvas) return;
  const { grid, text } = chartDefaults();

  const labels = stressData.map(d => new Date(d.date).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }));
  const values = stressData.map(d => d.stress || 0);

  new Chart(canvas, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Stress Level',
        data: values,
        backgroundColor: values.map(v => v >= 7 ? 'rgba(255,139,148,0.8)' : v >= 5 ? 'rgba(255,214,204,0.8)' : 'rgba(184,234,217,0.8)'),
        borderRadius: 8, borderSkipped: false
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { min: 0, max: 10, ticks: { color: text }, grid: { color: grid } },
        x: { ticks: { color: text }, grid: { display: false } }
      }
    }
  });
}

function renderInsights(data) {
  const history = data.mood_history || [];
  document.getElementById('ins-days').textContent = history.length;

  const dist = data.mood_distribution || {};
  const sorted = Object.entries(dist).sort((a, b) => b[1] - a[1]);
  if (sorted.length) {
    const emojis = { happy: '😊', sad: '😢', anxious: '😰', neutral: '😐' };
    document.getElementById('ins-best').textContent = (emojis[sorted[0][0]] || '') + ' ' + sorted[0][0];
    document.getElementById('ins-worst').textContent = (emojis[sorted[sorted.length - 1][0]] || '') + ' ' + sorted[sorted.length - 1][0];
  }

  const confs = history.filter(d => d.confidence).map(d => d.confidence);
  if (confs.length) {
    const avg = confs.reduce((a, b) => a + b, 0) / confs.length;
    document.getElementById('ins-conf').textContent = Math.round(avg * 100) + '%';
  }
}

loadAnalytics();
