# report_page.py
# The "Project report & proof" part of the website (app.py calls show_report()).
# It shows, on the website, everything a teacher may ask for:
# syllabus coverage, data exploration, the data fix, the knowledge base,
# a fuzzy logic playground, the real code, the saved run logs, limitations,
# viva questions, and downloads.

import html
import io
import os
import zipfile
from datetime import datetime

import streamlit as st

from expert_system import RULES
from fuzzy_logic import fuzzy_risk

# ---------------------------------------------------------------- Syllabus coverage
# (unit, topic, where in the project, used?)
SYLLABUS = [
    ("1", "Applications of AI", "Cyber security: phishing detection", "yes"),
    ("1", "Intelligent agents, structure (PEAS)", "agent.py", "yes"),
    ("1", "Natural Language Processing", "nlp.py (tokenization, keywords)", "basic"),
    ("1", "AI techniques, advantages, limitations", "ML + rules + fuzzy; data bias", "yes"),
    ("2", "State space search, heuristic search", "tune_model.py", "yes"),
    ("2", "Hill climbing, generate and test", "tune_model.py", "yes"),
    ("2", "A*, best-first, minimax, alpha-beta, CSP", "not a game or route problem", "no"),
    ("3", "Propositional and predicate logic", "expert_system.py (rules + logic form)", "yes"),
    ("3", "Forward and backward reasoning", "expert_system.py", "yes"),
    ("3", "Resolution", "not used", "no"),
    ("4", "Declarative knowledge, matching, conflict resolution", "expert_system.py", "yes"),
    ("4", "Default / non-monotonic reasoning", "expert_system.py (SAFE by default)", "yes"),
    ("4", "Statistical reasoning", "Random Forest probability (train.py)", "yes"),
    ("4", "Fuzzy logic", "fuzzy_logic.py", "yes"),
    ("4", "Weak and strong filler structures", "not used", "no"),
    ("5", "Planning", "not used (nothing to plan)", "no"),
    ("5", "Types of data, structure of data", "explore_data.py", "yes"),
    ("5", "Data quality, remediation, preprocessing", "explore_data.py, dataset fix, scaling", "yes"),
    ("5", "Supervised learning", "train.py (Random Forest)", "yes"),
    ("5", "Unsupervised learning and its application", "clustering.py (K-Means)", "yes"),
    ("6", "Expert system architecture and shell", "expert_system.py", "yes"),
    ("6", "Neural networks, activation functions", "neural_network.py", "yes"),
    ("6", "Perceptron, MLP with backpropagation", "neural_network.py", "yes"),
]

# Files with real AI code (shown in the code viewer)
CODE_FILES = {
    "features.py": "Feature engineering: URL → 7 numbers",
    "nlp.py": "Unit 1 · NLP tokenization",
    "agent.py": "Unit 1 · Intelligent agent (PEAS)",
    "tune_model.py": "Unit 2 · Hill climbing search",
    "expert_system.py": "Units 3, 4, 6 · Expert system, forward/backward chaining",
    "fuzzy_logic.py": "Unit 4 · Fuzzy logic",
    "explore_data.py": "Unit 5 · Data types, quality, structure",
    "train.py": "Unit 5 · Supervised learning (Random Forest)",
    "clustering.py": "Unit 5 · Unsupervised learning (K-Means)",
    "neural_network.py": "Unit 6 · Perceptron + MLP (backpropagation)",
    "run_all.py": "Runs every step and saves the proof",
}

LIMITATIONS = [
    "The model reads only the URL text, not the real website (no page content, no domain age).",
    "Data bias: safe URLs are from 2016 and phishing URLs from 2020; classes are not balanced (40,378 vs 14,855).",
    "Long safe https links (for example a Google search link) can still be marked as phishing.",
    "NLP is basic (tokens and keywords), not a language model.",
    "Search, planning and game topics (A*, minimax, alpha-beta) are not used because they do not fit this problem.",
]

