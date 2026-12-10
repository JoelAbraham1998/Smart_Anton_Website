import hmac

from django.conf import settings
from rest_framework import authentication, exceptions


class WebsiteSyncTokenAuthentication(authentication.BaseAuthentication):
    """Shared-secret authentication for the Marketing CRM integration APIs.

    Marketing CRM must send the configured WEBSITE_SYNC_API_TOKEN value in
    the "X-Website-Sync-Token" request header. No Django user/session is
    associated with these requests.
    """

    header_name = 'X-Website-Sync-Token'

    def authenticate(self, request):
        supplied_token = request.headers.get(self.header_name, '')
        expected_token = getattr(settings, 'WEBSITE_SYNC_API_TOKEN', '')

        if not expected_token or not hmac.compare_digest(supplied_token, expected_token):
            raise exceptions.AuthenticationFailed('Invalid or missing sync token.')

        return (None, None)

    def authenticate_header(self, request):
        # Presence of this method is what makes DRF respond 401 (not 403)
        # when authenticate() raises AuthenticationFailed.
        return self.header_name
