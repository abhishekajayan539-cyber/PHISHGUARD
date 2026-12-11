from django.contrib import admin
from .models import ThreatReport, Feedback, Complaint

@admin.register(ThreatReport)
class ThreatReportAdmin(admin.ModelAdmin):
    list_display = ('url', 'user', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('url', 'user__username', 'details')
    list_editable = ('status',)

@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ('user', 'message', 'created_at')
    search_fields = ('user__username', 'message')
    readonly_fields = ('user', 'message', 'created_at')

@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('subject', 'user', 'has_reply', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('subject', 'message', 'admin_reply', 'user__username')
    readonly_fields = ('user', 'subject', 'message', 'created_at')
    fields = ('user', 'subject', 'message', 'admin_reply', 'created_at')

    @admin.display(boolean=True, description='Replied')
    def has_reply(self, obj):
        return bool(obj.admin_reply and obj.admin_reply.strip())
