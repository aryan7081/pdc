from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from accounts.models import User
from accounts.permissions import IsAdmin, IsAdminOrReadOnly, IsAdminOrTeacher
from accounts.serializers import UserSerializer
from .models import ClassRoom, Enrollment, Subject, TimetableSlot
from .serializers import (
    ClassRoomSerializer, EnrollmentSerializer, SubjectSerializer, TimetableSlotSerializer
)


class ClassRoomViewSet(viewsets.ModelViewSet):
    queryset = ClassRoom.objects.select_related('class_teacher').all()
    serializer_class = ClassRoomSerializer
    permission_classes = [IsAdminOrReadOnly]

    @action(detail=True, methods=['get'])
    def students(self, request, pk=None):
        class_room = self.get_object()
        students = User.objects.filter(role=User.Role.STUDENT, student_profile__class_room=class_room)
        return Response(UserSerializer(students, many=True).data)


class SubjectViewSet(viewsets.ModelViewSet):
    queryset = Subject.objects.select_related('class_room').all()
    serializer_class = SubjectSerializer
    permission_classes = [IsAdminOrTeacher]

    def get_queryset(self):
        qs = super().get_queryset()
        class_id = self.request.query_params.get('class_room')
        if class_id:
            qs = qs.filter(class_room_id=class_id)
        return qs


class EnrollmentViewSet(viewsets.ModelViewSet):
    queryset = Enrollment.objects.select_related('student', 'class_room').all()
    serializer_class = EnrollmentSerializer
    permission_classes = [IsAdmin]


class TimetableSlotViewSet(viewsets.ModelViewSet):
    queryset = TimetableSlot.objects.select_related('class_room', 'subject', 'teacher').all()
    serializer_class = TimetableSlotSerializer
    permission_classes = [IsAdminOrReadOnly]

    def get_queryset(self):
        qs = super().get_queryset()
        user = self.request.user
        class_id = self.request.query_params.get('class_room')
        if class_id:
            qs = qs.filter(class_room_id=class_id)
        elif user.role == User.Role.STUDENT and hasattr(user, 'student_profile'):
            if user.student_profile.class_room_id:
                qs = qs.filter(class_room_id=user.student_profile.class_room_id)
        elif user.role == User.Role.TEACHER:
            qs = qs.filter(teacher=user)
        elif user.role == User.Role.PARENT:
            child_classes = user.child_users.values_list('student_profile__class_room_id', flat=True)
            qs = qs.filter(class_room_id__in=child_classes)
        return qs


class StudentListViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = UserSerializer
    permission_classes = [IsAdminOrTeacher]

    def get_queryset(self):
        qs = User.objects.filter(role=User.Role.STUDENT).select_related('student_profile', 'student_profile__class_room')
        user = self.request.user
        if user.role == User.Role.TEACHER and hasattr(user, 'teacher_profile'):
            class_ids = user.teacher_profile.classes.values_list('id', flat=True)
            qs = qs.filter(student_profile__class_room_id__in=class_ids)
        class_id = self.request.query_params.get('class_room')
        if class_id:
            qs = qs.filter(student_profile__class_room_id=class_id)
        search = self.request.query_params.get('search')
        if search:
            qs = qs.filter(first_name__icontains=search) | qs.filter(username__icontains=search) | qs.filter(
                student_profile__admission_no__icontains=search
            )
        return qs.distinct()


class TeacherListViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        return User.objects.filter(role=User.Role.TEACHER).select_related('teacher_profile')


class ParentListViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = UserSerializer
    permission_classes = [IsAdmin]

    def get_queryset(self):
        return User.objects.filter(role=User.Role.PARENT).select_related('parent_profile')
