# AI Concepts Report: Phishing Link Detector (PhishGuard)

**Subject:** Artificial Intelligence (CO2310)
**Project:** A web app where the user types a URL and the AI says **Safe** or **Phishing**, with a confidence in percent.
**Stack:** Python, pandas, scikit-learn, joblib, Streamlit (no other libraries).

This report shows **which AI concepts from the syllabus are used**, **where they are in the code**,
and **the real results** they produced. Every number here comes from running the code.
The full printed output of every step is saved in the `reports/` folder (`*_output.txt`).

**Everything in this report is also on the website**, in the "AI concepts used" and
"Project report & proof" sections. You can also download this report and a proof pack (zip) there.

To repeat everything yourself:

```bash
pip install -r requirements.txt
python run_all.py
streamlit run app.py
```

---

## 1. Summary: syllabus coverage

| Unit | Syllabus topic | Where in this project | Used? |
|------|----------------|-----------------------|-------|
| 1 | Applications of AI | Cyber security: phishing detection | ✅ |
| 1 | Intelligent agents, structure of agents (PEAS) | `agent.py` | ✅ |
| 1 | Natural Language Processing | `nlp.py` (tokenization, keyword spotting) | ✅ basic |
| 1 | AI techniques, advantages and limitations | ML + rules + fuzzy; data bias (section 5) | ✅ |
| 2 | State space search, heuristic search | `tune_model.py` | ✅ |
| 2 | Hill climbing, generate and test | `tune_model.py` | ✅ |
| 2 | A*, best-first, minimax, alpha-beta, CSP, means-end | not used (no game or path problem here) | ❌ |
| 3 | Propositional and predicate logic (representing facts) | `expert_system.py` (rules + logic form) | ✅ |
| 3 | Forward reasoning, backward reasoning | `expert_system.py` | ✅ |
| 3 | Resolution | not used | ❌ |
| 4 | Declarative knowledge, matching, conflict resolution | `expert_system.py` | ✅ |
| 4 | Default / non-monotonic reasoning | `expert_system.py` ("SAFE by default") | ✅ |
| 4 | Statistical reasoning | Random Forest probability, `train.py` | ✅ |
| 4 | Fuzzy logic | `fuzzy_logic.py` | ✅ |
| 4 | Weak and strong filler structures | not used | ❌ |
| 5 | Planning | not used | ❌ |
| 5 | Basic types of data, exploring the structure of data | `explore_data.py` | ✅ |
| 5 | Data quality and remediation, data preprocessing | `explore_data.py`, dataset fix, `StandardScaler` | ✅ |
| 5 | Supervised learning | `train.py` (Random Forest) | ✅ |
| 5 | Unsupervised learning and its application | `clustering.py` (K-Means) | ✅ |
| 6 | Expert system: architecture, knowledge base, inference engine | `expert_system.py` | ✅ |
| 6 | Neural networks, activation functions, architectures | `neural_network.py` | ✅ |
| 6 | Perceptron, multilayer perceptron with backpropagation | `neural_network.py` | ✅ |

**Most of the syllabus is covered, through 13 Python files.** The topics marked ❌ are about games,
route-finding or planning, which do not fit a URL checker. Adding them only to tick a box would not be honest.

---

## 2. How the project works (the AI pipeline)

```text
data/urls.csv (55,233 real URLs, labelled)
   │  explore_data.py   → check data types, quality, structure          (Unit 5)
   │  features.py       → each URL becomes 7 numbers (feature engineering)
   │  tune_model.py     → hill climbing finds the best settings          (Unit 2)
   │  train.py          → Random Forest learns from 80%, tested on 20%   (Unit 5)
   │  neural_network.py → perceptron + MLP for comparison                (Unit 6)
   │  clustering.py     → K-Means groups URLs without labels             (Unit 5)
   ▼
agent.py: an intelligent agent (Unit 1)
   PERCEIVE  features.py + nlp.py read the URL                           (Unit 1 NLP)
   THINK     Random Forest + Neural Network + Expert System + Fuzzy Logic (Units 3, 4, 5, 6)
   ACT       app.py shows Safe / Phishing, confidence, risk and advice
```

---

## 3. Each concept, with proof

### 3.1 Intelligent agent: Unit 1 (`agent.py`)

The whole detector is a class `PhishingAgent` (`agent.py:44`) with the three agent steps:
`perceive()` (`agent.py:49`), `think()` (`agent.py:55`) and `act()` (`agent.py:71`).

**PEAS description** (`agent.py:25`):

| | |
|---|---|
| **P**erformance | catch phishing links with few false alarms (accuracy, confusion matrix) |
| **E**nvironment | URLs typed by the user (the web) |
| **A**ctuators | the Safe / Phishing answer, confidence, risk level and advice on screen |
| **S**ensors | `features.py` (7 numbers) and `nlp.py` (words in the URL) |

