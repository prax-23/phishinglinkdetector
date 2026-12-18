# Where urls.csv comes from

`urls.csv` has 50,233 real URLs (columns `url`, `label`).
Nothing in it was made up.

| label | meaning  | count  | original source |
|-------|----------|--------|-----------------|
| 0     | safe     | 35,378 | ISCX-URL2016 benign list, University of New Brunswick: https://www.unb.ca/cic/datasets/url-2016.html |
| 1     | phishing | 14,855 | PhishTank verified online phishing URLs (May 2020): https://www.phishtank.com |

Both lists were downloaded from the public GitHub repo
https://github.com/shreyagopal/Phishing-Website-Detection-by-Machine-Learning-Techniques
(files `DataFiles/1.Benign_list_big_final.csv` and `DataFiles/2.online-valid.csv`).

How the file was built:
1. Read both lists.
2. Gave safe URLs label 0 and phishing URLs label 1.
3. Removed empty rows and duplicate URLs.

Known limits (good to say in a viva):
- The data is from 2016 (safe) and 2020 (phishing), so it is old.
- About 46% of the phishing URLs use https, but only about 6% of the safe URLs do.
  So the model may wrongly think "https = suspicious".
- Safe URLs are long page links (median 101 characters), while phishing URLs
  are shorter (median 57). Short safe links like a home page may look suspicious.
