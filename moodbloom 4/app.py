"""
app.py — MoodBloom Flask Backend
REST API for mood detection, suggestions, clustering, and future prediction
"""
import ssl
import certifi

ssl._create_default_https_context = lambda: ssl.create_default_context(cafile=certifi.where())
import os
import re
import json
import sqlite3
import joblib
import numpy as np
import nltk
from datetime import datetime, date, timedelta
from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS

# ── NLTK setup ────────────────────────────────────────────────────────────────
for pkg in ['stopwords', 'wordnet', 'omw-1.4']:
    try:
        nltk.download(pkg, quiet=True)
    except Exception:
        pass

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

STOP_WORDS = set(stopwords.words('english'))
lemmatizer = WordNetLemmatizer()

app = Flask(__name__, template_folder='templates', static_folder='static')
CORS(app)

# ── Load Models ───────────────────────────────────────────────────────────────
MODELS = {}

def load_models():
    model_dir = 'models'
    files = {
        'mood': 'mood_model.pkl',
        'suggestion': 'suggestion_model.pkl',
        'suggestion_features': 'suggestion_features.pkl',
        'suggestions_map': 'suggestions_map.pkl',
        'cluster': 'cluster_model.pkl',
        'cluster_scaler': 'cluster_scaler.pkl',
        'cluster_mapping': 'cluster_mapping.pkl',
        'cluster_names': 'cluster_names.pkl',
        'cluster_features': 'cluster_features.pkl',
        'nn': 'nn_model.pkl',
        'nn_scaler': 'nn_scaler.pkl',
        'nn_features': 'nn_features.pkl',
        'nn_label_encoder': 'nn_label_encoder.pkl',
    }
    for key, fname in files.items():
        path = os.path.join(model_dir, fname)
        if os.path.exists(path):
            MODELS[key] = joblib.load(path)
        else:
            print(f"⚠️  Model not found: {path} — run training scripts first")

load_models()

# ── Database ──────────────────────────────────────────────────────────────────
DB_PATH = 'data/moodbloom.db'

