"""
train_nn.py — Future Mood Prediction using MLPClassifier
NO TensorFlow — pure scikit-learn
Input: previous 3-day mood data
Output: next-day mood prediction
"""

import pandas as pd
import numpy as np
import joblib
import os
from sklearn.neural_network import MLPClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report

np.random.seed(42)

MOOD_LABELS = ['happy', 'sad', 'anxious', 'neutral']
MOOD_SCORES = {'happy': 4, 'sad': 1, 'anxious': 2, 'neutral': 3}

def generate_sequence_data(n_sequences=10000):
    """Generate 3-day mood sequences with next-day prediction."""
    rows = []
    for _ in range(n_sequences):
        # Generate 4-day sequence (3 input + 1 target)
        sequence = []
        current = np.random.choice(MOOD_LABELS)
        for day in range(4):
            sequence.append(current)
            # Mood transitions with realistic probabilities
            if current == 'happy':
                current = np.random.choice(MOOD_LABELS, p=[0.5, 0.1, 0.1, 0.3])
            elif current == 'sad':
                current = np.random.choice(MOOD_LABELS, p=[0.1, 0.4, 0.3, 0.2])
            elif current == 'anxious':
                current = np.random.choice(MOOD_LABELS, p=[0.1, 0.2, 0.4, 0.3])
            else:
                current = np.random.choice(MOOD_LABELS, p=[0.3, 0.2, 0.2, 0.3])

        d1, d2, d3, target = sequence

        # Feature engineering from 3-day history
        scores = [MOOD_SCORES[d] for d in [d1, d2, d3]]
        row = {
            'day1_happy': int(d1 == 'happy'),
            'day1_sad': int(d1 == 'sad'),
            'day1_anxious': int(d1 == 'anxious'),
            'day1_neutral': int(d1 == 'neutral'),
            'day2_happy': int(d2 == 'happy'),
            'day2_sad': int(d2 == 'sad'),
            'day2_anxious': int(d2 == 'anxious'),
            'day2_neutral': int(d2 == 'neutral'),
            'day3_happy': int(d3 == 'happy'),
            'day3_sad': int(d3 == 'sad'),
            'day3_anxious': int(d3 == 'anxious'),
            'day3_neutral': int(d3 == 'neutral'),
            'avg_mood_score': np.mean(scores),
            'mood_trend': scores[2] - scores[0],  # improving or declining
            'mood_variance': np.var(scores),
            'target': target
        }
        rows.append(row)
    return pd.DataFrame(rows)

def train():
    print("📦 Generating sequence dataset for future mood prediction...")
    df = generate_sequence_data(10000)

    feature_cols = [c for c in df.columns if c != 'target']
    X = df[feature_cols].values
    y = df['target'].values

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    scaler = StandardScaler()
    X_train_s = scaler.fit_transform(X_train)
    X_test_s = scaler.transform(X_test)

    print("🧠 Training MLPClassifier (neural network)...")
    mlp = MLPClassifier(
        hidden_layer_sizes=(128, 64, 32),
        activation='relu',
        solver='adam',
        max_iter=500,
        random_state=42,
        learning_rate_init=0.001,
        early_stopping=True,
        validation_fraction=0.1,
        verbose=False
    )
    mlp.fit(X_train_s, y_train)

    y_pred = mlp.predict(X_test_s)
    acc = accuracy_score(y_test, y_pred)
    print(f"\n✅ MLP Accuracy: {acc:.4f}")
    print(classification_report(y_test, y_pred))

    os.makedirs('models', exist_ok=True)
    joblib.dump(mlp, 'models/nn_model.pkl')
    joblib.dump(scaler, 'models/nn_scaler.pkl')
    joblib.dump(feature_cols, 'models/nn_features.pkl')
    print("💾 Saved: models/nn_model.pkl")

if __name__ == '__main__':
    train()
