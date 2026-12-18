# expert_system.py
# A small RULE-BASED EXPERT SYSTEM for phishing links.
# It does NOT learn from data. A human "expert" wrote the rules (the knowledge base),
# and an inference engine uses them to reach a conclusion.
# AI syllabus:
#   Unit 3 - Propositional / Predicate logic, Forward reasoning, Backward reasoning
#   Unit 4 - Declarative knowledge, Matching, Conflict resolution,
#            Default (non-monotonic) reasoning
#   Unit 6 - Expert system architecture: knowledge base + inference engine + explanation
#
# Run: python expert_system.py   (tests the rules on the whole dataset, saves reports/expert_system.json)

import json
import os

from features import FEATURE_NAMES, extract_features
from nlp import suspicious_words

# ---------------------------------------------------------------- 1. Knowledge base
# Each rule: IF all the "if" facts are true THEN add the "then" fact.
# "logic" shows the same rule in predicate logic (x = the URL).
# This is DECLARATIVE knowledge: we say WHAT is true, not HOW to compute it.
RULES = [
    {"id": "R1",  "if": ["has_ip"],                       "then": "raw_ip_server",
     "logic": "HasIP(x) → RawIPServer(x)"},
    {"id": "R2",  "if": ["has_at"],                       "then": "hidden_host",
     "logic": "HasAt(x) → HiddenHost(x)"},
    {"id": "R3",  "if": ["no_https"],                     "then": "not_encrypted",
     "logic": "¬HTTPS(x) → NotEncrypted(x)"},
    {"id": "R4",  "if": ["has_scary_words"],              "then": "social_engineering",
     "logic": "ScaryWords(x) → SocialEngineering(x)"},
    {"id": "R5",  "if": ["many_dots"],                    "then": "fake_subdomains",
     "logic": "Dots(x) ≥ 4 → FakeSubdomains(x)"},
    {"id": "R6",  "if": ["raw_ip_server", "not_encrypted"], "then": "suspicious_server",
     "logic": "RawIPServer(x) ∧ NotEncrypted(x) → SuspiciousServer(x)"},
    {"id": "R7",  "if": ["hidden_host"],                  "then": "deceptive_url",
     "logic": "HiddenHost(x) → DeceptiveURL(x)"},
    {"id": "R8",  "if": ["social_engineering", "not_encrypted"], "then": "deceptive_url",
     "logic": "SocialEngineering(x) ∧ NotEncrypted(x) → DeceptiveURL(x)"},
    {"id": "R9",  "if": ["fake_subdomains", "social_engineering"], "then": "deceptive_url",
     "logic": "FakeSubdomains(x) ∧ SocialEngineering(x) → DeceptiveURL(x)"},
    {"id": "R10", "if": ["suspicious_server"],            "then": "PHISHING",
     "logic": "SuspiciousServer(x) → Phishing(x)"},
    {"id": "R11", "if": ["deceptive_url"],                "then": "PHISHING",
     "logic": "DeceptiveURL(x) → Phishing(x)"},
]


def base_facts(url):
    """Turn a URL into starting facts (what we can see directly)."""
    values = dict(zip(FEATURE_NAMES, extract_features(url)))
    facts = []
    if values["has_ip"]:
        facts.append("has_ip")
    if values["has_at"]:
        facts.append("has_at")
    if not values["has_https"]:
        facts.append("no_https")
    if values["dot_count"] >= 4:
        facts.append("many_dots")
    if suspicious_words(url):           # NLP: words like "login", "verify"
        facts.append("has_scary_words")
    return facts


# ---------------------------------------------------------------- 2. Inference engine
def forward_chaining(facts):
    """FORWARD reasoning: start from the facts, fire every rule that matches,
    add its conclusion, and repeat until nothing new can be added (data -> goal)."""
    known = list(facts)
    trace = []
    changed = True
    while changed:
        changed = False
        # MATCHING: find all rules whose IF part is true and whose THEN part is new.
        matching = [r for r in RULES if all(f in known for f in r["if"]) and r["then"] not in known]
        if matching:
            # CONFLICT RESOLUTION: if many rules match, fire the most specific one first
            # (the one with the most conditions), then the earlier one in the list.
            rule = max(matching, key=lambda r: (len(r["if"]), -RULES.index(r)))
            known.append(rule["then"])
            trace.append(f"{rule['id']}: {' AND '.join(rule['if'])} → {rule['then']}")
            changed = True
    return known, trace


def backward_chaining(goal, facts, depth=0, trace=None):
    """BACKWARD reasoning: start from the goal (is it PHISHING?) and work backwards:
    find a rule that concludes the goal, then try to prove each of its IF facts (goal -> data)."""
    if trace is None:
        trace = []
    pad = "  " * depth
    if goal in facts:
        trace.append(f"{pad}✓ {goal} is a known fact")
        return True, trace
    for rule in [r for r in RULES if r["then"] == goal]:
        trace.append(f"{pad}? to prove {goal}, try {rule['id']}: needs {' AND '.join(rule['if'])}")
        if all(backward_chaining(f, facts, depth + 1, trace)[0] for f in rule["if"]):
            trace.append(f"{pad}✓ {goal} proved by {rule['id']}")
            return True, trace
    trace.append(f"{pad}✗ {goal} cannot be proved")
    return False, trace


def diagnose(url):
    """Ask the expert system about one URL. Returns the verdict and the explanation."""
    facts = base_facts(url)
    known, forward_trace = forward_chaining(facts)
    proved, backward_trace = backward_chaining("PHISHING", facts)
    # DEFAULT REASONING (non-monotonic): if no rule proves PHISHING, we ASSUME safe.
    # This conclusion can change later if a new fact appears (e.g. we learn it has an IP).
    verdict = "PHISHING" if "PHISHING" in known else "SAFE (by default)"
    return {"facts": facts, "derived": [f for f in known if f not in facts],
            "forward_trace": forward_trace, "backward_trace": backward_trace,
            "verdict": verdict, "backward_proved": proved}


# ---------------------------------------------------------------- 3. Test on the dataset
if __name__ == "__main__":
    import pandas as pd

    for test_url in ["https://google.com", "http://192.168.1.1/login@bank",
                     "http://paypal-secure-login-verify.com/account"]:
        result = diagnose(test_url)
        print(test_url)
        print("   facts:  ", result["facts"])
        print("   forward:", result["forward_trace"])
        print("   verdict:", result["verdict"], "\n")

    data = pd.read_csv("data/urls.csv")
    predicted = [1 if diagnose(u)["verdict"] == "PHISHING" else 0 for u in data["url"]]
    data["expert"] = predicted
    accuracy = (data["expert"] == data["label"]).mean()
    caught = ((data["expert"] == 1) & (data["label"] == 1)).sum()
    false_alarms = ((data["expert"] == 1) & (data["label"] == 0)).sum()
    print(f"Expert system on all {len(data)} URLs: accuracy {accuracy * 100:.2f}%")
    print(f"   phishing caught: {caught} of {(data['label'] == 1).sum()},  false alarms: {false_alarms}")
    print("   (The ML model learns patterns humans did not write as rules, so it scores higher.)")

    os.makedirs("reports", exist_ok=True)
    with open("reports/expert_system.json", "w") as f:
        json.dump({"rules": RULES, "accuracy": accuracy, "phishing_caught": int(caught),
                   "phishing_total": int((data["label"] == 1).sum()), "false_alarms": int(false_alarms)}, f,
                  indent=2, ensure_ascii=False)
    print("Saved reports/expert_system.json")
