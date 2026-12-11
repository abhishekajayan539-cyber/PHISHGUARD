from django.shortcuts import render, redirect
from .models import URLScan, MessageScan
from .services import analyze_url, analyze_message


def home(request):
    return render(request, 'scanner/home.html')


def scan_url(request):
    if request.method != 'POST':
        return redirect('home')
    url = request.POST.get('url', '').strip()
    result = analyze_url(url)
    if request.user.is_authenticated:
        URLScan.objects.create(
            user=request.user, url=url, category=result['category'],
            score=result['score'], reasons='\n'.join(result['reasons']),
            model_version='url-v1')
    return render(request, 'scanner/home.html', {'result': result})


def scan_message(request):
    if request.method != 'POST':
        return redirect('home')
    text = request.POST.get('message', '').strip()
    result = analyze_message(text)
    if request.user.is_authenticated:
        MessageScan.objects.create(
            user=request.user, text=text, category=result['category'],
            score=result['score'], reasons='\n'.join(result['reasons']),
            model_version='msg-v1')
    return render(request, 'scanner/home.html', {'result': result})

from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import URLScan, MessageScan

@login_required
def scan_history(request):
    url_scans = URLScan.objects.filter(user=request.user)
    msg_scans = MessageScan.objects.filter(user=request.user)
    return render(request, 'scanner/history.html', {
        'url_scans': url_scans,
        'msg_scans': msg_scans,
    })

@login_required
def delete_url_scan(request, pk):
    scan = get_object_or_404(URLScan, pk=pk, user=request.user)
    if request.method == 'POST':
        scan.delete()
    return redirect('scan_history')

@login_required
def delete_msg_scan(request, pk):
    scan = get_object_or_404(MessageScan, pk=pk, user=request.user)
    if request.method == 'POST':
        scan.delete()
    return redirect('scan_history')
