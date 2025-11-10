import uuid

from django.db import models


class User(models.Model):
    CHANNEL_TYPES = (("telegram", "Telegram"),)

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    telegram_id = models.BigIntegerField(db_index=True, unique=True)
    full_name = models.CharField(max_length=255, blank=True)
    username = models.CharField(max_length=32, blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)


class Channel(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="dialogs")
    channel_type = models.CharField(max_length=20, choices=User.CHANNEL_TYPES)
    external_thread_id = models.CharField(max_length=500, db_index=True)

    status = models.CharField(
        max_length=20,
        choices=[("open", "Open"), ("closed", "Closed"), ("pending", "Pending")],
        default="open",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = [("channel_type", "external_thread_id")]
        indexes = [
            models.Index(fields=["user", "status"]),
            models.Index(fields=["channel_type", "external_thread_id"]),
        ]


class Message(models.Model):
    id = models.AutoField(primary_key=True, editable=False)
    channel = models.ForeignKey(
        Channel, on_delete=models.CASCADE, related_name="messages"
    )
    reply_to = models.ForeignKey(
        "self", on_delete=models.SET_NULL, null=True, blank=True
    )

    external_message_id = models.CharField(max_length=500, db_index=True)
    direction = models.CharField(
        max_length=10, choices=[("in", "Incoming"), ("out", "Outgoing")]
    )
    content_type = models.CharField(max_length=50, default="text")
    body = models.TextField(blank=True)

    raw_data = models.JSONField(default=dict, blank=True)

    is_processed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["channel", "created_at"]),
            models.Index(fields=["is_processed"]),
        ]
        ordering = ["created_at"]
