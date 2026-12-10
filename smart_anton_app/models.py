from django.db import models

class ContactMessage(models.Model):
    class SyncStatus(models.TextChoices):
        PENDING = 'pending', 'Pending'
        SYNCED = 'synced', 'Synced'
        FAILED = 'failed', 'Failed'

    name = models.CharField(max_length=100)
    company_name = models.CharField(max_length=200, blank=True, null=True)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)  # NEW FIELD
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    # Synchronization tracking for the Marketing CRM integration.
    sync_status = models.CharField(
        max_length=10,
        choices=SyncStatus.choices,
        default=SyncStatus.PENDING,
    )
    synced_at = models.DateTimeField(null=True, blank=True)
    last_sync_attempt = models.DateTimeField(null=True, blank=True)
    sync_error = models.TextField(null=True, blank=True)

    def __str__(self):
        return f"{self.name}"

