from django.contrib import admin
from .models import *

admin.site.register(URLScan)
admin.site.register(MessageScan)
admin.site.register(ThreatReport)
admin.site.register(Feedback)
admin.site.register(Complaint)
admin.site.register(Awareness)
