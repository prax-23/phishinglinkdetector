# app.py
# The web app. Run it with:  streamlit run app.py
# The user types a URL, clicks Check, and sees Safe or Phishing with confidence.
# The look and the animations are in style.css.

import html
import os
import random

import joblib
import pandas as pd
import streamlit as st

from features import FEATURE_NAMES, extract_features

MODEL_FILE = "model.pkl"

st.set_page_config(page_title="Phishing Link Detector", page_icon="🔒", layout="centered")

# Load our CSS file (colours, cards, scroll animations).
with open("style.css", encoding="utf-8") as css_file:
    st.markdown(f"<style>{css_file.read()}</style>", unsafe_allow_html=True)

# Stop early if the model has not been trained yet.
if not os.path.exists(MODEL_FILE):
    st.error("model.pkl not found. Please run `python train.py` first.")
    st.stop()


# Load the model only once, then keep it in memory (faster).
@st.cache_resource
def load_model():
    return joblib.load(MODEL_FILE)


saved = load_model()
model = saved["model"]

# Simple text for each feature: icon, nice name, and a "warning sign" rule.
# These rules are common rules of thumb. They only help explain the result:
# the real decision is made by the AI model.
FEATURE_INFO = {
    "length":       ("📏", "URL length",     lambda v: v > 75, "Very long URLs can hide the real website."),
    "dot_count":    ("⚫", "Dots",           lambda v: v >= 4, "Many dots can mean fake sub-domains."),
    "has_at":       ("📧", "Has @",          lambda v: v == 1, "The browser ignores everything before @."),
    "has_https":    ("🔒", "Has https",      lambda v: v == 0, "No https means the connection is not encrypted."),
    "has_ip":       ("🔢", "Has IP address", lambda v: v == 1, "Real websites use names, not raw numbers."),
    "digit_count":  ("#️⃣", "Digits",         lambda v: v >= 5, "Many digits are common in random fake links."),
    "hyphen_count": ("➖", "Hyphens",        lambda v: v >= 2, "Fake sites like paypal-secure-login use many."),
}

EXAMPLES = [
    "https://google.com",
    "http://192.168.1.1/login@bank",
    "https://github.com",
    "http://paypal-secure-login-verify.com/account",
]

# Remember things between clicks (Streamlit runs the file again on every click).
if "url" not in st.session_state:
    st.session_state.url = ""
if "checked" not in st.session_state:
    st.session_state.checked = False
if "history" not in st.session_state:
    st.session_state.history = []


def use_example(example):
    """Put an example URL in the box and check it right away."""
    st.session_state.url = example
    st.session_state.checked = True


def check_url():
    st.session_state.checked = True


def predict(url):
    """Return the 7 features and the chance of phishing (0 to 1)."""
    features = pd.DataFrame([extract_features(url)], columns=FEATURE_NAMES)
    phishing_chance = model.predict_proba(features)[0][1]
    return features, phishing_chance


# ---------------------------------------------------------------- 1. Hero
accuracy = saved["accuracy"] * 100

