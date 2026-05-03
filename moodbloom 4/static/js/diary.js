// diary.js

function updateCharCount(el) {
  const count = document.getElementById('char-count');
  if (count) count.textContent = el.value.length;
}

async function analyzeDiary() {
  const text = document.getElementById('diary-text').value.trim();
  if (!text || text.length < 5) {
    showToast('✍️ Please write at least a few words');
    return;
  }

  document.getElementById('diary-loading').classList.remove('hidden');
  document.getElementById('result-panel').classList.add('hidden');
  document.getElementById('analyze-btn').disabled = true;

  try {
    const res = await fetch('/api/predict_mood', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text })
    });
    const data = await res.json();

    document.getElementById('diary-loading').classList.add('hidden');
    document.getElementById('analyze-btn').disabled = false;

    if (data.error) { showToast('Error: ' + data.error); return; }

    // Show results
    document.getElementById('result-emoji').textContent = data.emoji;
    document.getElementById('result-mood').textContent = data.mood.charAt(0).toUpperCase() + data.mood.slice(1);
    document.getElementById('result-message').textContent = data.message;

    const moodCard = document.getElementById('result-panel');
    moodCard.style.background = `linear-gradient(135deg, ${data.color}44, var(--surface))`;
    moodCard.classList.remove('hidden');

    // Animate confidence
    setTimeout(() => {
      const fill = document.getElementById('conf-meter');
      const val = document.getElementById('conf-value');
      if (fill) fill.style.width = data.confidence + '%';
      if (val) val.textContent = data.confidence + '%';
    }, 200);

    // Tags
    const tags = { happy: ['😊 Positive', '🌟 Joyful', '💚 Upbeat'], sad: ['😢 Low', '💙 Melancholic', '🌧️ Down'], anxious: ['😰 Anxious', '⚡ Tense', '🌀 Worried'], neutral: ['😐 Calm', '⚖️ Steady', '🔵 Balanced'] };
    const tagsEl = document.getElementById('mood-tags');
    if (tagsEl) {
      tagsEl.innerHTML = (tags[data.mood] || []).map(t => `<span class="mood-tag">${t}</span>`).join('');
    }

    // Update tips
    const tipsEl = document.getElementById('tips-list');
    const tipsByMood = {
      happy: ['🎯 Channel your positivity into a creative project', '📸 Capture this feeling in your memory', '🤝 Reach out and spread the joy to someone', '✅ Great time to tackle a challenging task'],
      sad: ['🌿 A short walk in nature can lift your spirits', '📞 Talk to someone you trust today', '🛁 Practice self-care — you deserve it', '🎵 Listen to uplifting music or sounds'],
      anxious: ['🌬️ Try box breathing: 4 counts in, hold 4, out 4', '✍️ Write down your worries to externalize them', '🧘 Try a 5-minute guided meditation', '☕ Limit caffeine and stay hydrated'],
      neutral: ['🚀 A steady day is a great day to plan ahead', '🌱 Try learning something new today', '🎨 Explore a hobby to add some color', '📖 A good book can be a perfect companion']
    };
    if (tipsEl) {
      tipsEl.innerHTML = (tipsByMood[data.mood] || tipsByMood.neutral).map(t => `<div class="tip-item">${t}</div>`).join('');
    }

    showToast(`✨ Mood analyzed: ${data.mood.charAt(0).toUpperCase() + data.mood.slice(1)}`);

  } catch (err) {
    document.getElementById('diary-loading').classList.add('hidden');
    document.getElementById('analyze-btn').disabled = false;
    showToast('⚠️ Analysis failed. Is the server running?');
  }
}

function clearDiary() {
  document.getElementById('diary-text').value = '';
  document.getElementById('char-count').textContent = '0';
  document.getElementById('result-panel').classList.add('hidden');
}
