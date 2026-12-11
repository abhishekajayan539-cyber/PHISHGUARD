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