"""InsightAI — rule-based academic risk engine."""
from datetime import timedelta
from decimal import Decimal

from django.db.models import Avg, Count, Q
from django.utils import timezone

from accounts.models import User
from assessments.models import ExamResult, Submission
from attendance.models import AttendanceRecord
from fees.models import FeeInvoice


def student_risk_profile(student, days=30):
    since = timezone.now() - timedelta(days=days)
    records = AttendanceRecord.objects.filter(student=student, marked_at__gte=since)
    total = records.count()
    present = records.filter(status__in=['PRESENT', 'LATE']).count()
    attendance_rate = (present / total * 100) if total else 100.0

    exam_avg = ExamResult.objects.filter(student=student).aggregate(a=Avg('score'))['a']
    exam_results = ExamResult.objects.filter(student=student).select_related('exam')
    grade_pcts = []
    for er in exam_results:
        if er.exam.max_score:
            grade_pcts.append(float(er.score) / float(er.exam.max_score) * 100)
    avg_grade = sum(grade_pcts) / len(grade_pcts) if grade_pcts else (float(exam_avg) if exam_avg else 75.0)

    overdue = FeeInvoice.objects.filter(
        student=student, status__in=['OVERDUE', 'PARTIAL', 'PENDING']
    ).filter(due_date__lt=timezone.localdate())
    fee_flag = 1.0 if overdue.exists() else 0.0
    fee_overdue_amount = float(sum(i.remaining for i in overdue))

    attendance_deficit = max(0, 85 - attendance_rate) / 85  # target 85%
    grade_deficit = max(0, 70 - avg_grade) / 70  # target 70%
    risk_score = round(
        (attendance_deficit * 0.45 + grade_deficit * 0.40 + fee_flag * 0.15) * 100,
        1
    )

    reasons = []
    if attendance_rate < 85:
        reasons.append(f'Attendance at {attendance_rate:.0f}% (below 85% target)')
    if avg_grade < 70:
        reasons.append(f'Average grade {avg_grade:.0f}% (below 70% target)')
    if fee_flag:
        reasons.append(f'Overdue fees ₹{fee_overdue_amount:.0f}')
    if not reasons:
        reasons.append('Within healthy thresholds')

    return {
        'student_id': student.id,
        'student_name': student.get_full_name() or student.username,
        'admission_no': getattr(getattr(student, 'student_profile', None), 'admission_no', ''),
        'class_room': str(getattr(getattr(student, 'student_profile', None), 'class_room', '') or ''),
        'attendance_rate': round(attendance_rate, 1),
        'avg_grade': round(avg_grade, 1),
        'fee_overdue': bool(fee_flag),
        'fee_overdue_amount': fee_overdue_amount,
        'risk_score': risk_score,
        'risk_level': 'HIGH' if risk_score >= 50 else 'MEDIUM' if risk_score >= 25 else 'LOW',
        'reasons': reasons,
    }


def at_risk_students(queryset=None, limit=20):
    students = queryset or User.objects.filter(role=User.Role.STUDENT).select_related(
        'student_profile', 'student_profile__class_room'
    )
    profiles = [student_risk_profile(s) for s in students]
    profiles.sort(key=lambda p: p['risk_score'], reverse=True)
    return [p for p in profiles if p['risk_score'] > 0][:limit]


def dashboard_stats(user):
    from academics.models import ClassRoom
    from attendance.models import AttendanceSession
    from communications.models import Announcement
    from fees.models import FeeInvoice

    base = {
        'role': user.role,
        'announcements': Announcement.objects.count(),
    }

    if user.role == User.Role.ADMIN:
        invoices = FeeInvoice.objects.all()
        collected = sum(float(i.amount_paid) for i in invoices)
        billed = sum(float(i.amount) for i in invoices)
        today_sessions = AttendanceSession.objects.filter(date=timezone.localdate())
        present = AttendanceRecord.objects.filter(
            session__in=today_sessions, status__in=['PRESENT', 'LATE']
        ).count()
        total_marks = AttendanceRecord.objects.filter(session__in=today_sessions).count()
        return {
            **base,
            'students': User.objects.filter(role=User.Role.STUDENT).count(),
            'teachers': User.objects.filter(role=User.Role.TEACHER).count(),
            'classes': ClassRoom.objects.count(),
            'fee_collected': collected,
            'fee_billed': billed,
            'fee_collection_rate': round(collected / billed * 100, 1) if billed else 0,
            'today_attendance_rate': round(present / total_marks * 100, 1) if total_marks else 0,
            'at_risk_count': len(at_risk_students(limit=100)),
            'overdue_invoices': FeeInvoice.objects.filter(status='OVERDUE').count(),
        }

    if user.role == User.Role.TEACHER:
        class_ids = []
        if hasattr(user, 'teacher_profile'):
            class_ids = list(user.teacher_profile.classes.values_list('id', flat=True))
        students = User.objects.filter(
            role=User.Role.STUDENT, student_profile__class_room_id__in=class_ids
        )
        return {
            **base,
            'my_classes': len(class_ids),
            'my_students': students.count(),
            'sessions_today': AttendanceSession.objects.filter(teacher=user, date=timezone.localdate()).count(),
            'at_risk_count': len(at_risk_students(students, limit=50)),
            'pending_submissions': Submission.objects.filter(
                assignment__teacher=user, status='SUBMITTED'
            ).count(),
        }

    if user.role == User.Role.STUDENT:
        profile = student_risk_profile(user)
        return {
            **base,
            **profile,
            'upcoming_assignments': Submission.objects.filter(student=user).count(),
            'open_fees': FeeInvoice.objects.filter(
                student=user
            ).exclude(status='PAID').count(),
        }

    if user.role == User.Role.PARENT:
        children = list(user.child_users)
        child_profiles = [student_risk_profile(c) for c in children]
        return {
            **base,
            'children_count': len(children),
            'children': child_profiles,
            'open_fees': FeeInvoice.objects.filter(
                student__in=children
            ).exclude(status='PAID').count(),
            'at_risk_count': sum(1 for c in child_profiles if c['risk_score'] >= 25),
        }

    return base
