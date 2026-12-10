from django.urls import path

from . import integration_views

app_name = 'integrations'

urlpatterns = [
    path('pending-contacts/', integration_views.PendingContactsView.as_view(), name='pending-contacts'),
    path('mark-synced/', integration_views.MarkSyncedView.as_view(), name='mark-synced'),
    path('mark-failed/', integration_views.MarkFailedView.as_view(), name='mark-failed'),
]
