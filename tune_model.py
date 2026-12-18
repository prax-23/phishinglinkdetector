# tune_model.py
# Find good settings for the Random Forest with HILL CLIMBING search.
# AI syllabus: Unit 2 - State space search, Heuristic search, Hill climbing,
#              Generate and test.
#
# State      = (number of trees, max depth of each tree)
# Neighbours = states one step away (a bit more / fewer trees, a bit deeper / shallower)
# Heuristic  = accuracy on a "validation" part of the training data (higher = better)
# We always move to the best neighbour. We stop when no neighbour is better
# (a "peak" - maybe only a local peak, which is the known weakness of hill climbing).
#
# Run: python tune_model.py   (saves reports/tuning.json, train.py then uses the best state)

import json
import os

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

from features import FEATURE_NAMES, extract_features

data = pd.read_csv("data/urls.csv")
X = pd.DataFrame([extract_features(url) for url in data["url"]], columns=FEATURE_NAMES)
y = data["label"]

# Same 80/20 split as train.py. The 20% test part is NOT used here (it stays hidden).
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
# Cut the training part again: 75% to fit, 25% to judge each state (validation).
X_fit, X_val, y_fit, y_val = train_test_split(X_train, y_train, test_size=0.25, random_state=1, stratify=y_train)

TREE_STEPS = [10, 25, 50, 100, 150, 200]   # allowed values for number of trees
DEPTH_STEPS = [2, 4, 6, 8, 12, 16, 24]      # allowed values for max depth

scores = {}  # remember states we already tested


def heuristic(state):
    """Test one state: train a forest with these settings and return validation accuracy."""
    if state not in scores:
        trees, depth = TREE_STEPS[state[0]], DEPTH_STEPS[state[1]]
        model = RandomForestClassifier(n_estimators=trees, max_depth=depth, random_state=42, n_jobs=-1)
        model.fit(X_fit, y_fit)
        scores[state] = model.score(X_val, y_val)
    return scores[state]


def neighbours(state):
    """Generate the states next to this one (one step in each direction)."""
    i, j = state
    moves = [(i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)]
    return [(a, b) for a, b in moves if 0 <= a < len(TREE_STEPS) and 0 <= b < len(DEPTH_STEPS)]


def show(state):
    return f"trees={TREE_STEPS[state[0]]:>3}, depth={DEPTH_STEPS[state[1]]:>2}"


# Start at a small, simple state.
current = (0, 0)
path = [{"trees": TREE_STEPS[0], "depth": DEPTH_STEPS[0], "accuracy": heuristic(current)}]
print(f"Start: {show(current)}  accuracy={heuristic(current):.4f}")

while True:
    best = max(neighbours(current), key=heuristic)      # generate and test all neighbours
    if heuristic(best) <= heuristic(current):           # no neighbour is better -> peak
        print("No better neighbour. Stop (peak reached).")
        break
    current = best                                      # climb up
    path.append({"trees": TREE_STEPS[current[0]], "depth": DEPTH_STEPS[current[1]],
                 "accuracy": heuristic(current)})
    print(f"Move:  {show(current)}  accuracy={heuristic(current):.4f}")

result = {
    "best": {"trees": TREE_STEPS[current[0]], "depth": DEPTH_STEPS[current[1]], "accuracy": heuristic(current)},
    "path": path,
    "states_tested": len(scores),
    "states_total": len(TREE_STEPS) * len(DEPTH_STEPS),
}
print(f"\nBest: {show(current)}  (tested {len(scores)} of {result['states_total']} states)")

os.makedirs("reports", exist_ok=True)
with open("reports/tuning.json", "w") as f:
    json.dump(result, f, indent=2)
print("Saved reports/tuning.json")
