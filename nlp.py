# nlp.py
# A small piece of NLP (Natural Language Processing) for URLs.
# AI syllabus: Unit 1 - Natural Language Processing.
#
# Step 1 (tokenization): cut the URL text into words ("tokens").
# Step 2 (keyword spotting): look for words that phishing links often use,
#         like "login" or "verify".

import re

# Words that often appear in phishing links (they try to scare or rush you).
SUSPICIOUS_WORDS = {
    "login", "signin", "verify", "verification", "account", "update", "secure",
    "security", "bank", "confirm", "password", "wallet", "support", "unlock", "billing",
}


def tokenize_url(url):
    """Cut a URL into lowercase words. Example:
    'http://paypal-secure-login.com/account' -> ['http', 'paypal', 'secure', 'login', 'com', 'account']"""
    return [token for token in re.split(r"[^a-z0-9]+", str(url).lower()) if token]


def suspicious_words(url):
    """Return the suspicious words found in the URL (no repeats, in order)."""
    found = []
    for token in tokenize_url(url):
        if token in SUSPICIOUS_WORDS and token not in found:
            found.append(token)
    return found


# Quick test: python nlp.py
if __name__ == "__main__":
    for test_url in ["https://google.com", "http://paypal-secure-login-verify.com/account"]:
        print(test_url)
        print("   tokens:          ", tokenize_url(test_url))
        print("   suspicious words:", suspicious_words(test_url))
