from rest_framework import serializers

from .models import ContactMessage


class ContactMessageSyncSerializer(serializers.ModelSerializer):
    """Read-only representation of a ContactMessage for Marketing CRM sync."""

    class Meta:
        model = ContactMessage
        fields = [
            'id',
            'name',
            'company_name',
            'email',
            'phone',
            'message',
            'created_at',
            'sync_status',
        ]
        read_only_fields = fields
