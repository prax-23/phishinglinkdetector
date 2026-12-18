# Phishing Link Detector

A simple AI project. You type a URL, and the app says **Safe** or **Phishing**,
with a confidence in percent.

## How to run

```bash
pip install -r requirements.txt
python train.py
streamlit run app.py
```

`train.py` makes `model.pkl`. Then open the link that Streamlit shows
(usually http://localhost:8501).

## What the app has

- A dark "hacker" theme with falling green code.
- Check any link, or tap one of 4 example links.
- A big result card with an animated confidence ring.
- A "scan.log" terminal that types out the real scan, line by line.
- 7 "clue" cards that show what the model looked at, with warning signs in yellow.
- A history table of every link you checked (sortable).
- "Play with the model": sliders to build a pretend URL and see the answer change live.
- A model report: confusion matrix and which clues matter most.
- Scroll animations (Chrome and Edge): the hooded hacker face in the background zooms in and turns red, then zooms back out, sections zoom in
  as they appear, and a dot timeline at the bottom fills up. Click a dot to jump to a section.

Screenshots and a short scroll video are in the `screenshots/` folder.

## How it works (5 lines)

1. `features.py` turns a URL into 7 numbers: length, dots, @, https, IP address, digits, hyphens.
2. `train.py` does this for 55,233 real URLs in `data/urls.csv` (0 = safe, 1 = phishing).
3. It trains a Random Forest on 80% of the URLs and tests it on the other 20%.
4. The trained model is saved as `model.pkl`.
5. `app.py` loads the model, makes the 7 numbers for your URL, and shows the answer.

## Results

- Test accuracy: **96.13%** (on 11,047 URLs the model never saw).
- `https://google.com` → Safe (99.3%). `http://192.168.1.1/login@bank` → Phishing (100%).
- Data sources are listed in `data/SOURCE.md`.

## Known limit

The model only sees 7 simple numbers, not the real website.
Long https links on safe sites (for example a Google search link) can still be
marked as phishing, because few safe URLs in the data look like that.
See `data/SOURCE.md` for details.