VIVA = [
    ("What type of AI is this?",
     "Supervised machine learning (binary classification), plus an expert system, fuzzy logic and a neural "
     "network, all inside one intelligent agent."),
    ("Why Random Forest?",
     "It was the most accurate on our data (96.11%), it is fast, and it can explain itself with feature importance."),
    ("What is ensemble learning?",
     "Many models (here decision trees) combine their answers. Together they beat one tree (96.11% vs 95.58%)."),
    ("How is the confidence calculated?",
     "It is the average probability from all the trees (soft voting), using predict_proba."),
    ("Why split the data 80/20?",
     "To test on URLs the model never saw. This checks generalization and catches overfitting."),
    ("What does the confusion matrix tell you?",
     "How many false alarms (safe called phishing) and how many missed phishing URLs. A missed phishing link is the dangerous mistake."),
    ("Where did you use search?",
     "Hill climbing in tune_model.py found the best number of trees and depth, testing only 13 of 42 states."),
    ("What is the weakness of hill climbing?",
     "It can stop on a local maximum: a peak that is not the highest one."),
    ("Forward vs backward chaining?",
     "Forward goes from facts to the goal (data-driven). Backward goes from the goal to the facts (goal-driven)."),
    ("Where is non-monotonic reasoning?",
     "'SAFE by default' when no rule proves phishing. The conclusion can be withdrawn when a new fact appears."),
    ("What is fuzzy logic here?",
     "Risk is not just yes or no. A link can be 0.3 LOW and 0.5 MEDIUM at the same time; defuzzification gives one score."),
    ("Supervised vs unsupervised?",
     "Supervised uses labels (Random Forest). Unsupervised does not (K-Means found an 85.8% phishing group without labels)."),
    ("Why did the perceptron get only 71%?",
     "One neuron can only draw one straight line (a linear model). The MLP has hidden layers, so it can learn curves."),
    ("What is backpropagation?",
     "The network guesses, measures the error, sends the error backwards through the layers and adjusts the weights. "
     "Our loss fell from 0.562 to 0.147."),
    ("Tell us a data problem you solved.",
     "google.com was called phishing because every short URL in the data was phishing. We fixed the DATA by adding "
     "5,000 real home pages, and it became Safe (99.3%)."),
    ("Why is the expert system worse than ML?",
     "Humans cannot write every pattern as rules. ML learns patterns from 55,233 examples (76.57% vs 96.11%)."),
    ("Describe your agent with PEAS.",
     "Performance: catch phishing with few false alarms. Environment: URLs from the user. Actuators: the answer on "
     "screen. Sensors: features.py and nlp.py."),
]


def section(title, sub, anchor=None):
    anchor_attr = f' id="{anchor}"' if anchor else ""
    st.html(f'<div class="ai-title reveal" style="margin-top:2rem; font-size:1.3rem"{anchor_attr}>{title}</div>'
            f'<div class="section-sub reveal">{sub}</div>')