# Green "code rain" for the background: 24 columns of 0s and 1s that fall down.
# A fixed seed makes the columns look the same every time (it is only decoration).
rain_maker = random.Random(7)
code_rain = "".join(
    f'<span class="rain" style="left:{i * 4.2:.1f}%; animation-duration:{7 + i % 6}s; '
    f'animation-delay:-{i % 5}s">{"".join(rain_maker.choice("01") for _ in range(45))}</span>'
    for i in range(24)
)
st.html(f"""
<div class="bg">
  {code_rain}
  <div class="hacker"></div>
  <div class="scanlines"></div>
</div>
<nav class="timeline" aria-label="Sections">
  <div class="tl-line"><div class="tl-fill"></div></div>
  <a href="#sec-top"    class="tl-dot d0"><span>Start</span></a>
  <a href="#sec-check"  class="tl-dot d1"><span>Check</span></a>
  <a href="#sec-play"   class="tl-dot d2"><span>Play</span></a>
  <a href="#sec-how"    class="tl-dot d3"><span>How</span></a>
  <a href="#sec-report" class="tl-dot d4"><span>Report</span></a>
</nav>
<div class="hero" id="sec-top">
  <div class="hero-bar">
    <div class="brand"><div class="brand-big">PHISH<span>GUARD</span></div>
      <div class="brand-small">&gt; scan before you click<span class="cursor">_</span></div></div>
    <div class="hero-actions"><span class="badge-round">&gt;_</span>
      <a class="pill" href="#sec-check">Scan a link <i>now</i></a></div>
  </div>
  <div class="hero-title">Is this link <span class="hl">safe</span>,<br>or is it <span class="hl bad glitch" data-text="phishing">phishing</span>?</div>
  <div class="hero-sub">Paste any link. A Random Forest model checks 7 clues in the URL
  and tells you the answer with a confidence score.</div>
  <div class="stats">
    <div class="stat"><div class="stat-value"><span class="count" style="--target:{int(accuracy)}"></span>.{int(round(accuracy % 1 * 100)):02d}%</div>
      <div class="stat-label">accuracy on unseen URLs</div></div>
    <div class="stat"><div class="stat-value"><span class="count" style="--target:{saved['total_urls']}"></span></div>
      <div class="stat-label">real URLs learned from</div></div>
    <div class="stat"><div class="stat-value"><span class="count" style="--target:{len(FEATURE_NAMES)}"></span></div>
      <div class="stat-label">clues checked per URL</div></div>
  </div>
  <div class="scroll-hint">Scroll to explore ↓</div>
</div>
""")


# ---------------------------------------------------------------- 2. Check a URL
st.html('<div class="section-title reveal" id="sec-check">🔍 Check a link</div>'
        '<div class="section-sub reveal">Type a URL, or tap an example below.</div>')

with st.container(key="reveal-check"):
    st.text_input("URL", key="url", placeholder="https://example.com", label_visibility="collapsed",
                  on_change=check_url)
    st.button("Check", type="primary", on_click=check_url, use_container_width=True)
    example_columns = st.columns(2)
    for i, example in enumerate(EXAMPLES):
        example_columns[i % 2].button(example, key=f"ex{i}", on_click=use_example, args=(example,),
                                      use_container_width=True)

url = st.session_state.url.strip()

if st.session_state.checked and url == "":
    st.warning("Please type a URL first.")

