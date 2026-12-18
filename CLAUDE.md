# Phishing Link Detector

## Goal
A simple AI project for college.
The user types a URL, and the app says **Safe** or **Phishing**,
with a confidence score in percent.

## Stack
- Python
- pandas (read the data)
- scikit-learn (train the model)
- joblib (save and load the model)
- Streamlit (the web app)

No other libraries.

## Dataset
- File: `data/urls.csv`
- Columns: `url`, `label`
- Label: `0` = safe, `1` = phishing
- If the file is missing, say so. Never invent or generate fake data.

## Files (one file per task)
- `features.py` - turns a URL into numbers (features)
- `train.py` - trains the model and saves `model.pkl`
- `nlp.py` - URL tokenization and suspicious words (NLP)
- `explore_data.py` - data types, data quality, structure of data
- `tune_model.py` - hill climbing search for the best model settings
- `neural_network.py` - perceptron and MLP (backpropagation) comparison
- `clustering.py` - K-Means unsupervised learning
- `expert_system.py` - rule-based expert system, forward and backward chaining
- `fuzzy_logic.py` - fuzzy risk level
- `agent.py` - the intelligent agent (perceive, think, act) used by the app
- `run_all.py` - runs every AI step in order and saves the proof in `reports/`
- `AI_CONCEPTS_REPORT.md` - which syllabus AI concepts are used, where, and their results
- `report_page.py` - the "Project report & proof" part of the website
- `app.py` - the Streamlit app
- `style.css` - the look and animations of the app (plain CSS)
- `static/hacker.svg` - the hooded hacker (face made of green code) in the app background
- `.streamlit/config.toml` - the app's dark theme
- `requirements.txt` - the libraries to install
- `README.md` - what the project does and how to run it

## Rules
- Keep the code simple. A beginner should understand it.
- Write comments in easy English.
- One file per task. Do not mix jobs in one file.
- Work step by step. Finish one step, run it, show the result,
  then wait for the user to say "next".
