# Phishing Link Detector

A simple AI project. You type a URL, and the app says **Safe** or **Phishing**,
with a confidence in percent.

## How to run

```bash
pip install -r requirements.txt
python run_all.py
streamlit run app.py
```

`run_all.py` runs every AI step in order (about 25 seconds) and saves the proof of each
step in `reports/`. Then open the link that Streamlit shows (usually http://localhost:8501).

## Put it online (free)

The trained models (`model.pkl`, `nn_model.pkl`) are saved in this repo, so the app runs without training first.

1. Go to https://share.streamlit.io and sign in with GitHub.
2. Click **Create app** and pick this repository.
3. Set the branch (`main` after the pull request is merged) and the main file `app.py`.
4. Click **Deploy**. After 2–3 minutes you get a link like `https://<name>.streamlit.app`.

`requirements.txt` pins the library versions, so the online server loads the same models that were trained here.
Use Chrome or Edge to see the scroll animations.

## AI concepts used

See **[AI_CONCEPTS_REPORT.md](AI_CONCEPTS_REPORT.md)** for the full list with code locations,
results and viva answers. In short:

- Unit 1: intelligent agent with PEAS (`agent.py`), NLP tokenization (`nlp.py`)
- Unit 2: hill climbing search for the best model settings (`tune_model.py`)
- Units 3 + 4: expert system with forward and backward chaining, default reasoning (`expert_system.py`), fuzzy logic (`fuzzy_logic.py`)
- Unit 5: data types and quality (`explore_data.py`), supervised learning (`train.py`), unsupervised K-Means (`clustering.py`)
- Unit 6: perceptron and multilayer perceptron with backpropagation (`neural_network.py`)

## What the app has

- A dark "hacker" theme with falling green code.
- Check any link, or tap one of 4 example links.
- A big result card with an animated confidence ring.
- A "scan.log" terminal that types out the real scan, line by line.
- The questions one decision tree asked about your link (a learned IF–THEN rule).
- 7 "clue" cards that show what the model looked at, with warning signs in yellow.
- A history table of every link you checked (sortable).
- "Play with the model": sliders to build a pretend URL and see the answer change live.
- "The AI behind this answer": the agent cycle, NLP tokens, every tree's vote, the neural network,
  expert system and fuzzy logic opinions, and live forward and backward chaining traces.
- "AI concepts used": every syllabus concept with its file and real results (model comparison,
  backpropagation loss curve, K-Means groups, hill climbing path).
- A model report: confusion matrix and which clues matter most.
- "Project report & proof" (`report_page.py`): syllabus coverage table, data exploration, the data fix story,
  the expert system knowledge base, a fuzzy logic playground, the real code of every AI file,
  the saved run logs, limitations, viva practice cards, and downloads (report + proof pack zip).
- Scroll animations (Chrome and Edge): the hooded hacker face in the background zooms in and turns red, then zooms back out, sections zoom in
  as they appear, and a dot timeline at the bottom fills up. Click a dot to jump to a section.

Screenshots and a short scroll video are in the `screenshots/` folder.

## How it works (5 lines)

1. `features.py` turns a URL into 7 numbers: length, dots, @, https, IP address, digits, hyphens.
2. `train.py` does this for 55,233 real URLs in `data/urls.csv` (0 = safe, 1 = phishing).
3. It trains a Random Forest (settings found by hill climbing) on 80% of the URLs and tests it on the other 20%.
4. The trained model is saved as `model.pkl`.
5. `app.py` loads the model, makes the 7 numbers for your URL, and shows the answer.

## Results

- Test accuracy: **96.11%** (on 11,047 URLs the model never saw).
- Compared on the same test URLs: Decision Tree 95.58%, MLP neural network 94.57%, Perceptron 71.33%.
  The rule-only expert system scored 76.57%.
- `https://google.com` → Safe (99.3%). `http://192.168.1.1/login@bank` → Phishing (100%).
- Data sources are listed in `data/SOURCE.md`.

## Known limit

The model only sees 7 simple numbers, not the real website.
Long https links on safe sites (for example a Google search link) can still be
marked as phishing, because few safe URLs in the data look like that.
See `data/SOURCE.md` for details.
