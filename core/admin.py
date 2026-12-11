from django.contrib import admin
from .models import *

admin.site.register(URLScan)
admin.site.register(MessageScan)
admin.site.register(ThreatReport)
admin.site.register(Feedback)
admin.site.register(Complaint)
admin.site.register(Awareness)
admin.site.site_header = "PHISHGUARD Administration"
admin.site.site_title = "PHISHGUARD Admin"
admin.site.index_title = "Admin Dashboard"