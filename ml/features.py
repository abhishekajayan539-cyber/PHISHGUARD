<<<<<<< HEAD
import re
from urllib.parse import urlparse

SUSPICIOUS_WORDS = ['login', 'verify', 'secure', 'account', 'update', 'bank',
                    'confirm', 'password', 'signin', 'otp', 'kyc', 'free',
                    'bonus', 'win', 'prize']

def extract_url_features(url):
    url = str(url).strip()
    parsed = urlparse(url if '://' in url else 'http://' + url)
    host = parsed.netloc.lower()
    lower = url.lower()
    return {
        'url_length': len(url),
        'host_length': len(host),
        'dot_count': host.count('.'),
        'hyphen_count': host.count('-'),
        'digit_count': sum(c.isdigit() for c in url),
        'has_at': int('@' in url),
        'has_ip': int(bool(re.fullmatch(r'\d{1,3}(\.\d{1,3}){3}(:\d+)?', host))),
        'is_https': int(parsed.scheme == 'https'),
        'path_length': len(parsed.path),
        'param_count': url.count('&') + url.count('?'),
        'suspicious_words': sum(w in lower for w in SUSPICIOUS_WORDS),
        'subdomain_count': max(host.count('.') - 1, 0),
    }
=======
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
>>>>>>> 1cde4059ec32711ed37297061a644e10daaac544
