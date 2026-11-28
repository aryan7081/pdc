from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import AssignmentViewSet, ExamResultViewSet, ExamViewSet, SubmissionViewSet

router = DefaultRouter()
router.register('assignments', AssignmentViewSet, basename='assignments')
router.register('submissions', SubmissionViewSet, basename='submissions')
router.register('exams', ExamViewSet, basename='exams')
router.register('exam-results', ExamResultViewSet, basename='exam-results')

urlpatterns = [
    path('', include(router.urls)),
]