**Type of agent:** a *learning agent*. Its "brain" was learned from data, not written by hand.

**Proof** (`reports/agent_output.txt`):
```text
http://192.168.1.1/login@bank
   perceive: {'length': 29, 'dot_count': 3, 'has_at': 1, 'has_https': 0, 'has_ip': 1, ...}  words: ['login', 'bank']
   think:    forest 100.0% phishing (10/10 trees), neural net 100.0%, expert: PHISHING, fuzzy risk 90.0 HIGH
   act:      PHISHING (100.0%) - Do not open this link or type a password on it.
```

### 3.2 Natural Language Processing: Unit 1 (`nlp.py`)

- **Tokenization** (`nlp.py:18`) cuts a URL into words.
- **Keyword spotting** (`nlp.py:24`) finds words that phishing links often use (`nlp.py:12`).

```text
http://paypal-secure-login-verify.com/account
   tokens:           ['http', 'paypal', 'secure', 'login', 'verify', 'com', 'account']
   suspicious words: ['secure', 'login', 'verify', 'account']
```
The expert system uses these words as a fact (`has_scary_words`).

### 3.3 Hill climbing search: Unit 2 (`tune_model.py`)

The search problem: find good settings for the Random Forest.

- **State** = (number of trees, max depth). There are 6 × 7 = 42 possible states.
- **Neighbours** (`tune_model.py:48`) are states one step away. This is the *generate* part of generate-and-test.
- **Heuristic** (`tune_model.py:38`) is accuracy on a validation part of the training data. This is the *test* part.
- **Control strategy** (`tune_model.py:64`): always move to the best neighbour, and stop when no neighbour is better.

**Proof** (`reports/tune_model_output.txt`):
```text
Start: trees= 10, depth= 2  accuracy=0.8827
Move:  trees= 10, depth= 4  accuracy=0.9300
Move:  trees= 10, depth= 6  accuracy=0.9396
Move:  trees= 10, depth= 8  accuracy=0.9438
Move:  trees= 10, depth=12  accuracy=0.9522
Move:  trees= 10, depth=16  accuracy=0.9582
No better neighbour. Stop (peak reached).
Best: trees= 10, depth=16  (tested 13 of 42 states)
```
It tested only **13 of 42** states, which is why heuristic search beats trying everything.
It may have stopped at a **local maximum**, the known weakness of hill climbing. `train.py` then uses these best settings.

### 3.4 Logic, forward and backward reasoning: Unit 3 (`expert_system.py`)

**Knowledge representation.** There are 11 IF–THEN rules (`expert_system.py:23`), each also written in predicate logic, for example:
```text
R6:  RawIPServer(x) ∧ NotEncrypted(x) → SuspiciousServer(x)
R11: DeceptiveURL(x) → Phishing(x)
```

**Forward chaining** (`expert_system.py:67`) goes from facts to the goal:
```text
facts: no_https, has_scary_words
R3: no_https → not_encrypted
R4: has_scary_words → social_engineering
R8: social_engineering AND not_encrypted → deceptive_url
R11: deceptive_url → PHISHING
```

**Backward chaining** (`expert_system.py:87`) goes from the goal to the facts: to prove PHISHING it tries R10, fails,
then tries R11, needs `deceptive_url`, tries R8, proves `social_engineering` and `not_encrypted` from facts, and succeeds.
The full trace is shown live in the app.

### 3.5 Knowledge representation and reasoning: Unit 4 (`expert_system.py`)

- **Declarative knowledge:** the rules say *what* is true, not *how* to compute it.
- **Matching** (`expert_system.py:76`): find the rules whose IF part is true.
- **Conflict resolution** (`expert_system.py:78`): if many rules match, fire the most specific one (the most conditions) first.
- **Default / non-monotonic reasoning** (`expert_system.py:110`): if nothing proves PHISHING, the answer is
  "SAFE (by default)". This can change when a new fact arrives, which is exactly what non-monotonic means.
- **Statistical reasoning:** the Random Forest gives a probability, not just yes or no.

### 3.6 Fuzzy logic: Unit 4 (`fuzzy_logic.py`)

The inputs are the phishing chance (0–1) and the number of warning signs (0–7).
1. **Fuzzification:** triangle membership functions (`fuzzy_logic.py:14`) turn each input into low / medium / high values.
2. **Fuzzy rules** (`fuzzy_logic.py:38`): AND = min, OR = max.
3. **Defuzzification** (`fuzzy_logic.py:48`): a weighted average gives one risk score from 0 to 100.

