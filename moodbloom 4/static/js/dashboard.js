// dashboard.js — Dashboard charts and data loading

const MOOD_COLORS = {
  happy: '#B8EAD9',
  sad: '#A7C7E7',
  anxious: '#FFD6CC',
  neutral: '#E8E8E8'
};

const MOOD_NUMS = { happy: 4, neutral: 3, anxious: 2, sad: 1 };

let lineChart, pieChart, barChart;

async function loadDashboard() {
  try {
    const res = await fetch('/api/dashboard');
    const data = await res.json();

    // Today mood
    const todayEl = document.getElementById('dashboard-mood');
    const emojiEl = document.getElementById('dashboard-emoji');
    const confBar = document.getElementById('dashboard-conf-bar');
    const confText = document.getElementById('dashboard-conf-text');

    if (data.today && data.today.mood) {
      const emojis = { happy: '😊', sad: '😢', anxious: '😰', neutral: '😐' };
      todayEl.textContent = data.today.mood.charAt(0).toUpperCase() + data.today.mood.slice(1);
      emojiEl.textContent = emojis[data.today.mood] || '😐';
      const pct = Math.round((data.today.confidence || 0) * 100);
      setTimeout(() => { confBar.style.width = pct + '%'; }, 200);
      confText.textContent = `Confidence: ${pct}%`;
    }

    // Stats
    const logEl = document.getElementById('stat-logs');
    if (logEl) logEl.textContent = data.total_logs || 0;

    const topMood = Object.entries(data.mood_distribution || {})
      .sort((a, b) => b[1] - a[1])[0];
    const topEl = document.getElementById('stat-top-mood');
    if (topEl && topMood) topEl.textContent = topMood[0].charAt(0).toUpperCase() + topMood[0].slice(1);

    // Charts
    renderLineChart(data.mood_history || []);
    renderPieChart(data.mood_distribution || {});
    renderStressChart(data.stress_data || []);

  } catch (err) {
    console.error('Dashboard error:', err);
  }
}

function getChartDefaults() {
  const dark = document.body.getAttribute('data-theme') === 'dark';
  return {
    gridColor: dark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)',
    textColor: dark ? '#8A9DBB' : '#718096',
    fontFamily: "'Sora', sans-serif"
  };
}

function renderLineChart(moodHistory) {
  const canvas = document.getElementById('moodLineChart');
  if (!canvas) return;
  if (lineChart) lineChart.destroy();

  const { gridColor, textColor } = getChartDefaults();

  const labels = moodHistory.map(d => {
    const date = new Date(d.date);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  });
  const values = moodHistory.map(d => MOOD_NUMS[d.mood] || 3);

  lineChart = new Chart(canvas, {
    type: 'line',
    data: {
      labels,
      datasets: [{
        label: 'Mood Score',
        data: values,
        borderColor: '#7EB8D9',
        backgroundColor: 'rgba(126, 184, 217, 0.1)',
        tension: 0.4,
        fill: true,
        pointBackgroundColor: values.map(v => {
          if (v === 4) return '#6EC4A8';
          if (v === 1) return '#FF8B94';
          if (v === 2) return '#FFB5A7';
          return '#A7C7E7';
        }),
        pointRadius: 5,
        pointHoverRadius: 8
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: ctx => {
              const map = { 1: '😢 Sad', 2: '😰 Anxious', 3: '😐 Neutral', 4: '😊 Happy' };
              return map[ctx.raw] || ctx.raw;
            }
          }
        }
      },
      scales: {
        y: {
          min: 0, max: 5,
          ticks: {
            color: textColor,
            callback: v => ({ 1: 'Sad', 2: 'Anxious', 3: 'Neutral', 4: 'Happy' }[v] || ''),
            font: { family: "'Sora', sans-serif", size: 11 }
          },
          grid: { color: gridColor }
        },
        x: {
          ticks: { color: textColor, font: { family: "'Sora', sans-serif", size: 11 }, maxTicksLimit: 10 },
          grid: { color: gridColor }
        }
      }
    }
  });
}

function renderPieChart(dist) {
  const canvas = document.getElementById('moodPieChart');
  if (!canvas) return;
  if (pieChart) pieChart.destroy();

  const labels = Object.keys(dist);
  const values = Object.values(dist);
  const colors = labels.map(l => MOOD_COLORS[l] || '#ccc');

  pieChart = new Chart(canvas, {
    type: 'doughnut',
    data: {
      labels: labels.map(l => l.charAt(0).toUpperCase() + l.slice(1)),
      datasets: [{ data: values, backgroundColor: colors, borderWidth: 2, borderColor: 'transparent', hoverOffset: 6 }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: {
        legend: {
          position: 'bottom',
          labels: { color: getChartDefaults().textColor, font: { family: "'Sora', sans-serif", size: 11 }, padding: 12 }
        }
      }
    }
  });
}

function renderStressChart(stressData) {
  const canvas = document.getElementById('stressBarChart');
  if (!canvas) return;
  if (barChart) barChart.destroy();

  const { gridColor, textColor } = getChartDefaults();
  const labels = stressData.slice(-10).map(d => {
    const dt = new Date(d.date);
    return dt.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
  });
  const values = stressData.slice(-10).map(d => d.stress || 0);

  barChart = new Chart(canvas, {
    type: 'bar',
    data: {
      labels,
      datasets: [{
        label: 'Stress Level',
        data: values,
        backgroundColor: values.map(v => v >= 7 ? '#FF8B94' : v >= 5 ? '#FFD6CC' : '#B8EAD9'),
        borderRadius: 8,
        borderSkipped: false
      }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        y: { min: 0, max: 10, ticks: { color: textColor, font: { family: "'Sora', sans-serif", size: 11 } }, grid: { color: gridColor } },
        x: { ticks: { color: textColor, font: { family: "'Sora', sans-serif", size: 11 } }, grid: { display: false } }
      }
    }
  });
}

async function seedDemo() {
  try {
    const res = await fetch('/api/seed_demo', { method: 'POST' });
    const data = await res.json();
    showToast('🌱 Demo data loaded!');
    setTimeout(() => loadDashboard(), 500);
  } catch (err) {
    showToast('Error seeding data');
  }
}

loadDashboard();