if st.session_state.checked and url:
    features, phishing_chance = predict(url)
    values = features.iloc[0].to_dict()
    is_phishing = phishing_chance >= 0.5
    confidence = (phishing_chance if is_phishing else 1 - phishing_chance) * 100
    flags = [name for name in FEATURE_NAMES if FEATURE_INFO[name][2](values[name])]

    # Save this check in the history (newest first, no repeats in a row).
    if not st.session_state.history or st.session_state.history[0]["URL"] != url:
        st.session_state.history.insert(0, {
            "URL": url,
            "Result": "Phishing" if is_phishing else "Safe",
            "Phishing chance": round(phishing_chance * 100, 1),
            "Warning signs": len(flags),
        })

    # ------------------------------------------------------------ Result card
    kind = "phishing" if is_phishing else "safe"
    colour = "var(--bad)" if is_phishing else "var(--good)"
    word = "⚠️ Phishing" if is_phishing else "✅ Safe"
    advice = ("Do not open this link or type a password on it."
              if is_phishing else "This link looks normal. Still, stay careful with passwords.")
    st.html(f"""
    <div class="result {kind}">
      <div class="gauge" style="--target:{confidence:.1f}; --color:{colour}">
        <div class="gauge-inner"><div><div class="gauge-num">{confidence:.1f}%</div>
        <div class="gauge-label">confidence</div></div></div>
      </div>
      <div style="flex:1 1 260px">
        <div class="verdict {kind}">{word}</div>
        <div class="result-url">{url}</div>
        <span class="chip">🎯 Phishing chance: {phishing_chance * 100:.1f}%</span>
        <span class="chip">🚩 Warning signs: {len(flags)} of 7</span>
        <div style="margin-top:.7rem">{advice}</div>
      </div>
    </div>
    """)

    # ------------------------------------------------------------ Scan terminal
    # A small "hacker terminal" that types out the real scan, line by line.
    lines = [f"$ phishguard scan {url}", "> turning the URL into 7 numbers..."]
    for name in FEATURE_NAMES:
        mark = "[!]" if FEATURE_INFO[name][2](values[name]) else "[ok]"
        lines.append(f"  {mark:5} {name:13} = {values[name]}")
    lines.append("> asking 100 decision trees to vote...")
    lines.append(f"> VERDICT: {'PHISHING' if is_phishing else 'SAFE'} ({confidence:.1f}% confidence)")
    term_rows = "".join(
        f'<div class="term-line{" warn" if "[!]" in line else ""}{" final " + kind if "VERDICT" in line else ""}" '
        f'style="--i:{i}; --w:{len(line) + 1}ch">{html.escape(line)}</div>'
        for i, line in enumerate(lines)
    )
    st.html(f'<div class="terminal"><div class="term-bar"><span></span><span></span><span></span>'
            f'<b>scan.log</b></div>{term_rows}</div>')

    # ------------------------------------------------------------ 3. Feature cards
    st.html('<div class="section-title reveal">🧩 What the model looked at</div>'
            '<div class="section-sub reveal">The 7 numbers made from this URL. '
            'Yellow = a common warning sign, green = looks normal.</div>')
    cards = []
    for i, name in enumerate(FEATURE_NAMES):
        icon, nice_name, is_flag, text = FEATURE_INFO[name]
        flag = is_flag(values[name])
        shown = ("yes" if values[name] else "no") if name.startswith("has_") else values[name]
        side = "from-left" if i % 2 == 0 else "from-right"
        cards.append(f"""
        <div class="card reveal {side} {'flag' if flag else 'ok'}">
          <div class="card-top"><span class="card-icon">{icon}</span>
          <span class="tag {'flag' if flag else 'ok'}">{'warning sign' if flag else 'looks normal'}</span></div>
          <div class="card-value">{shown}</div>
          <div class="card-name">{nice_name}</div>
          <div class="card-text">{text}</div>
        </div>""")
    st.html('<div class="cards">' + "".join(cards) + "</div>")

# ---------------------------------------------------------------- 4. History
if st.session_state.history:
    st.html('<div class="section-title reveal">🕘 Your checks</div>'
            '<div class="section-sub reveal">Every URL you checked in this visit. Click a column to sort.</div>')
    with st.container(key="reveal-history"):
        st.dataframe(
            pd.DataFrame(st.session_state.history),
            hide_index=True,
            use_container_width=True,
            column_config={
                "Phishing chance": st.column_config.ProgressColumn(
                    "Phishing chance", format="%.1f%%", min_value=0, max_value=100),
            },
        )
        if st.button("Clear history"):
            st.session_state.history = []
            st.rerun()

# ---------------------------------------------------------------- 5. Play with the model
st.html('<div class="section-title reveal" id="sec-play">🎛️ Play with the model</div>'
        '<div class="section-sub reveal">Move the sliders to build a "pretend" URL '
        'and watch the model change its mind. This shows what it learned.</div>')
