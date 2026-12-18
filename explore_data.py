# explore_data.py
# Look at the dataset BEFORE training: what kind of data it is,
# what it looks like, and if it has quality problems.
# AI syllabus: Unit 5 - Basic Types of Data, Exploring Structure of Data,
#              Data Quality and Remediation, Data Preprocessing.
#
# Run: python explore_data.py   (it also saves reports/data_exploration.json)

import json
import os

import pandas as pd

from features import FEATURE_NAMES, extract_features

data = pd.read_csv("data/urls.csv")
report = {}

# 1. Size and class balance
print(f"Rows: {len(data)}")
counts = data["label"].value_counts().to_dict()
print(f"Safe (0): {counts.get(0, 0)}   Phishing (1): {counts.get(1, 0)}")
report["rows"] = len(data)
report["safe"] = int(counts.get(0, 0))
report["phishing"] = int(counts.get(1, 0))

# 2. Data quality checks: missing values and duplicate URLs
report["missing_values"] = int(data.isna().sum().sum())
report["duplicate_urls"] = int(data["url"].duplicated().sum())
print(f"Missing values: {report['missing_values']}   Duplicate URLs: {report['duplicate_urls']}")

# 3. Preprocessing: turn each URL into the 7 numbers
X = pd.DataFrame([extract_features(url) for url in data["url"]], columns=FEATURE_NAMES)

# 4. Types of data: which features are numbers and which are yes/no
report["data_types"] = {
    name: ("binary (0 or 1)" if set(X[name].unique()) <= {0, 1} else "numeric (count)")
    for name in FEATURE_NAMES
}
report["data_types"]["label"] = "categorical target (0 = safe, 1 = phishing)"
print("\nTypes of data:")
for name, kind in report["data_types"].items():
    print(f"   {name:13} {kind}")

# 5. Structure of data: average of each feature for safe vs phishing URLs
X["label"] = data["label"]
means = X.groupby("label")[FEATURE_NAMES].mean().round(2)
report["feature_means"] = {
    "safe": means.loc[0].to_dict(),
    "phishing": means.loc[1].to_dict(),
}
print("\nAverage value of each feature:")
print(means.rename(index={0: "safe", 1: "phishing"}).T)

# 6. A quality problem we found and fixed (remediation):
#    In the first dataset every short URL was phishing, so the model called
#    https://google.com phishing. We added 5,000 real home pages of top sites.
short = X[X["length"] <= 20]
report["short_urls"] = {
    "safe": int((short["label"] == 0).sum()),
    "phishing": int((short["label"] == 1).sum()),
}
print(f"\nURLs with 20 characters or less: {report['short_urls']}")
print("(Before the fix this was 0 safe vs 249 phishing - a data quality problem.)")

os.makedirs("reports", exist_ok=True)
with open("reports/data_exploration.json", "w") as f:
    json.dump(report, f, indent=2)
print("\nSaved reports/data_exploration.json")
