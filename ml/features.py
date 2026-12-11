from urllib.parse import urlparse

WORDS = ['login', 'verify', 'update', 'secure', 'bank', 'account',
         'free', 'bonus', 'confirm', 'password', 'signin', 'paypal']

# dataset ലെ കോളങ്ങളുടെ അതേ പേരും ക്രമവും
FEATURE_COLUMNS = [
    'url_length', 'at_symbol', 'sensitive_words_count', 'path_length',
    'isHttps', 'nb_dots', 'nb_hyphens', 'nb_and', 'nb_www',
    'nb_com', 'nb_underscore',
]


def extract_features(url):
    url = str(url).strip()
    p = urlparse(url if '://' in url else 'http://' + url)
    low = url.lower()
    return [
        len(url),
        url.count('@'),
        sum(low.count(w) for w in WORDS),
        len(p.path),
        1 if low.startswith('https') else 0,
        url.count('.'),
        url.count('-'),
        url.count('&'),
        low.count('www'),
        low.count('.com'),
        url.count('_'),
    ]