# agent.py
# The whole detector written as an INTELLIGENT AGENT.
# AI syllabus: Unit 1 - Intelligent Agents, Structure of Intelligent Agents.
#
# An agent: PERCEIVES its environment -> THINKS (decides) -> ACTS.
#   Percept   : the URL the user types
#   Sensor    : features.py + nlp.py (turn the URL into facts and numbers)
#   Brain     : Random Forest (learned), Neural Network (learned),
#               Expert System (rules), Fuzzy Logic (risk level)
#   Actuator  : the answer shown on screen (Safe / Phishing + advice)
# Type: a LEARNING agent (its brain was learned from 55,233 examples),
#       it is also "model-based": it uses saved models, not just one fixed rule.

import os

import joblib
import pandas as pd

from expert_system import diagnose
from features import FEATURE_NAMES, extract_features
from fuzzy_logic import fuzzy_risk
from nlp import suspicious_words, tokenize_url

# PEAS = Performance, Environment, Actuators, Sensors (how we describe an agent)
PEAS = {
    "Performance": "catch phishing links, few false alarms (accuracy, confusion matrix)",
    "Environment": "URLs typed by the user (the web)",
    "Actuators": "the Safe / Phishing answer, confidence, risk level and advice on screen",
    "Sensors": "features.py (7 numbers) and nlp.py (words in the URL)",
}

# Warning-sign rules of thumb used to count "signs" for the fuzzy logic.
WARNING_RULES = {
    "length": lambda v: v > 75,
    "dot_count": lambda v: v >= 4,
    "has_at": lambda v: v == 1,
    "has_https": lambda v: v == 0,
    "has_ip": lambda v: v == 1,
    "digit_count": lambda v: v >= 5,
    "hyphen_count": lambda v: v >= 2,
}


class PhishingAgent:
    def __init__(self, forest, neural_net=None):
        self.forest = forest           # learned brain 1: Random Forest
        self.neural_net = neural_net   # learned brain 2: neural network (optional)

    def perceive(self, url):
        """SENSORS: read the URL and turn it into numbers and words."""
        values = dict(zip(FEATURE_NAMES, extract_features(url)))
        return {"url": url, "values": values,
                "tokens": tokenize_url(url), "suspicious_words": suspicious_words(url)}

    def tree_path(self, values, tree_number=0):
        """EXPLANATION: the yes/no questions ONE tree of the forest asked for this URL,
        from the top of the tree down to its answer (a learned IF-THEN rule)."""
        tree = self.forest.estimators_[tree_number].tree_
        node, steps = 0, []
        while tree.children_left[node] != -1:            # -1 means we reached a leaf (an answer)
            name = FEATURE_NAMES[tree.feature[node]]
            limit = tree.threshold[node]
            goes_left = values[name] <= limit
            steps.append(f"Is {name} <= {limit:.1f}?  ({name} = {values[name]})  → {'yes' if goes_left else 'no'}")
            node = tree.children_left[node] if goes_left else tree.children_right[node]
        counts = tree.value[node][0]
        answer = "PHISHING" if counts[1] > counts[0] else "SAFE"
        return steps, answer

    def think(self, percept):
        """BRAIN: ask every AI technique for its opinion."""
        features = pd.DataFrame([percept["values"]], columns=FEATURE_NAMES)
        forest_chance = float(self.forest.predict_proba(features)[0][1])
        votes = [int(tree.predict(features.values)[0]) for tree in self.forest.estimators_]
        nn_chance = float(self.neural_net.predict_proba(features)[0][1]) if self.neural_net else None
        signs = [name for name, rule in WARNING_RULES.items() if rule(percept["values"][name])]
        return {
            "forest_chance": forest_chance,
            "tree_votes": votes,
            "nn_chance": nn_chance,
            "expert": diagnose(percept["url"]),
            "signs": signs,
            "fuzzy": fuzzy_risk(forest_chance, len(signs)),
            "tree_path": self.tree_path(percept["values"]),
        }

    def act(self, thoughts):
        """ACTUATOR: decide what to tell the user. The Random Forest has the final say
        (it scored best in tests); the other techniques explain and double-check."""
        is_phishing = thoughts["forest_chance"] >= 0.5
        confidence = thoughts["forest_chance"] if is_phishing else 1 - thoughts["forest_chance"]
        advice = ("Do not open this link or type a password on it."
                  if is_phishing else "This link looks normal. Still, stay careful with passwords.")
        return {"is_phishing": is_phishing, "confidence": confidence * 100, "advice": advice}

    def run(self, url):
        """One full agent cycle: perceive -> think -> act."""
        percept = self.perceive(url)
        thoughts = self.think(percept)
        action = self.act(thoughts)
        return percept, thoughts, action


def load_agent():
    """Build the agent from the saved models (run train.py and neural_network.py first)."""
    forest = joblib.load("model.pkl")["model"]
    neural_net = joblib.load("nn_model.pkl") if os.path.exists("nn_model.pkl") else None
    return PhishingAgent(forest, neural_net)


if __name__ == "__main__":
    agent = load_agent()
    for test_url in ["https://google.com", "http://192.168.1.1/login@bank"]:
        percept, thoughts, action = agent.run(test_url)
        print(test_url)
        print(f"   perceive: {percept['values']}  words: {percept['suspicious_words']}")
        print(f"   think:    forest {thoughts['forest_chance'] * 100:.1f}% phishing "
              f"({sum(thoughts['tree_votes'])}/{len(thoughts['tree_votes'])} trees), "
              f"neural net {thoughts['nn_chance'] * 100:.1f}%, expert: {thoughts['expert']['verdict']}, "
              f"fuzzy risk {thoughts['fuzzy']['score']} {thoughts['fuzzy']['label']}")
        print(f"   act:      {'PHISHING' if action['is_phishing'] else 'SAFE'} "
              f"({action['confidence']:.1f}%) - {action['advice']}\n")
