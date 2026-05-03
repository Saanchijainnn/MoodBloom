#!/usr/bin/env python3
"""
setup.py — MoodBloom One-Click Setup
Installs dependencies and trains all ML models
"""

import subprocess
import sys
import os

def run(cmd, desc=""):
    print(f"\n{'─'*50}")
    if desc: print(f"  {desc}")
    print(f"  $ {cmd}")
    print('─'*50)
    result = subprocess.run(cmd, shell=True)
    if result.returncode != 0:
        print(f"⚠️  Command returned non-zero exit code. Continuing...")
    return result.returncode == 0

print("""
╔══════════════════════════════════════════╗
║   🌸 MoodBloom — Setup & Training       ║
║   AI Mental Health Companion             ║
╚══════════════════════════════════════════╝
""")

# 1. Install dependencies
run("pip install -r requirements.txt -q", "Installing Python dependencies...")

# 2. Create directories
os.makedirs("models", exist_ok=True)
os.makedirs("data", exist_ok=True)

# 3. Train models
scripts = [
    ("ml/train_mood.py", "Training Mood Detection (Logistic Regression + TF-IDF)"),
    ("ml/train_suggestions.py", "Training Suggestions Model (Decision Tree)"),
    ("ml/train_clusters.py", "Training Cluster Model (KMeans)"),
    ("ml/train_nn.py", "Training Future Prediction (MLPClassifier)"),
]

for script, desc in scripts:
    success = run(f"python {script}", desc)
    if success:
        print(f"  ✅ Done!")
    else:
        print(f"  ⚠️  {script} had issues — app will use fallback logic")

print("""
╔══════════════════════════════════════════╗
║   ✅ Setup Complete!                     ║
║                                          ║
║   Run: python app.py                     ║
║   Open: http://localhost:5000            ║
╚══════════════════════════════════════════╝
""")
