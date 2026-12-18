# app.py
# The web app. Run it with:  streamlit run app.py
# The user types a URL, clicks Check, and sees Safe or Phishing with confidence.

import os

import joblib
import pandas as pd
import streamlit as st

from features import FEATURE_NAMES, extract_features

MODEL_FILE = "model.pkl"

st.set_page_config(page_title="Phishing Link Detector", page_icon="🔒")
st.title("🔒 Phishing Link Detector")
st.write("Type a URL and click **Check**. The AI model will say if it looks safe or like phishing.")

# Stop early if the model has not been trained yet.
if not os.path.exists(MODEL_FILE):
    st.error("model.pkl not found. Please run `python train.py` first.")
    st.stop()


# Load the model only once, then keep it in memory (faster).
@st.cache_resource
def load_model():
    return joblib.load(MODEL_FILE)


model = load_model()

url = st.text_input("URL", placeholder="https://example.com")

if st.button("Check"):
    if url.strip() == "":
        st.warning("Please type a URL first.")
    else:
        # Turn the URL into the same 7 numbers we used for training.
        features = pd.DataFrame([extract_features(url)], columns=FEATURE_NAMES)

        # predict_proba gives two numbers: [chance of safe, chance of phishing]
        safe_chance, phishing_chance = model.predict_proba(features)[0]

        if phishing_chance >= 0.5:
            st.error(f"⚠️ **Phishing**: {phishing_chance * 100:.1f}% confidence")
        else:
            st.success(f"✅ **Safe**: {safe_chance * 100:.1f}% confidence")

        # Show the numbers the model looked at, so the result is easy to explain.
        with st.expander("What the model looked at"):
            st.table(features.T.rename(columns={0: "value"}))

st.caption("This is a student project. Always be careful with links, even if they show Safe.")
