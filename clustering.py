# clustering.py
# UNSUPERVISED learning: group the URLs WITHOUT showing the computer the labels.
# AI syllabus: Unit 5 - Unsupervised vs Supervised Learning,
#              Application of Unsupervised Learning.
#
# K-Means puts every URL in one of K groups ("clusters") of similar URLs.
# Afterwards we peek at the real labels to see if the groups make sense.
#
# Run: python clustering.py   (saves reports/clustering.json)

import json
import os

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from features import FEATURE_NAMES, extract_features

data = pd.read_csv("data/urls.csv")
X = pd.DataFrame([extract_features(url) for url in data["url"]], columns=FEATURE_NAMES)
X_scaled = StandardScaler().fit_transform(X)   # same scale for every feature

# 1. Elbow method: try K = 1..8 and look at the "inertia" (how spread out the groups are).
#    The point where it stops dropping fast (the "elbow") is a good K.
inertia = {}
for k in range(1, 9):
    inertia[k] = KMeans(n_clusters=k, n_init=5, random_state=42).fit(X_scaled).inertia_
    print(f"K={k}: inertia={inertia[k]:,.0f}")

# 2. Make 4 groups. The labels are NOT used here - this is unsupervised.
K = 4
kmeans = KMeans(n_clusters=K, n_init=10, random_state=42)
data["cluster"] = kmeans.fit_predict(X_scaled)

# 3. Now we look at the real labels: how much phishing is in each group?
clusters = []
print(f"\n{K} groups found without labels:")
for c in range(K):
    group = data[data["cluster"] == c]
    phishing_share = group["label"].mean()
    feature_means = X[data["cluster"] == c].mean().round(2).to_dict()
    clusters.append({"cluster": c, "size": len(group), "phishing_percent": round(phishing_share * 100, 1),
                     "feature_means": feature_means, "example": group["url"].iloc[0]})
    print(f"   group {c}: {len(group):6} URLs, {phishing_share * 100:5.1f}% phishing, "
          f"avg length {feature_means['length']}, https {feature_means['has_https']}")

os.makedirs("reports", exist_ok=True)
with open("reports/clustering.json", "w") as f:
    json.dump({"k": K, "inertia": inertia, "clusters": clusters}, f, indent=2)
print("\nSaved reports/clustering.json")
