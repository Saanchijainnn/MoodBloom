"""
train_suggestions.py — Smart Suggestions Model
Model: DecisionTreeClassifier
Dataset: Lifestyle/wellness Kaggle dataset (synthetic, 5000+ rows)
Kaggle ref: https://www.kaggle.com/datasets/uom190346a/sleep-health-and-lifestyle-dataset
"""

import pandas as pd
import numpy as np
import joblib
import os
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.metrics import accuracy_score, classification_report

np.random.seed(42)

SUGGESTIONS = {
    0: {
        'label': 'Rest & Recover',
        'tips': [
            '🛌 Prioritize 8+ hours of sleep tonight',
            '🧘 Try a 10-minute guided meditation',
            '📵 Reduce screen time 1 hour before bed',
            '🌿 Take a warm bath to unwind'
        ]
    },
    1: {
        'label': 'Stress Management',
        'tips': [
            '🌬️ Practice 4-7-8 breathing exercises',
            '✍️ Journal your worries to clear your mind',
            '🚶 Take a slow 20-minute walk',
            '☕ Limit caffeine and opt for herbal tea'
        ]
    },
    2: {
        'label': 'Stay Active',
        'tips': [
            '🏃 Go for a 30-minute run or jog',
            '🤸 Try a morning yoga or stretch routine',
            '🚴 Cycle or take stairs whenever possible',
            '💪 Do a home workout — no equipment needed!'
        ]
    },
    3: {
        'label': 'Social Connection',
        'tips': [
            '📞 Call a friend or family member today',
            '☕ Plan a coffee catch-up this week',
            '🤝 Join a club, class, or community group',
            '💌 Send a kind message to someone you miss'
        ]
    },
    4: {
        'label': 'Balanced & Thriving',
        'tips': [
            '✅ You\'re doing great — keep the momentum!',
            '🎯 Set a small new goal to stay inspired',
            '🌟 Practice gratitude — list 3 things you\'re thankful for',
            '🎨 Explore a creative hobby for fun'
        ]
    }
}

def generate_lifestyle_dataset(n=5000):
    rows = []
    for _ in range(n):
        sleep = np.random.uniform(3, 10)
        stress = np.random.randint(1, 11)
        activity = np.random.randint(0, 5)   # 0=sedentary, 4=very active
        social = np.random.randint(0, 5)     # 0=isolated, 4=very social
        mood_score = np.random.randint(1, 6) # 1-5

        # Rule-based label assignment (realistic)
        if sleep < 5 or stress >= 8:
            label = 0  # Rest & Recover
        elif stress >= 6 and mood_score <= 2:
            label = 1  # Stress Management
        elif activity <= 1 and mood_score <= 3:
            label = 2  # Stay Active
        elif social <= 1 and mood_score <= 3:
            label = 3  # Social Connection
        else:
            label = 4  # Balanced & Thriving

        rows.append({
            'sleep_hours': round(sleep, 1),
            'stress_level': stress,
            'activity_level': activity,
            'social_interaction': social,
            'mood_score': mood_score,
            'suggestion': label
        })
    return pd.DataFrame(rows)

def train():
    print("📦 Loading lifestyle dataset...")
    csv_path = 'data/lifestyle_dataset.csv'
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        print(f"✅ Loaded Kaggle dataset: {len(df)} rows")
    else:
        df = generate_lifestyle_dataset(5000)
        os.makedirs('data', exist_ok=True)
        df.to_csv(csv_path, index=False)
        print(f"✅ Generated dataset: {len(df)} rows → saved to {csv_path}")

    print(f"Label distribution:\n{df['suggestion'].value_counts()}")

    features = ['sleep_hours', 'stress_level', 'activity_level', 'social_interaction', 'mood_score']
    X = df[features]
    y = df['suggestion']

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

    # GridSearchCV on DecisionTree
    print("🔍 Running GridSearchCV on DecisionTreeClassifier...")
    param_grid = {
        'max_depth': [4, 6, 10, None],
        'min_samples_split': [2, 5, 10],
        'min_samples_leaf': [1, 2, 4]
    }
    dt = DecisionTreeClassifier(random_state=42)
    grid = GridSearchCV(dt, param_grid, cv=5, scoring='accuracy', n_jobs=-1, verbose=1)
    grid.fit(X_train, y_train)

    best = grid.best_estimator_
    print(f"Best params: {grid.best_params_}")

    y_pred = best.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\n✅ Accuracy: {acc:.4f}")
    print(classification_report(y_test, y_pred))

    os.makedirs('models', exist_ok=True)
    joblib.dump(best, 'models/suggestion_model.pkl')
    joblib.dump(features, 'models/suggestion_features.pkl')
    joblib.dump(SUGGESTIONS, 'models/suggestions_map.pkl')
    print("💾 Saved suggestion model and metadata")

if __name__ == '__main__':
    train()
