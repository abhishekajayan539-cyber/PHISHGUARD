from django.shortcuts import get_object_or_404
from django.shortcuts import redirect
from django.contrib.auth import login, logout
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
import os
import joblib
import pandas as pd
from django.conf import settings
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
import re
from .models import (URLScan, MessageScan, ThreatReport,
                     Feedback, Complaint, Awareness)
from ml.features import extract_features, FEATURE_COLUMNS

MODEL = joblib.load(os.path.join(settings.BASE_DIR, 'ml', 'url_model.pkl'))


def get_reasons(url):
    reasons = []
    low = url.lower()
    if len(url) > 75:
        reasons.append('URL വളരെ നീളമുള്ളതാണ്')
    if '@' in url:
        reasons.append('URL ൽ @ ചിഹ്നം ഉണ്ട്')
    if not low.startswith('https'):
        reasons.append('HTTPS ഉപയോഗിക്കുന്നില്ല')
    if url.count('-') >= 3:
        reasons.append('ഒരുപാട് ഹൈഫൻ (-) ഉണ്ട്')
    if url.count('.') >= 4:
        reasons.append('ഒരുപാട് ഡോട്ടുകൾ (subdomains) ഉണ്ട്')
    for w in ['login', 'verify', 'update', 'secure', 'bank', 'account', 'password', 'confirm']:
        if w in low:
            reasons.append(f'സംശയാസ്പദമായ വാക്ക്: {w}')
    return reasons


@login_required
def scan_url(request):
    result = None
    if request.method == 'POST':
        url = request.POST.get('url', '').strip()
        if url:
            X = pd.DataFrame([extract_features(url)], columns=FEATURE_COLUMNS)
            score = float(MODEL.predict_proba(X)[0][1])
            if score >= 0.7:
                label = 'Dangerous'
            elif score >= 0.4:
                label = 'Suspicious'
            else:
                label = 'Likely Safe'
            result = URLScan.objects.create(
                user=request.user, url=url, result=label,
                score=round(score, 2),
                reasons=', '.join(get_reasons(url)))
    return render(request, 'scan_url.html', {'result': result})
def register_view(request):
    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('scan_url')
    return render(request, 'register.html', {'form': form})


def login_view(request):
    form = AuthenticationForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.get_user())
        return redirect('scan_url')
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    if request.method == 'POST':
        logout(request)
    return redirect('login')
@login_required
def history_view(request):
    scans = URLScan.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'history.html', {'scans': scans})


@login_required
def delete_scan(request, scan_id):
    if request.method == 'POST':
        scan = get_object_or_404(URLScan, id=scan_id, user=request.user)
        scan.delete()
    return redirect('history')
URL_PATTERN = re.compile(r'(https?://[^\s]+|www\.[^\s]+)', re.IGNORECASE)
SHORTENERS = ['bit.ly', 'tinyurl', 't.co', 'goo.gl', 'cutt.ly', 'is.gd', 'rb.gy']

# (വിഭാഗം, വാക്കുകൾ, പോയിന്റ്)
MESSAGE_RULES = [
    ('അടിയന്തര സമ്മർദ്ദം',
     ['urgent', 'immediately', 'act now', 'within 24 hours', 'last chance',
      'expires today', 'expire', 'hurry'], 2),
    ('രഹസ്യ വിവരം ചോദിക്കുന്നു',
     ['otp', 'password', 'pin', 'cvv', 'card number', 'account number',
      'aadhaar', 'pan card', 'verify your account', 'kyc'], 3),
    ('സമ്മാനം / പണം വാഗ്ദാനം',
     ['you won', 'winner', 'lottery', 'prize', 'free gift', 'cashback',
      'reward', 'claim'], 2),
    ('ഭീഷണി',
     ['blocked', 'suspended', 'deactivated', 'legal action', 'penalty',
      'arrest'], 2),
]


def analyze_message(text):
    low = text.lower()
    points = 0
    reasons = []

    for title, words, weight in MESSAGE_RULES:
        found = [w for w in words
                 if re.search(r'\b' + re.escape(w) + r'\b', low)]
        if found:
            points += weight
            reasons.append(f"{title}: {', '.join(found)}")

    for link in URL_PATTERN.findall(text):
        link = link.rstrip('.,);')
        points += 1
        reasons.append(f'സന്ദേശത്തിൽ ലിങ്ക് ഉണ്ട്: {link}')
        if any(s in link.lower() for s in SHORTENERS):
            points += 1
            reasons.append('ചുരുക്കിയ ലിങ്ക് (യഥാർത്ഥ സൈറ്റ് മറച്ചിരിക്കുന്നു)')
        X = pd.DataFrame([extract_features(link)], columns=FEATURE_COLUMNS)
        if float(MODEL.predict_proba(X)[0][1]) >= 0.7:
            points += 2
            reasons.append('ഈ ലിങ്ക് URL model അപകടസാധ്യതയുള്ളതായി കണ്ടു')

    if points >= 5:
        label = 'Dangerous'
    elif points >= 2:
        label = 'Suspicious'
    else:
        label = 'Likely Safe'
    return label, points, reasons


@login_required
def scan_message(request):
    result = None
    if request.method == 'POST':
        text = request.POST.get('text', '').strip()
        if text:
            label, points, reasons = analyze_message(text)
            result = MessageScan.objects.create(
                user=request.user, text=text, result=label,
                reasons='\n'.join(reasons))
    return render(request, 'scan_message.html', {'result': result})
@login_required
def report_view(request):
    if request.method == 'POST':
        url = request.POST.get('url', '').strip()
        details = request.POST.get('details', '').strip()
        if url and details:
            ThreatReport.objects.create(
                user=request.user, url=url, details=details)
        return redirect('report')
    reports = ThreatReport.objects.filter(
        user=request.user).order_by('-created_at')
    return render(request, 'report.html', {'reports': reports})


@login_required
def feedback_view(request):
    if request.method == 'POST':
        kind = request.POST.get('kind')
        message = request.POST.get('message', '').strip()
        if message:
            if kind == 'complaint':
                Complaint.objects.create(user=request.user, message=message)
            else:
                Feedback.objects.create(user=request.user, message=message)
        return redirect('feedback')
    complaints = Complaint.objects.filter(
        user=request.user).order_by('-created_at')
    return render(request, 'feedback.html', {'complaints': complaints})


def awareness_view(request):
    items = Awareness.objects.order_by('-created_at')
    return render(request, 'awareness.html', {'items': items})
