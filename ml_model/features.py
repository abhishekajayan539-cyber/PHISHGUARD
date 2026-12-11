import re
from urllib.parse import urlparse

SUSPICIOUS_WORDS = ['login', 'verify', 'update', 'bank', 'secure', 'account', 'free', 'win', 'kyc', 'otp']

def extract_url_features(url: str):
    u = url.strip().lower()
    parsed = urlparse(u if '://' in u else 'http://' + u)
    host = parsed.netloc

    has_ip = 1 if re.match(r'^\d{1,3}(\.\d{1,3}){3}$', host.split(':')[0]) else 0
    word_hits = sum(1 for w in SUSPICIOUS_WORDS if w in u)

    features = [
        len(u),
        u.count('.'),
        1 if '@' in u else 0,
        1 if u.startswith('https://') else 0,
        has_ip,
        u.count('-'),
        word_hits,
    ]

    reasons = []
    if len(u) > 75:
        reasons.append('URL is unusually long')
    if '@' in u:
        reasons.append('URL contains "@" symbol')
    if not u.startswith('https://'):
        reasons.append('Connection is not using HTTPS')
    if has_ip:
        reasons.append('Uses a raw IP address instead of a domain name')
    if u.count('.') > 3:
        reasons.append('Too many subdomains/dots in the link')
    if word_hits > 0:
        reasons.append('Contains sensitive keywords (e.g., login, verify, bank)')

    return features, reasons
