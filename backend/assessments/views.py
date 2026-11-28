from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated

from accounts.models import User
from accounts.permissions import IsAdminOrTeacher
from .models import Assignment, Exam, ExamResult, Submission
from .serializers import (
    AssignmentSerializer, ExamResultSerializer, ExamSerializer, SubmissionSerializer
)


class AssignmentViewSet(viewsets.ModelViewSet):
    serializer_class = AssignmentSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Assignment.objects.select_related('subject', 'class_room', 'teacher')
        user = self.request.user
        if user.role == User.Role.TEACHER:
            qs = qs.filter(teacher=user)
        elif user.role == User.Role.STUDENT and hasattr(user, 'student_profile'):
            qs = qs.filter(class_room_id=user.student_profile.class_room_id)
        elif user.role == User.Role.PARENT:
            class_ids = user.child_users.values_list('student_profile__class_room_id', flat=True)
            qs = qs.filter(class_room_id__in=class_ids)
        return qs

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            return [IsAdminOrTeacher()]
        return super().get_permissions()


class SubmissionViewSet(viewsets.ModelViewSet):
    serializer_class = SubmissionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Submission.objects.select_related('assignment', 'student')
        user = self.request.user
        if user.role == User.Role.STUDENT:
            qs = qs.filter(student=user)
        elif user.role == User.Role.TEACHER:
            qs = qs.filter(assignment__teacher=user)
        elif user.role == User.Role.PARENT:
            qs = qs.filter(student__in=user.child_users)
        assignment_id = self.request.query_params.get('assignment')
        if assignment_id:
            qs = qs.filter(assignment_id=assignment_id)
        return qs

    def perform_create(self, serializer):
        user = self.request.user
        if user.role == User.Role.STUDENT:
            serializer.save(student=user)
        else:
            serializer.save()


class ExamViewSet(viewsets.ModelViewSet):
    serializer_class = ExamSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = Exam.objects.select_related('subject', 'class_room')
        user = self.request.user
        if user.role == User.Role.STUDENT and hasattr(user, 'student_profile'):
            qs = qs.filter(class_room_id=user.student_profile.class_room_id)
        elif user.role == User.Role.PARENT:
            class_ids = user.child_users.values_list('student_profile__class_room_id', flat=True)
            qs = qs.filter(class_room_id__in=class_ids)
        return qs

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            return [IsAdminOrTeacher()]
        return super().get_permissions()


class ExamResultViewSet(viewsets.ModelViewSet):
    serializer_class = ExamResultSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = ExamResult.objects.select_related('exam', 'student')
        user = self.request.user
        if user.role == User.Role.STUDENT:
            qs = qs.filter(student=user)
        elif user.role == User.Role.PARENT:
            qs = qs.filter(student__in=user.child_users)
        elif user.role == User.Role.TEACHER:
            qs = qs.filter(exam__class_room__teachers__user=user)
        return qs.distinct()

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            return [IsAdminOrTeacher()]
        return super().get_permissions()
