# Where urls.csv comes from

`urls.csv` has 55,233 real URLs (columns `url`, `label`).
No URL in it was made up.

| label | meaning  | count  | original source |
|-------|----------|--------|-----------------|
| 0     | safe     | 35,378 | ISCX-URL2016 benign list, University of New Brunswick: https://www.unb.ca/cic/datasets/url-2016.html |
| 0     | safe     | 5,000  | Home pages of top websites from the Cisco Umbrella Top 1 Million list: https://s3-us-west-1.amazonaws.com/umbrella-static/index.html |
| 1     | phishing | 14,855 | PhishTank verified online phishing URLs (May 2020): https://www.phishtank.com |

The ISCX and PhishTank lists were downloaded from the public GitHub repo
https://github.com/shreyagopal/Phishing-Website-Detection-by-Machine-Learning-Techniques
(files `DataFiles/1.Benign_list_big_final.csv` and `DataFiles/2.online-valid.csv`).

How the file was built:
1. Read the ISCX and PhishTank lists.
2. Gave safe URLs label 0 and phishing URLs label 1.
3. From the Umbrella list (downloaded December 2026), took the first 5,000 domains
   that are a plain website name like `google.com` or `www.google.com`
   (no deeper sub-domains), and turned each one into a home page URL: `https://` + domain.
   This was added because the first version had no short home pages at all,
   so the model called `https://google.com` phishing.
4. Removed empty rows and duplicate URLs.

Known limits (good to say in a viva):
- The ISCX data is from 2016 and the PhishTank data from 2020, so it is old.
- The Umbrella list ranks domains by how often they are looked up, not by how safe they are.
  The top 5,000 are almost all big, normal services, but a few may be ad or tracking domains.
- Safe URLs are mostly either long page links (ISCX) or bare home pages (Umbrella).
  A long https link on a safe site, like a Google search link, can still look like phishing to the model.
