from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import ThreatReport, Feedback, Complaint

@login_required
def report_scam(request):
    submitted = False
    if request.method == 'POST':
        url = request.POST.get('url', '').strip()
        details = request.POST.get('details', '').strip()
        screenshot = request.FILES.get('screenshot')
        if url and details:
            ThreatReport.objects.create(
                user=request.user,
                url=url,
                details=details,
                screenshot=screenshot,
            )
            submitted = True
    my_reports = ThreatReport.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'reports/report.html', {
        'submitted': submitted,
        'my_reports': my_reports,
    })

@login_required
def support_view(request):
    feedback_saved = False
    complaint_saved = False

    if request.method == 'POST':
        form_type = request.POST.get('form_type')

        if form_type == 'feedback':
            msg = request.POST.get('message', '').strip()
            if msg:
                Feedback.objects.create(user=request.user, message=msg)
                feedback_saved = True

        elif form_type == 'complaint':
            subject = request.POST.get('subject', '').strip()
            msg = request.POST.get('message', '').strip()
            if subject and msg:
                Complaint.objects.create(user=request.user, subject=subject, message=msg)
                complaint_saved = True

    my_feedbacks = Feedback.objects.filter(user=request.user).order_by('-created_at')
    my_complaints = Complaint.objects.filter(user=request.user).order_by('-created_at')

    return render(request, 'reports/support.html', {
        'feedback_saved': feedback_saved,
        'complaint_saved': complaint_saved,
        'my_feedbacks': my_feedbacks,
        'my_complaints': my_complaints,
    })
