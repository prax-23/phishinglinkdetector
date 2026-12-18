# features.py
# This file turns a URL (text) into numbers.
# A machine learning model cannot read text, so we give it numbers instead.

import re

# The names of our features, in a fixed order.
# train.py and app.py use this list, so the order is always the same.
FEATURE_NAMES = [
    "length",
    "dot_count",
    "has_at",
    "has_https",
    "has_ip",
    "digit_count",
    "hyphen_count",
]

# A pattern that finds an IP address like 192.168.1.1
IP_PATTERN = re.compile(r"\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b")


def extract_features(url):
    """Take one URL and return a list of 7 numbers."""
    url = str(url).strip()

    # 1. How long is the URL? Phishing links are often very long.
    length = len(url)

    # 2. How many dots? Many dots can mean fake sub-domains.
    dot_count = url.count(".")

    # 3. Is there an @ sign? The browser ignores everything before @,
    #    so attackers use it to hide the real website. (1 = yes, 0 = no)
    has_at = 1 if "@" in url else 0

    # 4. Does it start with https? (1 = yes, 0 = no)
    has_https = 1 if url.lower().startswith("https://") else 0

    # 5. Does it use an IP address instead of a name? (1 = yes, 0 = no)
    has_ip = 1 if IP_PATTERN.search(url) else 0

    # 6. How many digits (0-9) are in the URL?
    digit_count = sum(1 for ch in url if ch.isdigit())

    # 7. How many hyphens (-)? Fake sites like "paypal-login-secure" use many.
    hyphen_count = url.count("-")

    return [length, dot_count, has_at, has_https, has_ip, digit_count, hyphen_count]


# This part runs only when you type: python features.py
# It is a quick test to see the features for two example URLs.
if __name__ == "__main__":
    test_urls = [
        "https://google.com",
        "http://192.168.1.1/login@bank",
    ]
    for test_url in test_urls:
        print(test_url)
        values = extract_features(test_url)
        for name, value in zip(FEATURE_NAMES, values):
            print(f"   {name:13} = {value}")
        print()
