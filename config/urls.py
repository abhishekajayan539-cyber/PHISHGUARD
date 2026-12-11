from django.contrib import admin
from django.urls import path
from scanner import views as scanner_views
from scanner import auth_views
from reports import views as reports_views
from awareness import views as awareness_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', scanner_views.home, name='home'),
    path('scan/url/', scanner_views.scan_url, name='scan_url'),
    path('scan/message/', scanner_views.scan_message, name='scan_message'),
    path('history/', scanner_views.scan_history, name='scan_history'),
    path('history/url/<int:pk>/delete/', scanner_views.delete_url_scan, name='delete_url_scan'),
    path('history/msg/<int:pk>/delete/', scanner_views.delete_msg_scan, name='delete_msg_scan'),
    path('report/', reports_views.report_scam, name='report_scam'),
    path('support/', reports_views.support_view, name='support'),
    path('awareness/', awareness_views.awareness_home, name='awareness'),
    path('login/', auth_views.login_view, name='login'),
    path('register/', auth_views.register_view, name='register'),
    path('logout/', auth_views.logout_view, name='logout'),
]
