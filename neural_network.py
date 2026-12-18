# neural_network.py
# Train NEURAL NETWORKS on the same data and compare them with the Random Forest.
# AI syllabus: Unit 6 - Introduction to neural networks, Activation functions,
#              Architectures, Perceptron, Multilayer Perceptron with Backpropagation.
#              Unit 5 - Data Preprocessing (scaling the numbers first).
#
# Run: python neural_network.py   (saves nn_model.pkl and reports/neural_network.json)

import json
import os
import warnings

import joblib
import pandas as pd
from sklearn.exceptions import ConvergenceWarning
from sklearn.linear_model import Perceptron
from sklearn.model_selection import train_test_split
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

from features import FEATURE_NAMES, extract_features

warnings.filterwarnings("ignore", category=ConvergenceWarning)

data = pd.read_csv("data/urls.csv")
X = pd.DataFrame([extract_features(url) for url in data["url"]], columns=FEATURE_NAMES)
y = data["label"]
# Same split as train.py, so the scores can be compared fairly.
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)

results = {}

# 1. One single decision tree (to compare with the forest of trees)
tree = DecisionTreeClassifier(max_depth=16, random_state=42).fit(X_train, y_train)
results["Decision Tree (1 tree)"] = tree.score(X_test, y_test)

# 2. Perceptron: the simplest neural network, ONE neuron.
#    It can only draw one straight line between safe and phishing.
#    StandardScaler = preprocessing: puts every feature on the same scale
#    (length is ~100, has_at is 0 or 1; without scaling, length would dominate).
perceptron = make_pipeline(StandardScaler(), Perceptron(random_state=42))
perceptron.fit(X_train, y_train)
results["Perceptron (1 neuron)"] = perceptron.score(X_test, y_test)

# 3. Multilayer Perceptron (MLP): 7 inputs -> 16 neurons -> 8 neurons -> 1 output.
#    It learns with BACKPROPAGATION: guess, measure the error (loss),
#    send the error backwards through the layers, adjust the weights, repeat.
#    We try 3 activation functions (the rule each neuron uses to "fire").
activation_scores = {}
networks = {}
for activation in ["logistic", "tanh", "relu"]:
    mlp = make_pipeline(
        StandardScaler(),
        MLPClassifier(hidden_layer_sizes=(16, 8), activation=activation, max_iter=60, random_state=42),
    )
    mlp.fit(X_train, y_train)
    activation_scores[activation] = mlp.score(X_test, y_test)
    networks[activation] = mlp
    print(f"MLP with {activation:8} activation: {activation_scores[activation] * 100:.2f}%")

best_activation = max(activation_scores, key=activation_scores.get)
best_mlp = networks[best_activation]
results[f"MLP neural network ({best_activation})"] = activation_scores[best_activation]

# 4. The Random Forest from train.py (already trained and saved)
forest = joblib.load("model.pkl")["model"]
results[f"Random Forest ({forest.n_estimators} trees)"] = forest.score(X_test, y_test)

print("\nTest accuracy of each model:")
for name, score in sorted(results.items(), key=lambda pair: -pair[1]):
    print(f"   {name:32} {score * 100:.2f}%")

# The loss curve shows backpropagation learning: the error goes down each round (epoch).
loss_curve = best_mlp.named_steps["mlpclassifier"].loss_curve_

joblib.dump(best_mlp, "nn_model.pkl")
os.makedirs("reports", exist_ok=True)
with open("reports/neural_network.json", "w") as f:
    json.dump({
        "model_accuracy": results,
        "activation_accuracy": activation_scores,
        "best_activation": best_activation,
        "architecture": "7 inputs -> 16 neurons -> 8 neurons -> 1 output",
        "loss_curve": [round(v, 4) for v in loss_curve],
    }, f, indent=2)
print(f"\nLoss went from {loss_curve[0]:.3f} to {loss_curve[-1]:.3f} in {len(loss_curve)} epochs (backpropagation).")
print("Saved nn_model.pkl and reports/neural_network.json")
