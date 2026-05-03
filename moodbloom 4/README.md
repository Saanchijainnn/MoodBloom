# 🌸 MoodBloom — AI Mental Health Companion

> A full-stack, data-driven mental wellness web app built with Python + Flask + scikit-learn.  
> **Internship-ready | Portfolio-worthy | Kaggle-powered ML**

---

## 📁 Project Structure

```
moodbloom/
├── app.py                    ← Flask backend (REST API + routes)
├── setup.py                  ← One-click setup & model training
├── requirements.txt          ← Python dependencies
│
├── ml/
│   ├── train_mood.py         ← Mood detection (LR + TF-IDF)
│   ├── train_suggestions.py  ← Smart suggestions (Decision Tree)
│   ├── train_clusters.py     ← User clustering (KMeans)
│   └── train_nn.py           ← Future mood prediction (MLP)
│
├── models/                   ← Trained .pkl files (auto-generated)
│   ├── mood_model.pkl
│   ├── suggestion_model.pkl
│   ├── cluster_model.pkl
│   └── nn_model.pkl
│
├── data/                     ← SQLite DB + datasets
│   ├── moodbloom.db          ← Auto-created on first run
│   └── emotion_dataset.csv   ← (optional) Kaggle dataset
│
├── static/
│   ├── css/main.css          ← Glassmorphism UI
│   └── js/
│       ├── main.js
│       ├── theme.js          ← Dark mode toggle
│       ├── dashboard.js      ← Charts + stats
│       ├── diary.js          ← Diary analysis
│       ├── questionnaire.js  ← Check-in flow
│       ├── analytics.js      ← Deep analytics
│       └── prediction.js     ← Future forecasting
│
└── templates/
    ├── base.html             ← Shared layout + sidebar
    ├── index.html            ← Dashboard
    ├── diary.html            ← Diary entry
    ├── questionnaire.html    ← Daily check-in
    ├── analytics.html        ← Analytics page
    └── prediction.html       ← Prediction insights
```

---

## 🚀 Quick Start

```bash
# 1. Install & train everything
python setup.py

# 2. Run the app
python app.py

# 3. Open browser
# → http://localhost:5000
```

---

## 🔥 Using Kaggle Datasets (Recommended)

Download these datasets for better accuracy:

| Model | Kaggle Dataset | Link |
|-------|---------------|------|
| Mood Detection | Emotion Dataset for NLP | https://www.kaggle.com/datasets/parulpandey/emotion-dataset-for-nlp |
| Suggestions | Sleep Health & Lifestyle | https://www.kaggle.com/datasets/uom190346a/sleep-health-and-lifestyle-dataset |

```bash
# Place CSV files in data/ folder:
data/emotion_dataset.csv    ← columns: Text, Emotion
data/lifestyle_dataset.csv  ← columns: sleep, stress, activity, social, suggestion
```

The training scripts auto-detect these files. If not found, they generate high-quality synthetic data (5,000–10,000 rows).

---

## 🤖 Machine Learning Models

### 1. 🎯 Mood Detection (NLP)
- **Model**: Logistic Regression with GridSearchCV
- **Vectorizer**: TF-IDF (bigrams, 10K features)
- **Preprocessing**: Lowercase → Stopword removal → Lemmatization
- **Classes**: happy | sad | anxious | neutral
- **Accuracy**: ~85%+

### 2. 🌳 Smart Suggestions
- **Model**: DecisionTreeClassifier with GridSearchCV
- **Features**: sleep_hours, stress_level, activity_level, social_interaction, mood_score
- **Output**: 5 personalized suggestion categories

### 3. 🔍 Pattern Clustering  
- **Model**: KMeans (k=3)
- **Scaler**: StandardScaler
- **Clusters**: Stressed Warrior | Balanced Soul | Thriving Mind
- **Metric**: Silhouette Score

### 4. 🧠 Future Mood Prediction
- **Model**: MLPClassifier (128→64→32 hidden layers)
- **Input**: Last 3 days of mood data + engineered features
- **NO TensorFlow** — pure scikit-learn

---

## 🔌 REST API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/predict_mood` | Analyze diary text → mood + confidence |
| POST | `/api/get_suggestion` | Questionnaire → suggestion + cluster |
| POST | `/api/cluster_user` | Get user type cluster |
| POST | `/api/predict_future` | Neural network mood forecast |
| GET | `/api/dashboard` | All dashboard data |
| POST | `/api/seed_demo` | Load demo data for testing |

---

## 🎨 UI Features

- **Glassmorphism** cards with backdrop blur
- **Dark mode** toggle (LocalStorage persistent)
- **Animated** mood emoji + floating blobs
- **Chart.js** — Line, Pie, Bar charts
- **Confidence meter** with animated fill
- **Responsive** sidebar navigation
- **5 Pages**: Dashboard, Diary, Check-in, Analytics, Predictions

---

## 📊 Evaluation Metrics

All models evaluated with:
- Accuracy Score
- Classification Report (precision, recall, F1)
- Confusion Matrix
- GridSearchCV (cross-validated hyperparameter tuning)

---

## 💡 Fallback Logic

If models aren't trained yet, the app uses:
- **TextBlob** sentiment analysis for mood detection
- **Rule-based** logic for suggestions and clustering

This ensures the app always works even before training.

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3.10+ + Flask 3.0 |
| ML | scikit-learn, pandas, numpy, nltk |
| NLP | TF-IDF, Logistic Regression, TextBlob |
| Frontend | HTML5 + CSS3 + Vanilla JS |
| Charts | Chart.js 4.4 |
| Storage | SQLite (via Python's built-in sqlite3) |
| Fonts | Sora + DM Sans (Google Fonts) |

---

## 🎓 For Students

This project demonstrates:
1. **End-to-end ML pipeline** (data → train → serve → UI)
2. **NLP preprocessing** (tokenization, stopwords, lemmatization, TF-IDF)
3. **REST API design** with Flask
4. **Model serialization** with joblib (.pkl files)
5. **Frontend-backend integration** (fetch API)
6. **Data visualization** with Chart.js
7. **SQLite** for persistent storage

Perfect for: **internship applications, GitHub portfolio, resume projects**