def get_db():
    os.makedirs('data', exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS mood_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            mood TEXT NOT NULL,
            confidence REAL,
            input_text TEXT,
            sleep_hours REAL,
            stress_level INTEGER,
            activity_level INTEGER,
            social_interaction INTEGER,
            cluster_label TEXT,
            suggestion_label TEXT,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# ── Text Preprocessing ────────────────────────────────────────────────────────
def preprocess(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r'[^a-z\s]', '', text)
    tokens = text.split()
    tokens = [lemmatizer.lemmatize(w) for w in tokens if w not in STOP_WORDS and len(w) > 2]
    return ' '.join(tokens)

MOOD_EMOJIS = {
    'happy': '😊',
    'sad': '😢',
    'anxious': '😰',
    'neutral': '😐'
}

MOOD_COLORS = {
    'happy': '#B8EAD9',
    'sad': '#A7C7E7',
    'anxious': '#FFD6CC',
    'neutral': '#E8E8E8'
}

# ── Routes ────────────────────────────────────────────────────────────────────
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/diary')
def diary():
    return render_template('diary.html')

@app.route('/questionnaire')
def questionnaire():
    return render_template('questionnaire.html')

@app.route('/analytics')
def analytics():
    return render_template('analytics.html')

@app.route('/prediction')
def prediction():
    return render_template('prediction.html')

# ── API: Predict Mood ─────────────────────────────────────────────────────────
@app.route('/api/predict_mood', methods=['POST'])
def predict_mood():
    data = request.get_json()
    text = data.get('text', '').strip()
    if not text:
        return jsonify({'error': 'No text provided'}), 400

    if 'mood' not in MODELS:
        # Fallback: TextBlob sentiment
        from textblob import TextBlob
        polarity = TextBlob(text).sentiment.polarity
        if polarity > 0.2:
            mood, conf = 'happy', 0.72
        elif polarity < -0.2:
            mood, conf = 'sad', 0.68
        elif polarity < -0.05:
            mood, conf = 'anxious', 0.65
        else:
            mood, conf = 'neutral', 0.70
    else:
        clean = preprocess(text)
        mood = MODELS['mood'].predict([clean])[0]
        probs = MODELS['mood'].predict_proba([clean])[0]
        conf = float(max(probs))

    # Save to DB
    conn = get_db()
    conn.execute(
        'INSERT INTO mood_logs (date, mood, confidence, input_text) VALUES (?, ?, ?, ?)',
        (date.today().isoformat(), mood, conf, text)
    )
    conn.commit()
    conn.close()

    return jsonify({
        'mood': mood,
        'emoji': MOOD_EMOJIS.get(mood, '😐'),
        'color': MOOD_COLORS.get(mood, '#E8E8E8'),
        'confidence': round(conf * 100, 1),
        'message': get_mood_message(mood)
    })

def get_mood_message(mood):
    messages = {
        'happy': "You're radiating positive energy today! Keep it up 🌟",
        'sad': "It's okay to feel sad. Be gentle with yourself today 💙",
        'anxious': "Take a deep breath. You've got this, one step at a time 🌿",
        'neutral': "A calm and steady day. That's perfectly fine 😊"
    }
    return messages.get(mood, "Thank you for checking in today!")

# ── API: Get Suggestion ───────────────────────────────────────────────────────
@app.route('/api/get_suggestion', methods=['POST'])
def get_suggestion():
    data = request.get_json()
    try:
        sleep = float(data.get('sleep_hours', 7))
        stress = int(data.get('stress_level', 5))
        activity = int(data.get('activity_level', 2))
        social = int(data.get('social_interaction', 2))
        mood_score = int(data.get('mood_score', 3))
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid input values'}), 400

    features = [sleep, stress, activity, social, mood_score]

    if 'suggestion' in MODELS:
        label_id = int(MODELS['suggestion'].predict([features])[0])
    else:
        # Rule-based fallback
        if sleep < 5 or stress >= 8:
            label_id = 0
        elif stress >= 6:
            label_id = 1
        elif activity <= 1:
            label_id = 2
        elif social <= 1:
            label_id = 3
        else:
            label_id = 4

    suggestions_map = MODELS.get('suggestions_map', {
        0: {'label': 'Rest & Recover', 'tips': ['🛌 Get more sleep', '🧘 Meditate', '📵 Limit screens']},
        1: {'label': 'Stress Management', 'tips': ['🌬️ Breathe deeply', '✍️ Journal', '🚶 Walk']},
        2: {'label': 'Stay Active', 'tips': ['🏃 Exercise', '🤸 Yoga', '🚴 Cycle']},
        3: {'label': 'Social Connection', 'tips': ['📞 Call a friend', '☕ Meet someone', '🤝 Join a group']},
        4: {'label': 'Balanced & Thriving', 'tips': ['✅ Keep it up!', '🎯 Set new goals', '🌟 Gratitude practice']},
    })

    suggestion = suggestions_map.get(label_id, suggestions_map[4])

    # Cluster the user too
    cluster_result = cluster_user_internal(sleep, stress, activity, social, mood_score)

    # Save to DB
    conn = get_db()
    today = date.today().isoformat()
    existing = conn.execute('SELECT id FROM mood_logs WHERE date=? AND sleep_hours IS NOT NULL', (today,)).fetchone()
    if existing:
        conn.execute('''UPDATE mood_logs SET sleep_hours=?, stress_level=?, activity_level=?,
                        social_interaction=?, cluster_label=?, suggestion_label=? WHERE id=?''',
                     (sleep, stress, activity, social, cluster_result.get('label'), suggestion['label'], existing['id']))
    else:
        mood = 'neutral'
        if stress >= 7: mood = 'anxious'
        elif mood_score >= 4: mood = 'happy'
        elif mood_score <= 2: mood = 'sad'
        conn.execute('''INSERT INTO mood_logs (date, mood, confidence, sleep_hours, stress_level,
                        activity_level, social_interaction, cluster_label, suggestion_label)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                     (today, mood, 0.75, sleep, stress, activity, social,
                      cluster_result.get('label'), suggestion['label']))
    conn.commit()
    conn.close()

    return jsonify({
        'suggestion_id': label_id,
        'suggestion_label': suggestion['label'],
        'tips': suggestion['tips'],
        'cluster': cluster_result
    })

# ── API: Cluster User ─────────────────────────────────────────────────────────
def cluster_user_internal(sleep, stress, activity, social, mood_score):
    if 'cluster' not in MODELS:
        if stress >= 7: return {'label': 'Stressed Warrior', 'emoji': '😓', 'color': '#FF8B94', 'advice': 'Focus on recovery.'}
        elif mood_score >= 4: return {'label': 'Thriving Mind', 'emoji': '🌟', 'color': '#B8EAD9', 'advice': 'You\'re thriving!'}
        else: return {'label': 'Balanced Soul', 'emoji': '⚖️', 'color': '#A7C7E7', 'advice': 'Good balance!'}

    features = np.array([[sleep, stress, activity, social, mood_score]])
    scaled = MODELS['cluster_scaler'].transform(features)
    raw_cluster = int(MODELS['cluster'].predict(scaled)[0])
    mapping = MODELS.get('cluster_mapping', {0: 0, 1: 1, 2: 2})
    cluster_id = mapping.get(raw_cluster, raw_cluster)
    cluster_names = MODELS.get('cluster_names', {
        0: {'label': 'Stressed Warrior', 'emoji': '😓', 'color': '#FF8B94', 'advice': 'Focus on recovery.'},
        1: {'label': 'Balanced Soul', 'emoji': '⚖️', 'color': '#A7C7E7', 'advice': 'Good balance!'},
        2: {'label': 'Thriving Mind', 'emoji': '🌟', 'color': '#B8EAD9', 'advice': 'You\'re thriving!'},
    })
    return cluster_names.get(cluster_id, cluster_names[1])

@app.route('/api/cluster_user', methods=['POST'])
def cluster_user():
    data = request.get_json()
    try:
        sleep = float(data.get('sleep_hours', 7))
        stress = int(data.get('stress_level', 5))
        activity = int(data.get('activity_level', 2))
        social = int(data.get('social_interaction', 2))
        mood_score = int(data.get('mood_score', 3))
    except (ValueError, TypeError):
        return jsonify({'error': 'Invalid input'}), 400
    return jsonify(cluster_user_internal(sleep, stress, activity, social, mood_score))

# ── API: Predict Future Mood ──────────────────────────────────────────────────
@app.route('/api/predict_future', methods=['POST'])
def predict_future():
    conn = get_db()
    logs = conn.execute(
        'SELECT mood FROM mood_logs ORDER BY date DESC LIMIT 3'
    ).fetchall()
    conn.close()

    if len(logs) < 1:
        return jsonify({
            'predicted_mood': 'neutral',
            'emoji': '😐',
            'confidence': 65.0,
            'message': 'Log more moods for accurate predictions!',
            'color': '#E8E8E8'
        })

    moods = [row['mood'] for row in logs]
    # Pad if fewer than 3
    while len(moods) < 3:
        moods.append(moods[-1])

    d1, d2, d3 = moods[2], moods[1], moods[0]
    MOOD_SCORES = {'happy': 4, 'sad': 1, 'anxious': 2, 'neutral': 3}
    scores = [MOOD_SCORES.get(d, 3) for d in [d1, d2, d3]]

    feature_vals = {
        'day1_happy': int(d1=='happy'), 'day1_sad': int(d1=='sad'),
        'day1_anxious': int(d1=='anxious'), 'day1_neutral': int(d1=='neutral'),
        'day2_happy': int(d2=='happy'), 'day2_sad': int(d2=='sad'),
        'day2_anxious': int(d2=='anxious'), 'day2_neutral': int(d2=='neutral'),
        'day3_happy': int(d3=='happy'), 'day3_sad': int(d3=='sad'),
        'day3_anxious': int(d3=='anxious'), 'day3_neutral': int(d3=='neutral'),
        'avg_mood_score': np.mean(scores),
        'mood_trend': scores[2] - scores[0],
        'mood_variance': float(np.var(scores))
    }

    if 'nn' in MODELS:
        nn_features = MODELS.get('nn_features', list(feature_vals.keys()))
        X = np.array([[feature_vals.get(f, 0) for f in nn_features]])
        X_scaled = MODELS['nn_scaler'].transform(X)
        pred_encoded = MODELS['nn'].predict(X_scaled)[0]
        probs = MODELS['nn'].predict_proba(X_scaled)[0]
        conf = float(max(probs))
        # Decode label
        le = MODELS.get('nn_label_encoder')
        predicted = le.inverse_transform([pred_encoded])[0] if le else str(pred_encoded)
    else:
        # Fallback: simple rule
        recent_score = np.mean(scores)
        if recent_score >= 3.5: predicted, conf = 'happy', 0.72
        elif recent_score <= 1.5: predicted, conf = 'sad', 0.68
        elif recent_score <= 2.5: predicted, conf = 'anxious', 0.65
        else: predicted, conf = 'neutral', 0.70

    return jsonify({
        'predicted_mood': predicted,
        'emoji': MOOD_EMOJIS.get(predicted, '😐'),
        'color': MOOD_COLORS.get(predicted, '#E8E8E8'),
        'confidence': round(conf * 100, 1),
        'based_on': moods,
        'message': f"Based on your last {len(set(moods))} mood patterns"
    })

# ── API: Dashboard Data ───────────────────────────────────────────────────────
@app.route('/api/dashboard', methods=['GET'])
def dashboard():
    conn = get_db()
    # Last 30 days
    since = (date.today() - timedelta(days=30)).isoformat()
    logs = conn.execute(
        'SELECT date, mood, confidence, stress_level FROM mood_logs WHERE date >= ? ORDER BY date',
        (since,)
    ).fetchall()

    # Streak
    all_dates = conn.execute('SELECT DISTINCT date FROM mood_logs ORDER BY date DESC').fetchall()
    streak = 0
    check = date.today()
    for row in all_dates:
        if row['date'] == check.isoformat():
            streak += 1
            check -= timedelta(days=1)
        else:
            break

    conn.close()

    mood_history = [{'date': r['date'], 'mood': r['mood'], 'confidence': r['confidence']} for r in logs]
    mood_counts = {}
    for r in logs:
        mood_counts[r['mood']] = mood_counts.get(r['mood'], 0) + 1

    stress_data = [{'date': r['date'], 'stress': r['stress_level']} for r in logs if r['stress_level']]
    today_log = next((r for r in reversed(logs) if r['date'] == date.today().isoformat()), None)

    return jsonify({
        'streak': streak,
        'total_logs': len(logs),
        'mood_history': mood_history,
        'mood_distribution': mood_counts,
        'stress_data': stress_data,
        'today': {
            'mood': today_log['mood'] if today_log else None,
            'confidence': today_log['confidence'] if today_log else None,
        }
    })

# ── API: Seed Demo Data ───────────────────────────────────────────────────────
@app.route('/api/seed_demo', methods=['POST'])
def seed_demo():
    moods = ['happy', 'neutral', 'anxious', 'happy', 'sad', 'neutral', 'happy',
             'anxious', 'happy', 'neutral', 'sad', 'happy', 'neutral', 'happy', 'happy']
    conn = get_db()
    for i, mood in enumerate(moods):
        day = (date.today() - timedelta(days=len(moods)-1-i)).isoformat()
        exists = conn.execute('SELECT id FROM mood_logs WHERE date=?', (day,)).fetchone()
        if not exists:
            conn.execute(
                '''INSERT INTO mood_logs (date, mood, confidence, sleep_hours, stress_level,
                   activity_level, social_interaction) VALUES (?, ?, ?, ?, ?, ?, ?)''',
                (day, mood, round(np.random.uniform(0.65, 0.95), 2),
                 round(np.random.uniform(5, 9), 1),
                 np.random.randint(2, 9),
                 np.random.randint(1, 5),
                 np.random.randint(1, 5))
            )
    conn.commit()
    conn.close()
    return jsonify({'status': 'ok', 'message': 'Demo data seeded!'})

if __name__ == '__main__':
    app.run(debug=True, port=5003)
