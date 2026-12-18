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