```text
chance=0.35, signs=1 -> risk  35.0 MEDIUM  memberships {'LOW': 0.3, 'MEDIUM': 0.5, 'HIGH': 0.0}
chance=0.97, signs=4 -> risk  90.0 HIGH    memberships {'LOW': 0.0, 'MEDIUM': 0.0, 'HIGH': 0.94}
```
In the first example the link is **partly** low risk (0.3) and **partly** medium risk (0.5) at the same time.
That is the idea of fuzzy logic.

### 3.7 Types of data, data quality and preprocessing: Unit 5 (`explore_data.py`)

**Types of data:** `length`, `dot_count`, `digit_count` and `hyphen_count` are **numeric**;
`has_at`, `has_https` and `has_ip` are **binary**; `label` is **categorical** (the target).

**Quality checks:** 55,233 rows, **0 missing values, 0 duplicate URLs** (`explore_data.py:28`).

**Structure of the data** (average of each feature):
```text
               safe  phishing
length       103.32     82.80
dot_count      1.82      2.42
has_at         0.00      0.04
has_https      0.17      0.46
hyphen_count   5.64      0.98
```

**Data remediation, a real problem we found and fixed:**
- In the first version **every URL of 20 characters or less was phishing** (0 safe vs 249 phishing), so the model called `https://google.com` "Phishing 100%".
- **Fix:** we added 5,000 real home pages of top websites (Cisco Umbrella list) to the safe class. Now there are 2,667 safe vs 249 phishing short URLs.
- **Result:** `https://google.com` is now **Safe, 99.3%**. The sources are listed in `data/SOURCE.md`.

**Preprocessing:** feature extraction (`features.py`), removing duplicates and empty rows, and **scaling** with
`StandardScaler` before the neural network and K-Means (`neural_network.py:43`, `clustering.py:22`).

**Insight:** the rule of thumb "many hyphens = phishing" is **wrong for this data**. Safe URLs average 5.64 hyphens
and phishing URLs 0.98, because safe article links like `/my-long-article-title` use many hyphens.
Data beats intuition, which is why we use machine learning.

### 3.8 Supervised learning: Unit 5 (`train.py`)

- **Labelled data:** every URL has its answer (0 = safe, 1 = phishing).
- **Train/test split:** 80% to learn (44,186 URLs) and 20% to test (11,047 URLs the model never saw).
- **Algorithm:** Random Forest, an *ensemble* of decision trees. Settings: 10 trees, depth 16, from hill climbing.
- **Confidence:** the **average** of the trees' answers (soft voting), using `predict_proba`.

**Proof** (`reports/train_output.txt`):
```text
Accuracy: 96.11%
                    predicted safe   predicted phishing
   real safe                  7931                  145
   real phishing               285                 2686
Feature importance: length 0.489, hyphen_count 0.150, digit_count 0.140, has_https 0.105, ...
```
Feature importance is **explainable AI**: it shows which clues the model trusts.

### 3.9 Unsupervised learning: Unit 5 (`clustering.py`)

K-Means grouped all 55,233 URLs into 4 clusters **without seeing the labels**. Only afterwards did we look inside:
```text
group 0:   4826 URLs,  29.5% phishing, avg length 222.84
group 1:  37376 URLs,  18.8% phishing, avg length 96.85, https 0.0
group 2:  12812 URLs,  48.4% phishing, avg length 53.7,  https 0.98
group 3:    219 URLs,  85.8% phishing
```
**Application:** with no labels at all, K-Means still found a small group that is **85.8% phishing**. A security team
could look at that group first. The **elbow method** (inertia for K = 1..8) is also saved and shown in the app.

### 3.10 Expert system: Unit 6 (`expert_system.py`)

**Architecture:** a **knowledge base** (11 rules), an **inference engine** (forward and backward chaining),
an **explanation facility** (the reasoning trace), and a **working memory** (the facts list).

**Proof** (`reports/expert_system_output.txt`):
```text
Expert system on all 55233 URLs: accuracy 76.57%
   phishing caught: 2910 of 14855,  false alarms: 998
```
**Lesson:** the hand-written rules caught only about 20% of phishing URLs, while the learned model reached 96%.
This is the classic **expert system vs machine learning** comparison: experts cannot write every pattern by hand.

### 3.11 Neural networks: Unit 6 (`neural_network.py`)

- **Perceptron** (one neuron) (`neural_network.py:43`).
- **Multilayer perceptron** (`neural_network.py:56`). Architecture: 7 inputs → 16 neurons → 8 neurons → 1 output.
- **Backpropagation:** the loss went down from **0.562 to 0.147** over 60 epochs (`loss_curve_`, shown as a chart in the app).
- **Activation functions compared:**
```text
MLP with logistic activation: 92.86%
MLP with tanh     activation: 94.57%
MLP with relu     activation: 94.35%
```

