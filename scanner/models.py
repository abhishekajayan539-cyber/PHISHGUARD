from django.db import models
from django.contrib.auth.models import User

class URLScan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    url = models.URLField(max_length=2000)
    category = models.CharField(max_length=20)
    score = models.PositiveSmallIntegerField()
    reasons = models.TextField(blank=True)
    model_version = models.CharField(max_length=30, default='v1')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

class MessageScan(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    text = models.TextField()
    category = models.CharField(max_length=20)
    score = models.PositiveSmallIntegerField()
    reasons = models.TextField(blank=True)
    model_version = models.CharField(max_length=30, default='v1')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']