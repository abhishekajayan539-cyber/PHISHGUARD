import re
from pathlib import Path
from urllib.parse import urlparse

import joblib
import pandas as pd

ML_DIR = Path(__file__).resolve().parent.parent / 'ml'
_cache = {}

TRUSTED_DOMAINS = {
    'google.com', 'www.google.com', 'accounts.google.com',
    'youtube.com', 'www.youtube.com',
    'github.com', 'www.github.com',
    'microsoft.com', 'www.microsoft.com', 'login.microsoftonline.com',
    'apple.com', 'www.apple.com',
    'amazon.in', 'www.amazon.in', 'amazon.com', 'www.amazon.com',
    'sbi.co.in', 'www.sbi.co.in', 'onlinesbi.sbi',
    'hdfcbank.com', 'www.hdfcbank.com',
    'icicibank.com', 'www.icicibank.com',
    'axisbank.com', 'www.axisbank.com',
    'paytm.com', 'www.paytm.com',
    'phonepe.com', 'www.phonepe.com',
    'whatsapp.com', 'www.whatsapp.com',
    'instagram.com', 'www.instagram.com',
    'facebook.com', 'www.facebook.com',
    'netflix.com', 'www.netflix.com',
    'paypal.com', 'www.paypal.com',
}

SENSITIVE = [
    'login', 'verify', 'secure', 'account', 'update', 'bank',
    'confirm', 'password', 'signin', 'otp', 'kyc', 'wallet', 'refund'
]

BRANDS = [
    'sbi', 'paypal', 'amazon', 'google', 'facebook', 'whatsapp',
    'paytm', 'phonepe', 'gpay', 'hdfc', 'icici', 'axis', 'netflix', 'instagram'
]

BAD_TLDS = (
    '.xyz', '.top', '.tk', '.ml', '.ga', '.cf', '.gq',
    '.click', '.work', '.buzz', '.zip', '.mov', '.support'
)

SHORTENERS = {
    'bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'ow.ly', 'is.gd', 'rb.gy', 'cutt.ly'
}

URGENT = [
    'urgent', 'immediately', 'within 24 hours', 'within 12 hours', 'blocked',
    'suspended', 'deactivated', 'expire', 'last chance', 'last warning', 'act now'
]

SECRETS = [
    'otp', 'password', 'cvv', 'pin', 'mpin', 'card number',
    'account number', 'kyc', 'pan card', 'netbanking'
]

REWARD = [
    'you have won', 'winner', 'prize', 'lottery', 'free gift',
    'reward', 'cashback', 'congratulations', 'claim now', 'bonus'
]


def _load(name):
    if name not in _cache:
        _cache[name] = joblib.load(ML_DIR / name)
    return _cache[name]


def _category(score):
    score = max(0, min(100, int(round(score))))
    if score >= 60:
        return 'dangerous', 'Dangerous'
    if score >= 30:
        return 'suspicious', 'Suspicious'
    return 'safe', 'Likely safe'


def _is_valid_host(host):
    if not host or '.' not in host:
        return False
    if re.fullmatch(r'\d{1,3}(\.\d{1,3}){3}', host):
        return False
    parts = host.split('.')
    return all(bool(p) and len(p) <= 63 for p in parts) and len(parts[-1]) >= 2


def _ml_features(url, parsed, host, columns):
    low = url.lower()
    row = {
        'url_length': len(url),
        'valid_url': int(_is_valid_host(host)),
        'at_symbol': url.count('@'),
        'sensitive_words_count': sum(w in low for w in SENSITIVE),
        'path_length': len(parsed.path or ''),
        'isHttps': int(parsed.scheme == 'https'),
        'nb_dots': url.count('.'),
        'nb_hyphens': url.count('-'),
        'nb_and': url.count('&'),
        'nb_or': low.count('||') + low.count('|'),
        'nb_www': low.count('www'),
        'nb_com': low.count('com'),
        'nb_underscore': url.count('_'),
    }
    for col in columns:
        row.setdefault(col, 0)
    return pd.DataFrame([row])[columns]