---

## 4. All techniques compared (same test URLs)

| Technique | Type | Accuracy |
|-----------|------|----------|
| Random Forest (10 trees) | supervised ML, ensemble | **96.11%** |
| Decision Tree (1 tree) | supervised ML | 95.58% |
| MLP neural network (tanh) | neural network | 94.57% |
| Expert System (rules only) | knowledge-based AI | 76.57% (all URLs) |
| Perceptron (1 neuron) | neural network | 71.33% |

**Why the perceptron is weak:** one neuron can only draw **one straight line** between safe and phishing.
The real boundary is not straight, so it needs hidden layers (MLP) or trees.

**Why Random Forest wins:** our data is small and tabular (7 numbers per URL). Trees handle that very well,
train in seconds and can explain themselves (feature importance).

---

## 5. Limitations (honest)

1. The model reads **only the URL text**, not the real website (no page content, no domain age).
2. **Data bias:** the data comes from 2016 (safe) and 2020 (phishing), and the classes are not balanced (40,378 vs 14,855).
3. Long, safe https links (for example a Google search link) can still be marked as phishing.
4. NLP is basic (tokens and keywords), not a language model.
5. Search, planning and game topics (A*, minimax, alpha-beta) are not used, because they do not fit this problem.

---

## 6. Viva questions and short answers

1. **What type of AI is this?** Supervised machine learning (binary classification), plus an expert system, fuzzy logic and a neural network, all inside one intelligent agent.
2. **Why Random Forest?** It is the best on our tabular data (96.11%), fast, and explainable through feature importance.
3. **What is ensemble learning?** Many models (here decision trees) combine their answers. Together they are more accurate than one tree (96.11% vs 95.58%).
4. **How is the confidence calculated?** It is the average probability from all trees (soft voting), using `predict_proba`.
5. **Why split 80/20?** To test on URLs the model never saw. This checks generalization and catches overfitting.
6. **What does the confusion matrix tell you?** 145 false alarms and 285 missed phishing URLs. The missed ones are the dangerous mistake.
7. **Where did you use search?** Hill climbing in `tune_model.py` found the best number of trees and depth, testing 13 of 42 states.
8. **What is the weakness of hill climbing?** It can get stuck on a local maximum.
9. **Forward vs backward chaining?** Forward goes from facts to the goal (data-driven). Backward goes from the goal to the facts (goal-driven). Both are in `expert_system.py`.
10. **Where is non-monotonic reasoning?** "SAFE by default" when no rule proves phishing. The conclusion can be withdrawn when a new fact appears.
11. **What is fuzzy logic here?** The risk is not just yes or no. A link can be 0.3 low and 0.5 medium risk at the same time, and defuzzification gives one score.
12. **Supervised vs unsupervised?** Supervised uses labels (Random Forest). Unsupervised does not (K-Means found an 85.8% phishing group without labels).
13. **Why did the perceptron get only 71%?** One neuron can only draw a straight line (it is a linear model). The MLP has hidden layers, so it can learn curves (94.57%).
14. **What is backpropagation?** The network guesses, measures the error, sends the error backwards through the layers and adjusts the weights. Here the loss fell from 0.562 to 0.147.
15. **Tell us a data problem you solved.** google.com was called phishing because every short URL in the data was phishing. We fixed the **data** by adding 5,000 real home pages, and it became Safe (99.3%).
16. **Why is the expert system worse than ML?** Humans can't write every pattern as rules. ML learns patterns from 55,233 examples.
17. **Describe your agent with PEAS.** See section 3.1.

---

## 7. Files and what they do

| File | Job | Syllabus |
|------|-----|----------|
| `features.py` | URL → 7 numbers (feature engineering) | Unit 5 |
| `nlp.py` | URL → words, suspicious keywords | Unit 1 |
| `explore_data.py` | data types, quality, structure | Unit 5 |
| `tune_model.py` | hill climbing search for settings | Unit 2 |
| `train.py` | Random Forest training and testing | Unit 5 |
| `neural_network.py` | perceptron and MLP with backpropagation | Unit 6 |
| `clustering.py` | K-Means unsupervised learning | Unit 5 |
| `expert_system.py` | rules, forward and backward chaining | Units 3, 4, 6 |
| `fuzzy_logic.py` | fuzzy risk level | Unit 4 |
| `agent.py` | the intelligent agent (perceive, think, act) | Unit 1 |
| `run_all.py` | runs everything in order and saves proof in `reports/` | – |
| `report_page.py` | the report and proof part of the website | – |
| `app.py`, `style.css` | the website (shows every concept live) | – |
