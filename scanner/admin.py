from django.contrib import admin
from .models import URLScan, MessageScan
admin.site.register(URLScan)
admin.site.register(MessageScan)