with st.container(key="reveal-play", border=True):
    left, right = st.columns(2)
    play = {
        "length": left.slider("📏 URL length", 5, 200, 30),
        "dot_count": left.slider("⚫ Dots", 0, 10, 1),
        "digit_count": left.slider("#️⃣ Digits", 0, 40, 0),
        "hyphen_count": left.slider("➖ Hyphens", 0, 10, 0),
        "has_https": int(right.toggle("🔒 Has https", value=True)),
        "has_at": int(right.toggle("📧 Has @")),
        "has_ip": int(right.toggle("🔢 Has IP address")),
    }
    play_chance = model.predict_proba(pd.DataFrame([play], columns=FEATURE_NAMES))[0][1]
    right.metric("Phishing chance", f"{play_chance * 100:.1f}%")
    right.progress(float(play_chance))
    right.markdown("**⚠️ Model says: Phishing**" if play_chance >= 0.5 else "**✅ Model says: Safe**")

# ---------------------------------------------------------------- 6. How it works
st.html("""
<div class="section-title reveal" id="sec-how">⚙️ How it works</div>
<div class="section-sub reveal">From a link to an answer in 4 steps.</div>
<div class="steps">
  <div class="step reveal from-right" data-n="1"><div class="step-title">You paste a URL</div>
    <div class="step-text">For example http://192.168.1.1/login@bank</div></div>
  <div class="step reveal from-right" data-n="2"><div class="step-title">features.py turns it into 7 numbers</div>
    <div class="step-text">Length, dots, @, https, IP address, digits and hyphens.</div></div>
  <div class="step reveal from-right" data-n="3"><div class="step-title">The Random Forest votes</div>
    <div class="step-text">100 decision trees each say "safe" or "phishing". The share of votes is the confidence.</div></div>
  <div class="step reveal from-right" data-n="4"><div class="step-title">You see the answer</div>
    <div class="step-text">Safe or Phishing, with the confidence in percent.</div></div>
</div>
""")

# ---------------------------------------------------------------- 7. Model report
m = saved["confusion_matrix"]
st.html(f"""
<div class="section-title reveal" id="sec-report">📊 Model report</div>
<div class="section-sub reveal">Tested on {saved['test_size']:,} URLs the model never saw during training.</div>
<div class="matrix reveal">
  <div></div><div class="m-head">model said <b>Safe</b></div><div class="m-head">model said <b>Phishing</b></div>
  <div class="m-head">really <b>Safe</b></div>
  <div class="m-cell right" title="Safe URLs correctly called safe"><div class="m-num">{m[0][0]:,}</div><div class="m-text">✓ correct</div></div>
  <div class="m-cell wrong" title="Safe URLs wrongly called phishing (false alarm)"><div class="m-num">{m[0][1]:,}</div><div class="m-text">✗ false alarm</div></div>
  <div class="m-head">really <b>Phishing</b></div>
  <div class="m-cell wrong" title="Phishing URLs the model missed (dangerous)"><div class="m-num">{m[1][0]:,}</div><div class="m-text">✗ missed</div></div>
  <div class="m-cell right" title="Phishing URLs correctly caught"><div class="m-num">{m[1][1]:,}</div><div class="m-text">✓ caught</div></div>
</div>
""")

importance = sorted(saved["feature_importance"].items(), key=lambda pair: -pair[1])
top_score = importance[0][1]
bars = "".join(
    f'<div class="bar-row" title="{FEATURE_INFO[name][1]}: {score * 100:.1f}% of the decisions">'
    f'<div class="bar-name">{FEATURE_INFO[name][1]}</div>'
    f'<div class="bar-track"><div class="bar" style="width:{score / top_score * 100:.1f}%"></div></div>'
    f'<div class="bar-val">{score * 100:.1f}%</div></div>'
    for name, score in importance
)
st.html('<div class="section-title reveal" style="font-size:1.3rem">Which clues matter most?</div>'
        '<div class="section-sub reveal">How much the model used each clue (feature importance).</div>'
        f'<div class="bars reveal">{bars}</div>')

st.html('<div class="footer">🎓 Student project · The model only reads the URL text, '
        'not the real website. Always be careful with links, even if they show Safe.</div>')
