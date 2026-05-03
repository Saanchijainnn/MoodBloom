// prediction.js

const MOOD_EMOJIS_MAP = { happy: '😊', sad: '😢', anxious: '😰', neutral: '😐' };

const ADVICE_MAP = {
  happy: ['🌟 Your positivity forecast is bright — spread the joy!', '🎯 Great day to tackle challenging goals', '🤝 Connect with others and share your good energy', '📖 Use this energy for learning something new'],
  sad: ['🌿 Plan a gentle walk in nature tomorrow', '📞 Schedule a call with a friend', '🛁 Prepare a self-care routine in advance', '🎵 Create a comforting playlist tonight'],
  anxious: ['🌬️ Plan a morning breathing exercise', '✍️ Write tomorrow\'s worries down tonight to process them', '🧘 Schedule 10 minutes of meditation', '📵 Consider a short digital detox period'],
  neutral: ['🚀 A balanced day — good for planning and organizing', '🌱 Try something small but new', '🎨 Explore a creative outlet', '🌸 Practice gratitude — note 3 things you\'re thankful for']
};

async function loadPrediction() {
  document.getElementById('pred-loading').classList.remove('hidden');
  document.getElementById('pred-result').classList.add('hidden');

  try {
    const res = await fetch('/api/predict_future', { method: 'POST', headers: { 'Content-Type': 'application/json' } });
    const data = await res.json();

    document.getElementById('pred-loading').classList.add('hidden');
    document.getElementById('pred-result').classList.remove('hidden');

    document.getElementById('pred-emoji').textContent = data.emoji;
    document.getElementById('pred-mood').textContent = data.predicted_mood.charAt(0).toUpperCase() + data.predicted_mood.slice(1);
    document.getElementById('pred-message').textContent = data.message || '';
    document.getElementById('based-on').textContent = `Based on: ${(data.based_on || []).join(' → ')}`;

    setTimeout(() => {
      const fill = document.getElementById('pred-conf-fill');
      const pct = document.getElementById('pred-conf-pct');
      if (fill) fill.style.width = data.confidence + '%';
      if (pct) pct.textContent = data.confidence + '%';
    }, 300);

    // Timeline
    const moods = data.based_on || [];
    ['tl-3', 'tl-2', 'tl-1'].forEach((id, i) => {
      const el = document.getElementById(id);
      if (el) {
        const mood = moods[i] || '?';
        el.textContent = (MOOD_EMOJIS_MAP[mood] || '❓') + '\n' + mood;
        el.style.fontSize = '0.78rem';
      }
    });
    const predTl = document.getElementById('tl-pred');
    if (predTl) predTl.textContent = data.emoji + '\n' + data.predicted_mood;

    // Advice
    const adviceList = document.getElementById('advice-list');
    if (adviceList) {
      const items = ADVICE_MAP[data.predicted_mood] || ADVICE_MAP.neutral;
      adviceList.innerHTML = items.map(a => `<div class="advice-item">${a}</div>`).join('');
    }

  } catch (err) {
    document.getElementById('pred-loading').classList.add('hidden');
    document.getElementById('pred-result').classList.remove('hidden');
    document.getElementById('pred-emoji').textContent = '❓';
    document.getElementById('pred-mood').textContent = 'No data yet';
    document.getElementById('pred-message').textContent = 'Log some moods first, then check back!';
  }
}

loadPrediction();
