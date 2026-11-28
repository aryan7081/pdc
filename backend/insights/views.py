from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsAdminOrTeacher
from .services import at_risk_students, dashboard_stats, student_risk_profile


class DashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        return Response(dashboard_stats(request.user))


class AtRiskView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        qs = User.objects.filter(role=User.Role.STUDENT).select_related(
            'student_profile', 'student_profile__class_room'
        )
        if user.role == User.Role.TEACHER and hasattr(user, 'teacher_profile'):
            class_ids = user.teacher_profile.classes.values_list('id', flat=True)
            qs = qs.filter(student_profile__class_room_id__in=class_ids)
        elif user.role == User.Role.PARENT:
            qs = qs.filter(id__in=user.child_users.values_list('id', flat=True))
        elif user.role == User.Role.STUDENT:
            return Response([student_risk_profile(user)])
        elif user.role not in (User.Role.ADMIN, User.Role.TEACHER):
            return Response({'detail': 'Forbidden'}, status=403)

        limit = int(request.query_params.get('limit', 20))
        return Response(at_risk_students(qs, limit=limit))