def analyze_url(url):
    url = (url or '').strip()
    if not url:
        return {
            'category': 'suspicious',
            'label': 'Suspicious',
            'score': 35,
            'reasons': ['No website address was provided.'],
        }

    parsed = urlparse(url if '://' in url else 'http://' + url)
    host = parsed.netloc.lower().split(':')[0]
    low = url.lower()
    reasons, rule = [], 0

    if host in TRUSTED_DOMAINS:
        return {
            'category': 'safe',
            'label': 'Likely safe',
            'score': 5,
            'reasons': ['This matches a verified official domain.'],
        }

    if not host or '.' not in host:
        rule += 45
        reasons.append('The address is incomplete or not a valid domain.')

    if re.fullmatch(r'\d{1,3}(\.\d{1,3}){3}', host):
        rule += 40
        reasons.append('The address uses a raw IP number instead of a domain name.')

    if 'xn--' in host:
        rule += 35
        reasons.append('The domain uses punycode (xn--), often used for look-alike spoofing.')

    if '@' in url:
        rule += 30
        reasons.append('The address contains an @ symbol, which can hide the real destination.')

    if host in SHORTENERS:
        rule += 25
        reasons.append('Uses a shortened link that hides the actual destination website.')

    if parsed.scheme != 'https':
        rule += 10
        reasons.append('The site does not use HTTPS encryption.')

    if host.count('.') >= 3:
        rule += 18
        reasons.append('The address uses multiple sub-domains to mimic a real site.')

    if host.count('-') >= 2:
        rule += 15
        reasons.append('The domain name contains multiple hyphens.')

    if len(url) > 90:
        rule += 12
        reasons.append('The address is unusually long.')

    if host.endswith(BAD_TLDS):
        rule += 22
        reasons.append('The domain ending is frequently abused by phishing campaigns.')

    found = [w for w in SENSITIVE if w in low]
    if found:
        rule += min(30, 10 * len(found))
        reasons.append('Contains high-risk keywords: ' + ', '.join(found) + '.')

    for b in BRANDS:
        official_suffixes = (f'{b}.com', f'{b}.co.in', f'{b}.in', f'{b}.org', f'{b}bank.com')
        is_official = any(host == s or host.endswith('.' + s) for s in official_suffixes)
        if b in host and not is_official:
            rule += 35
            reasons.append(f'Imitates "{b}" inside an unofficial domain name.')
            break

    prob = 0.0
    try:
        bundle = _load('url_model.joblib')
        prob = float(bundle['model'].predict_proba(_ml_features(url, parsed, host, bundle['columns']))[0][1])
        if prob >= 0.65:
            reasons.append(f'ML model flagged a {round(prob * 100)}% phishing similarity.')
    except Exception:
        pass

    rule_capped = min(100, rule)
    ml_score = prob * 100
    # Combine rule evidence and ML score so strong threats are never diluted
    score = round(max(rule_capped * 0.65 + ml_score * 0.35, rule_capped * 0.85, ml_score * 0.85))
    category, label = _category(score)
    return {'category': category, 'label': label, 'score': score, 'reasons': reasons}


def analyze_message(text):
    text = (text or '').strip()
    if not text:
        return {
            'category': 'suspicious',
            'label': 'Suspicious',
            'score': 35,
            'reasons': ['No message text was provided.'],
        }

    low = text.lower()
    reasons, rule = [], 0

    if any(w in low for w in URGENT):
        rule += 25
        reasons.append('Creates urgency or threatens account suspension/blocking.')

    if any(w in low for w in SECRETS):
        rule += 35
        reasons.append('Requests or mentions sensitive credentials (OTP, PIN, password, or KYC).')

    if any(w in low for w in REWARD):
        rule += 25
        reasons.append('Promises unexpected prizes, refunds, or cashback rewards.')

    if re.search(r'\.(apk|exe|scr|bat)\b', low):
        rule += 40
        reasons.append('Mentions a downloadable app/executable file (.apk/.exe).')

    links = [l.rstrip('.,)!?') for l in re.findall(r'(?:https?://|www\.)\S+', text)]
    if links:
        rule += 15
        reasons.append('Contains a clickable link.')
        for link in links:
            link_res = analyze_url(link)
            if link_res['category'] != 'safe':
                rule += 30
                reasons.append(f'Embedded link is risky ({link_res["score"]}% risk): {link}')
                break

    if links and (any(w in low for w in URGENT) or any(w in low for w in SECRETS)):
        rule += 15
        reasons.append('Combines urgent/credential triggers with a link — a classic phishing pattern.')

    prob = 0.0
    try:
        model = _load('message_model.joblib')['model']
        prob = float(model.predict_proba([text])[0][1])
        if prob >= 0.65:
            reasons.append(f'ML model flagged a {round(prob * 100)}% scam text similarity.')
    except Exception:
        pass

    rule_capped = min(100, rule)
    ml_score = prob * 100
    score = round(max(rule_capped * 0.65 + ml_score * 0.35, rule_capped * 0.85, ml_score * 0.85))
    category, label = _category(score)
    return {'category': category, 'label': label, 'score': score, 'reasons': reasons}
