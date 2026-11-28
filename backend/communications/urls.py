from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AnnouncementViewSet, MessageThreadViewSet, MessageViewSet

router = DefaultRouter()
router.register('announcements', AnnouncementViewSet, basename='announcements')
router.register('threads', MessageThreadViewSet, basename='threads')
router.register('messages', MessageViewSet, basename='messages')

urlpatterns = [
    path('', include(router.urls)),
]
