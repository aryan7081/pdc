from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import (
    ClassRoomViewSet, EnrollmentViewSet, ParentListViewSet, StudentListViewSet,
    SubjectViewSet, TeacherListViewSet, TimetableSlotViewSet
)

router = DefaultRouter()
router.register('classes', ClassRoomViewSet, basename='classes')
router.register('subjects', SubjectViewSet, basename='subjects')
router.register('enrollments', EnrollmentViewSet, basename='enrollments')
router.register('timetable', TimetableSlotViewSet, basename='timetable')
router.register('students', StudentListViewSet, basename='students')
router.register('teachers', TeacherListViewSet, basename='teachers')
router.register('parents', ParentListViewSet, basename='parents')

urlpatterns = [
    path('', include(router.urls)),
]
