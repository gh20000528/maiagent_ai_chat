from django.db import models
from django.conf import settings

# Create your models here.

class Conversation(models.Model):
    class Status(models.TextChoices):
        PEDNING = 'pending', 'Pending'
        PROCESSING = 'processing', 'Processing'
        COMPLETED = 'completed', 'Completed'
        FAILED = 'failed', 'Failed'

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete = models.CASCADE,
        related_name = 'conversations',
    )
    status = models.CharField(
        max_length = 20,
        choices = Status.choices,
        default = Status.PEDNING,
    )
    error_message = models.TextField(blank=True, default='')
    create_at = models.DateTimeField(auto_now_add=True)
    update_at = models.DateTimeField(auto_now=True)

class Message(models.Model):
    class Role(models.TextChoices):
        USER = 'user', 'User'
        ASSISTANT = 'assistant', 'Assistant'

    conversation = models.ForeignKey(
        Conversation,
        on_delete = models.CASCADE,
        related_name = 'messages',
    )
    role = models.CharField(max_length=20, choices=Role.choices)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

