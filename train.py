# train.py
# This file trains the Phishing Link Detector.
# Steps: read the data -> make features -> split 80/20 -> train -> test -> save.

import json
import os
import sys

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split

from features import FEATURE_NAMES, extract_features

DATA_FILE = "data/urls.csv"
MODEL_FILE = "model.pkl"

# 1. Read the data. Stop with a clear message if the file is missing.
if not os.path.exists(DATA_FILE):
    print(f"Error: {DATA_FILE} is missing. Please add the dataset first.")
    sys.exit(1)

data = pd.read_csv(DATA_FILE)
print(f"Loaded {len(data)} URLs")
print(f"   safe (0):     {(data['label'] == 0).sum()}")
print(f"   phishing (1): {(data['label'] == 1).sum()}")

# 2. Turn every URL into 7 numbers using features.py
X = pd.DataFrame([extract_features(url) for url in data["url"]], columns=FEATURE_NAMES)
y = data["label"]

# 3. Split: 80% to train, 20% to test.
#    stratify=y keeps the same safe/phishing mix in both parts.
#    random_state=42 gives the same split every time we run.
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print(f"\nTraining on {len(X_train)} URLs, testing on {len(X_test)} URLs")

# 4. Train a Random Forest (many decision trees that vote together).
#    If tune_model.py has run, use the best settings its hill climbing search found.
trees, depth = 100, None
if os.path.exists("reports/tuning.json"):
    with open("reports/tuning.json") as f:
        best = json.load(f)["best"]
    trees, depth = best["trees"], best["depth"]
    print(f"Using settings from hill climbing: {trees} trees, max depth {depth}")
model = RandomForestClassifier(n_estimators=trees, max_depth=depth, random_state=42)
model.fit(X_train, y_train)

# 5. Test the model on URLs it has never seen.
predictions = model.predict(X_test)
accuracy = accuracy_score(y_test, predictions)
print(f"\nAccuracy: {accuracy * 100:.2f}%")

# Confusion matrix: rows = real answer, columns = model's answer.
matrix = confusion_matrix(y_test, predictions)
print("\nConfusion matrix:")
print("                    predicted safe   predicted phishing")
print(f"   real safe        {matrix[0][0]:>14}   {matrix[0][1]:>18}")
print(f"   real phishing    {matrix[1][0]:>14}   {matrix[1][1]:>18}")

# Which features did the model use the most?
print("\nFeature importance (higher = used more):")
for name, score in sorted(zip(FEATURE_NAMES, model.feature_importances_), key=lambda p: -p[1]):
    print(f"   {name:13} {score:.3f}")

# 6. Save the trained model so app.py can use it.
#    We also save the test results, so the app can show a "model report".
saved = {
    "model": model,
    "accuracy": accuracy,
    "confusion_matrix": matrix.tolist(),
    "feature_importance": dict(zip(FEATURE_NAMES, model.feature_importances_.tolist())),
    "train_size": len(X_train),
    "test_size": len(X_test),
    "total_urls": len(data),
    "trees": trees,
    "max_depth": depth,
}
joblib.dump(saved, MODEL_FILE)
print(f"\nModel saved to {MODEL_FILE}")
