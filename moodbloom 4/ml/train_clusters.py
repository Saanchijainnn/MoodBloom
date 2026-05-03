"""
train_clusters.py — KMeans User Pattern Detection
Groups users into: Stressed | Balanced | Happy
"""

import pandas as pd
import numpy as np
import joblib
import os
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score

np.random.seed(42)

CLUSTER_NAMES = {
    0: {'label': 'Stressed Warrior', 'emoji': '😓', 'color': '#FF8B94', 'advice': 'High stress detected. Focus on recovery and relaxation.'},
    1: {'label': 'Balanced Soul', 'emoji': '⚖️', 'color': '#A7C7E7', 'advice': 'You\'re maintaining a good balance. Keep it up!'},
    2: {'label': 'Thriving Mind', 'emoji': '🌟', 'color': '#B8EAD9', 'advice': 'You\'re thriving! Share your positive energy with others.'},
}

def generate_cluster_data(n=8000):
    rows = []
    # Stressed cluster
    for _ in range(n // 3):
        rows.append({
            'sleep_hours': np.random.uniform(3, 6),
            'stress_level': np.random.uniform(7, 10),
            'activity_level': np.random.uniform(0, 2),
            'social_interaction': np.random.uniform(0, 2),
            'mood_score': np.random.uniform(1, 3)
        })
    # Balanced cluster
    for _ in range(n // 3):
        rows.append({
            'sleep_hours': np.random.uniform(6, 8),
            'stress_level': np.random.uniform(3, 6),
            'activity_level': np.random.uniform(2, 3),
            'social_interaction': np.random.uniform(2, 3),
            'mood_score': np.random.uniform(3, 4)
        })
    # Thriving cluster
    for _ in range(n // 3):
        rows.append({
            'sleep_hours': np.random.uniform(7.5, 10),
            'stress_level': np.random.uniform(1, 4),
            'activity_level': np.random.uniform(3, 5),
            'social_interaction': np.random.uniform(3, 5),
            'mood_score': np.random.uniform(4, 5)
        })
    df = pd.DataFrame(rows).sample(frac=1, random_state=42).reset_index(drop=True)
    return df

def assign_cluster_labels(kmeans, scaler, n_samples=300):
    """Map cluster indices to semantic labels by testing representative samples."""
    features = ['sleep_hours', 'stress_level', 'activity_level', 'social_interaction', 'mood_score']
    stressed = pd.DataFrame([[4.5, 8.5, 1, 1, 2]] * n_samples, columns=features)
    balanced = pd.DataFrame([[7, 4.5, 2.5, 2.5, 3.5]] * n_samples, columns=features)
    thriving = pd.DataFrame([[8.5, 2, 4, 4, 4.5]] * n_samples, columns=features)

    def majority_cluster(df):
        scaled = scaler.transform(df)
        preds = kmeans.predict(scaled)
        return np.bincount(preds).argmax()

    stressed_cluster = majority_cluster(stressed)
    balanced_cluster = majority_cluster(balanced)
    thriving_cluster = majority_cluster(thriving)

    mapping = {}
    for cid, name in [(stressed_cluster, 'Stressed Warrior'), (balanced_cluster, 'Balanced Soul'), (thriving_cluster, 'Thriving Mind')]:
        for k, v in CLUSTER_NAMES.items():
            if v['label'] == name:
                mapping[cid] = k

    # Fill any unmapped clusters
    used = set(mapping.values())
    for cid in range(3):
        if cid not in mapping:
            for k in range(3):
                if k not in used:
                    mapping[cid] = k
                    used.add(k)
                    break
    return mapping

def train():
    print("📦 Generating cluster dataset...")
    df = generate_cluster_data(8000)
    features = ['sleep_hours', 'stress_level', 'activity_level', 'social_interaction', 'mood_score']
    X = df[features].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Find optimal k with elbow + silhouette
    print("🔍 Finding optimal clusters...")
    silhouette_scores = []
    for k in range(2, 7):
        km = KMeans(n_clusters=k, random_state=42, n_init=10)
        km.fit(X_scaled)
        score = silhouette_score(X_scaled, km.labels_)
        silhouette_scores.append(score)
        print(f"  k={k}: silhouette={score:.4f}")

    # Use k=3 (semantic meaning)
    kmeans = KMeans(n_clusters=3, random_state=42, n_init=10)
    kmeans.fit(X_scaled)
    final_score = silhouette_score(X_scaled, kmeans.labels_)
    print(f"\n✅ KMeans k=3 silhouette score: {final_score:.4f}")
    print(f"Cluster sizes: {np.bincount(kmeans.labels_)}")

    cluster_mapping = assign_cluster_labels(kmeans, scaler)
    print(f"Cluster mapping: {cluster_mapping}")

    os.makedirs('models', exist_ok=True)
    joblib.dump(kmeans, 'models/cluster_model.pkl')
    joblib.dump(scaler, 'models/cluster_scaler.pkl')
    joblib.dump(cluster_mapping, 'models/cluster_mapping.pkl')
    joblib.dump(CLUSTER_NAMES, 'models/cluster_names.pkl')
    joblib.dump(features, 'models/cluster_features.pkl')
    print("💾 Saved clustering models")

if __name__ == '__main__':
    train()
