// questionnaire.js

let currentStep = 1;
const totalSteps = 5;
const answers = { sleep: 7, stress: 5, activity: 2, social: 2, mood_score: 3 };

function updateProgress() {
  const pct = (currentStep / totalSteps) * 100;
  document.getElementById('progress-fill').style.width = pct + '%';
  document.getElementById('current-step').textContent = currentStep;
  document.getElementById('prev-btn').style.display = currentStep > 1 ? '' : 'none';
  const nextBtn = document.getElementById('next-btn');
  const submitBtn = document.getElementById('submit-btn');
  if (currentStep === totalSteps) {
    nextBtn.classList.add('hidden');
    submitBtn.classList.remove('hidden');
  } else {
    nextBtn.classList.remove('hidden');
    submitBtn.classList.add('hidden');
  }
}

function showQuestion(step) {
  for (let i = 1; i <= totalSteps; i++) {
    const q = document.getElementById('q' + i);
    if (q) q.classList.toggle('hidden', i !== step);
    if (q && i === step) q.classList.add('active');
    else if (q) q.classList.remove('active');
  }
  updateProgress();
}

function nextQuestion() {
  if (currentStep < totalSteps) {
    currentStep++;
    showQuestion(currentStep);
  }
}

function prevQuestion() {
  if (currentStep > 1) {
    currentStep--;
    showQuestion(currentStep);
  }
}

function updateSlider(key, val) {
  answers[key] = parseFloat(val);
  const el = document.getElementById(key + '-val');
  if (el) el.textContent = val;
}

function selectStress(val) {
  answers.stress = val;
  document.getElementById('stress-val').textContent = val;
  document.querySelectorAll('.stress-btn').forEach(b => {
    b.classList.toggle('selected', parseInt(b.dataset.val) === val);
  });
}

function selectOption(key, val, el) {
  answers[key] = val;
  el.closest('.option-cards').querySelectorAll('.opt-card').forEach(c => c.classList.remove('selected'));
  el.classList.add('selected');
}

function selectMoodScore(val) {
  answers.mood_score = val;
  document.getElementById('mood-score-val').textContent = val;
  document.querySelectorAll('.mood-rate-btn').forEach((b, i) => {
    b.classList.toggle('selected', i + 1 === val);
  });
}

async function submitQuestionnaire() {
  const btn = document.getElementById('submit-btn');
  btn.textContent = '⏳ Processing...';
  btn.disabled = true;

  try {
    const res = await fetch('/api/get_suggestion', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        sleep_hours: answers.sleep,
        stress_level: answers.stress,
        activity_level: answers.activity,
        social_interaction: answers.social,
        mood_score: answers.mood_score
      })
    });
    const data = await res.json();

    // Show results
    document.getElementById('q-form').classList.add('hidden');
    const results = document.getElementById('q-results');
    results.classList.remove('hidden');

    // Cluster
    const cluster = data.cluster || {};
    document.getElementById('cluster-emoji').textContent = cluster.emoji || '⚖️';
    document.getElementById('cluster-label').textContent = cluster.label || 'Balanced Soul';
    document.getElementById('cluster-advice').textContent = cluster.advice || '';
    results.style.background = `linear-gradient(135deg, ${cluster.color || '#A7C7E7'}22, var(--surface))`;

    // Suggestion
    document.getElementById('suggestion-label').textContent = data.suggestion_label || '';
    const tipsGrid = document.getElementById('q-tips-grid');
    tipsGrid.innerHTML = (data.tips || []).map(t => `<div class="q-tip">${t}</div>`).join('');

    showToast('✨ Insights ready!');

  } catch (err) {
    showToast('⚠️ Could not get insights. Is the server running?');
    btn.textContent = '✨ Get My Insights';
    btn.disabled = false;
  }
}

function resetQuestionnaire() {
  currentStep = 1;
  Object.assign(answers, { sleep: 7, stress: 5, activity: 2, social: 2, mood_score: 3 });
  document.getElementById('q-form').classList.remove('hidden');
  document.getElementById('q-results').classList.add('hidden');
  document.getElementById('submit-btn').textContent = '✨ Get My Insights';
  document.getElementById('submit-btn').disabled = false;
  showQuestion(1);
}

// Init
showQuestion(1);
