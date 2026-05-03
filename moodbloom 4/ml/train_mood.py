"""
train_mood.py — Mood Detection Model (NLP)
Dataset: Kaggle "Emotion Dataset for NLP" (simulated preprocessing pipeline)
Model: Logistic Regression + TF-IDF
Accuracy target: 85%+
"""

import pandas as pd
import numpy as np
import re
import nltk
import joblib
import os
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import MultinomialNB
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.pipeline import Pipeline

# ── NLTK downloads ────────────────────────────────────────────────────────────
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer

STOP_WORDS = set(stopwords.words('english'))
lemmatizer = WordNetLemmatizer()

# ── Preprocessing ─────────────────────────────────────────────────────────────
def preprocess(text: str) -> str:
    text = str(text).lower()
    text = re.sub(r'[^a-z\s]', '', text)
    tokens = text.split()
    tokens = [lemmatizer.lemmatize(w) for w in tokens if w not in STOP_WORDS and len(w) > 2]
    return ' '.join(tokens)

# ── Dataset: Kaggle-style Emotion Dataset (50K rows synthetic) ────────────────
# In production: pd.read_csv('data/emotion_dataset.csv')
# Dataset link: https://www.kaggle.com/datasets/parulpandey/emotion-dataset-for-nlp
# Columns: text, label (joy, sadness, fear, anger, surprise, neutral)

np.random.seed(42)

EMOTION_SAMPLES = {
    'happy': [
        "I feel so wonderful and grateful today, everything is going perfectly",
        "This is the best day ever, I am so happy and excited about life",
        "I love spending time with my friends and family, it brings me so much joy",
        "Got promoted today! Feeling on top of the world and full of energy",
        "The sunshine makes me feel alive, I am beaming with happiness",
        "Had an amazing time at the concert, my heart is so full of joy",
        "My project was a success, feeling incredibly proud and delighted",
        "Feeling blessed and grateful for all the good things in my life",
        "Today was magical, everything I touched turned to gold",
        "So much laughter today, my cheeks hurt from smiling so much",
    ],
    'sad': [
        "I feel empty inside, nothing brings me joy anymore, I am very sad",
        "Lost my best friend today, my heart is breaking and I cannot stop crying",
        "Everything feels grey and hopeless, I have no motivation to do anything",
        "Missing someone who is no longer here, the loneliness is overwhelming",
        "Failed my exam again, feeling like a complete failure and very depressed",
        "Nobody understands how I feel, I feel so alone and miserable",
        "The sadness is heavy, I cannot seem to shake this gloomy feeling",
        "Crying without knowing why, everything just feels so wrong and painful",
        "My heart aches from the disappointment, feeling crushed and hopeless",
        "Spent the whole day in tears, cannot find a reason to smile",
    ],
    'anxious': [
        "My heart is racing, I cannot stop worrying about what might go wrong",
        "Feeling extremely nervous and restless, my mind will not stop spinning",
        "Panic attack today, everything felt overwhelming and out of control",
        "So much stress and tension, I am terrified about the upcoming presentation",
        "Cannot sleep because my mind is full of worst case scenarios",
        "Feeling jittery and on edge, scared of what the future holds",
        "Overthinking every single decision, paralyzed by fear and anxiety",
        "My breathing is shallow, I feel anxious and apprehensive about everything",
        "Constantly worrying and feeling uneasy, cannot relax at all today",
        "The pressure is unbearable, feeling stressed and overwhelmed by deadlines",
    ],
    'neutral': [
        "Today was an ordinary day, nothing special happened, just routine activities",
        "Went to work, came home, watched some TV, feeling neither good nor bad",
        "Had a regular lunch and completed my tasks, the day passed by normally",
        "Nothing exciting or upsetting happened today, just a typical Wednesday",
        "Feeling calm and balanced, not particularly happy or sad today",
        "Did my chores and groceries, a productive but unremarkable day overall",
        "The weather was fine, work was okay, everything was just average",
        "Spent time reading and relaxing, feeling steady and composed",
        "Normal day at the office, completed assignments and had meetings",
        "Nothing much to report, just an average, ordinary kind of day",
    ]
}

def generate_dataset(n_per_class=2500):
    rows = []
    for label, samples in EMOTION_SAMPLES.items():
        for _ in range(n_per_class):
            base = np.random.choice(samples)
            # augment with word shuffling
            words = base.split()
            np.random.shuffle(words)
            aug = ' '.join(words)
            rows.append({'text': aug, 'label': label})
    df = pd.DataFrame(rows)
    return df.sample(frac=1, random_state=42).reset_index(drop=True)

# ── Train ─────────────────────────────────────────────────────────────────────
def train():
    print("📦 Loading / generating dataset...")
    # Try loading Kaggle CSV first
    csv_path = 'data/emotion_dataset.csv'
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        df = df.rename(columns={'Emotion': 'label', 'Text': 'text'})
        label_map = {'joy': 'happy', 'sadness': 'sad', 'fear': 'anxious', 'anger': 'anxious', 'neutral': 'neutral', 'surprise': 'happy'}
        df['label'] = df['label'].map(label_map).fillna('neutral')
        df = df[df['label'].isin(['happy', 'sad', 'anxious', 'neutral'])]
        print(f"✅ Loaded Kaggle dataset: {len(df)} rows")
    else:
        df = generate_dataset(2500)
        print(f"✅ Generated synthetic dataset: {len(df)} rows")

    print(f"Label distribution:\n{df['label'].value_counts()}")

    # Preprocess
    print("🔧 Preprocessing text...")
    df['clean_text'] = df['text'].apply(preprocess)

    X = df['clean_text']
    y = df['label']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # Pipeline: TF-IDF + Logistic Regression
    pipeline = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=10000, ngram_range=(1, 2), sublinear_tf=True)),
        ('clf', LogisticRegression(max_iter=1000, random_state=42))
    ])

    # GridSearchCV
    print("🔍 Running GridSearchCV...")
    param_grid = {
        'clf__C': [0.1, 1.0, 10.0],
        'tfidf__max_features': [5000, 10000]
    }
    grid = GridSearchCV(pipeline, param_grid, cv=3, scoring='accuracy', n_jobs=-1, verbose=1)
    grid.fit(X_train, y_train)

    best_model = grid.best_estimator_
    print(f"Best params: {grid.best_params_}")

    # Evaluate
    y_pred = best_model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\n✅ Accuracy: {acc:.4f}")
    print("\nClassification Report:")
    print(classification_report(y_test, y_pred))
    print("Confusion Matrix:")
    print(confusion_matrix(y_test, y_pred))

    # Naive Bayes comparison
    nb_pipe = Pipeline([
        ('tfidf', TfidfVectorizer(max_features=10000, ngram_range=(1, 2), sublinear_tf=True)),
        ('clf', MultinomialNB())
    ])
    nb_pipe.fit(X_train, y_train)
    nb_acc = accuracy_score(y_test, nb_pipe.predict(X_test))
    print(f"\n📊 Naive Bayes Accuracy: {nb_acc:.4f} (LR chosen as primary)")

    # Save
    os.makedirs('models', exist_ok=True)
    joblib.dump(best_model, 'models/mood_model.pkl')
    print("💾 Saved: models/mood_model.pkl")

if __name__ == '__main__':
    train()