def show_report(load_report):
    """Draw the whole report part of the website. load_report(name) reads reports/<name>.json."""
    st.html('<div class="section-title reveal" id="sec-proof">📘 Project report &amp; proof</div>'
            '<div class="section-sub reveal">Everything a teacher may ask: which syllabus topics are used, '
            'the data, the real code, the saved run logs and viva answers.</div>')

    # ------------------------------------------------------------ 1. Syllabus coverage
    used = sum(1 for row in SYLLABUS if row[3] != "no")
    rows = "".join(
        f'<tr><td>Unit {u}</td><td>{html.escape(topic)}</td><td><code>{html.escape(where)}</code></td>'
        f'<td><span class="status {status}">{"✓ used" if status == "yes" else "~ basic" if status == "basic" else "✗ not used"}'
        f'</span></td></tr>'
        for u, topic, where, status in SYLLABUS)
    section("📋 Syllabus coverage", f"{used} of {len(SYLLABUS)} syllabus topics are used in real code. "
            "The ✗ topics are about games, routes or planning, which do not fit a URL checker.")
    st.html(f'<div class="table-wrap reveal"><table class="syllabus"><tr><th>Unit</th><th>Topic</th>'
            f'<th>Where</th><th>Status</th></tr>{rows}</table></div>')

    # ------------------------------------------------------------ 2. Data exploration
    explore = load_report("data_exploration")
    if explore:
        section("🧹 Data exploration (Unit 5)", "From explore_data.py: the kind of data, its quality, and how "
                "safe and phishing URLs differ.")
        chips = (f'<span class="chip">🗄️ {explore["rows"]:,} URLs</span>'
                 f'<span class="chip">✅ {explore["safe"]:,} safe</span>'
                 f'<span class="chip">⚠️ {explore["phishing"]:,} phishing</span>'
                 f'<span class="chip">❓ {explore["missing_values"]} missing values</span>'
                 f'<span class="chip">♊ {explore["duplicate_urls"]} duplicates</span>')
        types = "".join(f'<tr><td><code>{name}</code></td><td>{kind}</td></tr>'
                        for name, kind in explore["data_types"].items())
        safe, phish = explore["feature_means"]["safe"], explore["feature_means"]["phishing"]
        compare = ""
        for name in safe:
            top = max(safe[name], phish[name]) or 1
            compare += (f'<div class="cmp-row"><div class="bar-name">{name}</div><div>'
                        f'<div class="cmp-bar s" style="width:{safe[name] / top * 100:.0f}%"></div>'
                        f'<div class="cmp-bar p" style="width:{phish[name] / top * 100:.0f}%"></div></div>'
                        f'<div class="bar-val">{safe[name]} / {phish[name]}</div></div>')
        st.html(f"""
        <div class="ai-box reveal">{chips}
          <div class="ai-grid" style="margin-top:1rem">
            <div><div class="ai-sub"><b>Types of data</b></div>
              <table class="syllabus small">{types}</table></div>
            <div><div class="ai-sub"><b>Average value:</b> <span class="key s"></span> safe
              <span class="key p"></span> phishing</div>{compare}</div>
          </div>
          <div class="ai-text">💡 Insight: safe URLs have MORE hyphens (5.64) than phishing ones (0.98), because
            article links like <code>/my-long-article-title</code> use many. The human rule of thumb
            "many hyphens = phishing" is wrong for this data. Data beats intuition.</div>
        </div>""")

    # ------------------------------------------------------------ 3. Data fix story
    short_now = explore["short_urls"] if explore else {"safe": 2667, "phishing": 249}
    section("🔧 Data quality problem we found and fixed", "Unit 5 · Data quality and remediation: "
            "we fixed the DATA, not the code.")
    st.html(f"""
    <div class="ai-grid">
      <div class="ai-box reveal from-left"><span class="unit">Before</span>
        <div class="ai-big bad">google.com → Phishing 100%</div>
        <div class="ai-text">URLs of 20 characters or less: <b>0 safe vs 249 phishing</b>.
          The model learned the wrong rule "short URL = phishing".</div></div>
      <div class="ai-box reveal from-right"><span class="unit">After</span>
        <div class="ai-big good">google.com → Safe 99.3%</div>
        <div class="ai-text">We added 5,000 real home pages of top websites (Cisco Umbrella list).
          Short URLs now: <b>{short_now['safe']:,} safe vs {short_now['phishing']} phishing</b>.
          Sources: <code>data/SOURCE.md</code>.</div></div>
    </div>""")

    # ------------------------------------------------------------ 4. Knowledge base
    section("📚 Expert system knowledge base", f"All {len(RULES)} rules in expert_system.py, in plain words "
            "and in predicate logic (Units 3, 4, 6).")
    rule_rows = "".join(
        f'<tr><td><b>{r["id"]}</b></td><td>IF {" AND ".join(r["if"])} THEN {r["then"]}</td>'
        f'<td><code>{html.escape(r["logic"])}</code></td></tr>' for r in RULES)
    st.html(f'<div class="table-wrap reveal"><table class="syllabus"><tr><th>Rule</th><th>IF … THEN …</th>'
            f'<th>Predicate logic</th></tr>{rule_rows}</table></div>')

    # ------------------------------------------------------------ 5. Fuzzy logic playground
    section("🌫️ Fuzzy logic playground (Unit 4)", "Move the sliders. See how much the link belongs to each "
            "risk level, and the final defuzzified score.")
    with st.container(key="reveal-fuzzy", border=True):
        left, right = st.columns(2)
        chance = left.slider("Model's phishing chance", 0.0, 1.0, 0.35, 0.01)
        signs = left.slider("Warning signs", 0, 7, 1)
        result = fuzzy_risk(chance, signs)
        right.metric("Fuzzy risk score", f"{result['score']:.1f} / 100", result["label"])
        for level, value in result["risk_membership"].items():
            right.progress(float(min(value, 1.0)), text=f"{level}: {value:.2f}")
        left.caption(f"Chance memberships: {result['chance_membership']}  ·  "
                     f"Signs memberships: {result['signs_membership']}")

    # ------------------------------------------------------------ 6. Code viewer
    section("💻 See the real code", "Pick any AI file to read its full code. This is the exact code that runs.")
    with st.container(key="box-code"):
        names = [n for n in CODE_FILES if os.path.exists(n)]
        choice = st.selectbox("File", names, format_func=lambda n: f"{n}  —  {CODE_FILES[n]}")
        with open(choice, encoding="utf-8") as f:
            code = f.read()
        st.caption(f"{choice} · {len(code.splitlines())} lines")
        st.code(code, language="python", line_numbers=True)

    # ------------------------------------------------------------ 7. Run logs
    section("🧾 Proof: saved output of every script", "Made by python run_all.py. Each log shows what the "
            "script printed when it ran, and when.")
    with st.container(key="box-logs"):
        logs = sorted(f for f in os.listdir("reports") if f.endswith("_output.txt")) if os.path.isdir("reports") else []
        if not logs:
            st.info("No logs yet. Run `python run_all.py` first.")
        for log in logs:
            path = os.path.join("reports", log)
            when = datetime.fromtimestamp(os.path.getmtime(path)).strftime("%d %b %Y, %H:%M")
            with st.expander(f"📄 {log.replace('_output.txt', '.py')}  ·  ran on {when}"):
                with open(path, encoding="utf-8") as f:
                    st.code(f.read(), language="text")

    # ------------------------------------------------------------ 8. Limitations
    section("⚠️ Limitations (honest)", "What this project cannot do.")
    st.html('<div class="ai-box reveal">' + "".join(f'<div class="limit">⚠ {html.escape(t)}</div>'
                                                    for t in LIMITATIONS) + "</div>")

    # ------------------------------------------------------------ 9. Viva practice
    section("🎤 Viva practice", "Read the question, answer it out loud, then open the card to check. "
            "Tick the ones you know.")
    with st.container(key="box-viva"):
        known = 0
        for i, (question, answer) in enumerate(VIVA):
            with st.expander(f"Q{i + 1}. {question}"):
                st.write(answer)
                st.checkbox("I know this one", key=f"viva{i}")
            if st.session_state.get(f"viva{i}"):
                known += 1
        st.progress(known / len(VIVA), text=f"{known} of {len(VIVA)} answers known")

    # ------------------------------------------------------------ 10. Downloads
    section("⬇️ Download the proof", "Take the report and all the saved results with you.")
    with st.container(key="reveal-downloads"):
        col1, col2 = st.columns(2)
        if os.path.exists("AI_CONCEPTS_REPORT.md"):
            with open("AI_CONCEPTS_REPORT.md", "rb") as f:
                col1.download_button("📘 AI concepts report (.md)", f.read(), "AI_CONCEPTS_REPORT.md",
                                     use_container_width=True)
        col2.download_button("🗂️ Proof pack: code + results + screenshots (.zip)", proof_pack(),
                             "phishguard_proof.zip", use_container_width=True)


@st.cache_data(ttl=60)
def proof_pack():
    """Put the code, the saved results and the screenshots in one zip file (made at most once a minute)."""
    pack = io.BytesIO()
    with zipfile.ZipFile(pack, "w", zipfile.ZIP_DEFLATED) as z:
        for folder in ["reports", "screenshots"]:
            if os.path.isdir(folder):
                for name in sorted(os.listdir(folder)):
                    z.write(os.path.join(folder, name), f"{folder}/{name}")
        for name in list(CODE_FILES) + ["AI_CONCEPTS_REPORT.md", "README.md"]:
            if os.path.exists(name):
                z.write(name)
    return pack.getvalue()
