# report_page.py
# The "Project report & proof" part of the website (app.py calls show_report()).
# It shows, on the website: syllabus coverage, data exploration,
# the data fix, the expert system knowledge base, and a fuzzy logic playground.

import html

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

def section(title, sub, anchor=None):
    anchor_attr = f' id="{anchor}"' if anchor else ""
    st.html(f'<div class="ai-title reveal" style="margin-top:2rem; font-size:1.3rem"{anchor_attr}>{title}</div>'
            f'<div class="section-sub reveal">{sub}</div>')


def show_report(load_report):
    """Draw the whole report part of the website. load_report(name) reads reports/<name>.json."""
    st.html('<div class="section-title reveal" id="sec-proof">📘 Project report &amp; proof</div>'
            '<div class="section-sub reveal">Which syllabus topics are used, the data, the data fix, '
            'the knowledge base and a fuzzy logic playground.</div>')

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
