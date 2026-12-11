from django.contrib import admin
from django.urls import path
from core import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', views.scan_url, name='scan_url'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('history/', views.history_view, name='history'),
    path('history/delete/<int:scan_id>/', views.delete_scan, name='delete_scan'),
    path('message/', views.scan_message, name='scan_message'),
    path('report/', views.report_view, name='report'),
    path('feedback/', views.feedback_view, name='feedback'),
    path('awareness/', views.awareness_view, name='awareness'),
]