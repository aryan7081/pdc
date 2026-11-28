from calendar import monthrange
from collections import defaultdict
from datetime import date, datetime

from django.db.models import Count, Q
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsAdminOrTeacher, IsStudent
from .models import AttendanceRecord, AttendanceSession
from .serializers import (
    AttendanceRecordSerializer, AttendanceSessionSerializer,
    ManualMarkSerializer, MarkQRSerializer
)


class AttendanceSessionViewSet(viewsets.ModelViewSet):
    serializer_class = AttendanceSessionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = AttendanceSession.objects.select_related(
            'class_room', 'teacher', 'subject'
        ).prefetch_related('records__student__student_profile')
        user = self.request.user
        if user.role == User.Role.TEACHER:
            qs = qs.filter(teacher=user)
        elif user.role == User.Role.STUDENT and hasattr(user, 'student_profile'):
            qs = qs.filter(class_room_id=user.student_profile.class_room_id)
        elif user.role == User.Role.PARENT:
            class_ids = user.child_users.values_list('student_profile__class_room_id', flat=True)
            qs = qs.filter(class_room_id__in=class_ids)
        class_id = self.request.query_params.get('class_room')
        if class_id:
            qs = qs.filter(class_room_id=class_id)
        return qs

    def get_permissions(self):
        if self.action in ('create', 'update', 'partial_update', 'destroy'):
            return [IsAdminOrTeacher()]
        return super().get_permissions()

    @action(detail=True, methods=['get'])
    def qr(self, request, pk=None):
        session = self.get_object()
        return Response({
            'token': str(session.token),
            'qr_payload': session.qr_payload,
            'expires_at': session.expires_at,
            'is_active': session.is_active and session.expires_at > timezone.now(),
            'class_room': session.class_room.display_name,
            'date': session.date,
        })


class AttendanceRecordViewSet(viewsets.ModelViewSet):
    serializer_class = AttendanceRecordSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        qs = AttendanceRecord.objects.select_related('student', 'student__student_profile', 'session')
        user = self.request.user
        if user.role == User.Role.STUDENT:
            qs = qs.filter(student=user)
        elif user.role == User.Role.PARENT:
            qs = qs.filter(student__in=user.child_users)
        elif user.role == User.Role.TEACHER:
            qs = qs.filter(session__teacher=user)
        student_id = self.request.query_params.get('student')
        if student_id:
            qs = qs.filter(student_id=student_id)
        class_id = self.request.query_params.get('class_room')
        if class_id:
            qs = qs.filter(session__class_room_id=class_id)
        date_str = self.request.query_params.get('date')
        if date_str:
            qs = qs.filter(session__date=date_str)
        return qs


class MarkQRView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = MarkQRSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            session = AttendanceSession.objects.get(token=data['token'])
        except AttendanceSession.DoesNotExist:
            return Response({'detail': 'Invalid QR session.'}, status=status.HTTP_404_NOT_FOUND)

        if not session.is_active or session.expires_at < timezone.now():
            return Response({'detail': 'Session expired or inactive.'}, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        if user.role == User.Role.STUDENT:
            student = user
        elif user.role in (User.Role.TEACHER, User.Role.ADMIN):
            sid = data.get('student_id')
            if not sid:
                return Response({'detail': 'student_id required.'}, status=status.HTTP_400_BAD_REQUEST)
            try:
                student = User.objects.get(id=sid, role=User.Role.STUDENT)
            except User.DoesNotExist:
                return Response({'detail': 'Student not found.'}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({'detail': 'Not allowed.'}, status=status.HTTP_403_FORBIDDEN)

        if hasattr(student, 'student_profile') and student.student_profile.class_room_id != session.class_room_id:
            return Response({'detail': 'Student not in this class.'}, status=status.HTTP_400_BAD_REQUEST)

        record, created = AttendanceRecord.objects.update_or_create(
            session=session,
            student=student,
            defaults={'status': data['status'], 'method': AttendanceRecord.Method.QR},
        )
        return Response(
            AttendanceRecordSerializer(record).data,
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK
        )


class ManualMarkView(APIView):
    permission_classes = [IsAdminOrTeacher]

    def post(self, request):
        serializer = ManualMarkSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        try:
            session = AttendanceSession.objects.get(id=data['session_id'])
        except AttendanceSession.DoesNotExist:
            return Response({'detail': 'Session not found.'}, status=status.HTTP_404_NOT_FOUND)

        results = []
        for item in data['records']:
            student_id = int(item.get('student_id') or item.get('student'))
            status_val = item.get('status', AttendanceRecord.Status.PRESENT)
            record, _ = AttendanceRecord.objects.update_or_create(
                session=session,
                student_id=student_id,
                defaults={'status': status_val, 'method': AttendanceRecord.Method.MANUAL},
            )
            results.append(AttendanceRecordSerializer(record).data)
        return Response(results)


class HeatmapView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        class_id = request.query_params.get('class_id')
        month = request.query_params.get('month')  # YYYY-MM
        if not month:
            today = timezone.localdate()
            month = f'{today.year}-{today.month:02d}'
        year, mon = map(int, month.split('-'))
        start = date(year, mon, 1)
        end = date(year, mon, monthrange(year, mon)[1])

        records = AttendanceRecord.objects.filter(session__date__gte=start, session__date__lte=end)
        if class_id:
            records = records.filter(session__class_room_id=class_id)
        user = request.user
        if user.role == User.Role.STUDENT:
            records = records.filter(student=user)
        elif user.role == User.Role.PARENT:
            records = records.filter(student__in=user.child_users)

        by_day = defaultdict(lambda: {'present': 0, 'total': 0})
        for r in records.select_related('session'):
            key = r.session.date.isoformat()
            by_day[key]['total'] += 1
            if r.status in ('PRESENT', 'LATE'):
                by_day[key]['present'] += 1

        heatmap = []
        for day, stats in sorted(by_day.items()):
            rate = round(100 * stats['present'] / stats['total'], 1) if stats['total'] else 0
            heatmap.append({'date': day, 'rate': rate, **stats})
        return Response({'month': month, 'days': heatmap})
