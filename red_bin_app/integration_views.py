from django.utils import timezone
from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .integration_authentication import WebsiteSyncTokenAuthentication
from .integration_serializers import ContactMessageSyncSerializer
from .models import ContactMessage


class PendingContactsView(APIView):
    """GET /api/integrations/pending-contacts/

    Returns all ContactMessages awaiting synchronization, oldest first.
    Only sync_status=Pending records are ever returned here.
    """

    authentication_classes = [WebsiteSyncTokenAuthentication]
    permission_classes = [AllowAny]

    def get(self, request):
        contacts = ContactMessage.objects.filter(
            sync_status=ContactMessage.SyncStatus.PENDING
        ).order_by('created_at')
        serializer = ContactMessageSyncSerializer(contacts, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class MarkSyncedView(APIView):
    """POST /api/integrations/mark-synced/

    Body: {"contact_ids": [1, 2, 3]}
    Marks the given contacts as Synced, stamps synced_at, clears sync_error.
    """

    authentication_classes = [WebsiteSyncTokenAuthentication]
    permission_classes = [AllowAny]

    def post(self, request):
        contact_ids = request.data.get('contact_ids')

        if not isinstance(contact_ids, list) or not contact_ids or not all(
            isinstance(contact_id, int) for contact_id in contact_ids
        ):
            return Response(
                {'detail': 'contact_ids must be a non-empty list of integers.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        updated_count = ContactMessage.objects.filter(id__in=contact_ids).update(
            sync_status=ContactMessage.SyncStatus.SYNCED,
            synced_at=timezone.now(),
            sync_error=None,
        )

        return Response({'updated': updated_count}, status=status.HTTP_200_OK)


class MarkFailedView(APIView):
    """POST /api/integrations/mark-failed/

    Body: {"contact_id": 15, "error": "reason"}
    Marks the given contact as Failed and records the sync error.
    """

    authentication_classes = [WebsiteSyncTokenAuthentication]
    permission_classes = [AllowAny]

    def post(self, request):
        contact_id = request.data.get('contact_id')
        error = request.data.get('error')

        if not isinstance(contact_id, int) or not error or not isinstance(error, str):
            return Response(
                {'detail': 'contact_id (integer) and error (string) are required.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        updated_count = ContactMessage.objects.filter(id=contact_id).update(
            sync_status=ContactMessage.SyncStatus.FAILED,
            last_sync_attempt=timezone.now(),
            sync_error=error,
        )

        if not updated_count:
            return Response(
                {'detail': 'No ContactMessage found with that contact_id.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response({'updated': updated_count}, status=status.HTTP_200_OK)
