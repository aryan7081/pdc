from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    AttendanceRecordViewSet, AttendanceSessionViewSet,
    HeatmapView, ManualMarkView, MarkQRView
)

router = DefaultRouter()
router.register('sessions', AttendanceSessionViewSet, basename='attendance-sessions')
router.register('records', AttendanceRecordViewSet, basename='attendance-records')

urlpatterns = [
    path('mark-qr/', MarkQRView.as_view(), name='mark-qr'),
    path('mark-manual/', ManualMarkView.as_view(), name='mark-manual'),
    path('heatmap/', HeatmapView.as_view(), name='heatmap'),
    path('', include(router.urls)),
]
