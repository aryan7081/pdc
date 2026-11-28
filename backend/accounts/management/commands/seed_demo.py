from datetime import date, datetime, time, timedelta
from decimal import Decimal
import random

from django.core.management.base import BaseCommand
from django.utils import timezone

from accounts.models import ParentProfile, StudentProfile, TeacherProfile, User
from academics.models import ClassRoom, Enrollment, Subject, TimetableSlot
from assessments.models import Assignment, Exam, ExamResult, Submission
from attendance.models import AttendanceRecord, AttendanceSession
from communications.models import Announcement, Message, MessageThread
from fees.models import FeeCategory, FeeInvoice, Payment


class Command(BaseCommand):
    help = 'Seed EduNexus demo data'

    def handle(self, *args, **options):
        self.stdout.write('Seeding EduNexus demo data...')

        admin, _ = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@edunexus.school',
                'first_name': 'Aryan',
                'last_name': 'Admin',
                'role': User.Role.ADMIN,
                'is_staff': True,
                'is_superuser': True,
            },
        )
        admin.set_password('admin123')
        admin.role = User.Role.ADMIN
        admin.is_staff = True
        admin.is_superuser = True
        admin.save()

        teacher, _ = User.objects.get_or_create(
            username='teacher1',
            defaults={
                'email': 'teacher1@edunexus.school',
                'first_name': 'Priya',
                'last_name': 'Sharma',
                'role': User.Role.TEACHER,
                'phone': '9876543210',
            },
        )
        teacher.set_password('demo1234')
        teacher.role = User.Role.TEACHER
        teacher.save()

        parent, _ = User.objects.get_or_create(
            username='parent1',
            defaults={
                'email': 'parent1@edunexus.school',
                'first_name': 'Ravi',
                'last_name': 'Kumar',
                'role': User.Role.PARENT,
                'phone': '9876501234',
            },
        )
        parent.set_password('demo1234')
        parent.role = User.Role.PARENT
        parent.save()
        ParentProfile.objects.get_or_create(
            user=parent,
            defaults={'occupation': 'Software Engineer', 'address': '12 MG Road, Bengaluru'},
        )

        classroom, _ = ClassRoom.objects.get_or_create(
            name='10',
            section='A',
            academic_year='2025-26',
            defaults={'class_teacher': teacher},
        )
        classroom.class_teacher = teacher
        classroom.save()

        tprofile, _ = TeacherProfile.objects.get_or_create(
            user=teacher, defaults={'employee_id': 'TCH-1001'}
        )
        tprofile.classes.add(classroom)

        subjects = {}
        for name, code in [
            ('Mathematics', 'MATH10'),
            ('Physics', 'PHY10'),
            ('English', 'ENG10'),
            ('Chemistry', 'CHEM10'),
            ('Computer Science', 'CS10'),
        ]:
            sub, _ = Subject.objects.get_or_create(
                code=code, class_room=classroom, defaults={'name': name}
            )
            subjects[code] = sub
            tprofile.subjects.add(sub)

        students = []
        student_names = [
            ('Aarav', 'Mehta'), ('Ananya', 'Singh'), ('Kabir', 'Patel'),
            ('Diya', 'Nair'), ('Vihaan', 'Reddy'),
        ]
        for i, (fn, ln) in enumerate(student_names, start=1):
            u, created = User.objects.get_or_create(
                username=f'student{i}',
                defaults={
                    'email': f'student{i}@edunexus.school',
                    'first_name': fn,
                    'last_name': ln,
                    'role': User.Role.STUDENT,
                },
            )
            u.set_password('demo1234')
            u.role = User.Role.STUDENT
            u.save()
            sp, _ = StudentProfile.objects.get_or_create(
                user=u,
                defaults={
                    'admission_no': f'ADM-2025-{i:03d}',
                    'class_room': classroom,
                    'parent': parent if i == 1 else None,
                    'date_of_birth': date(2009, i, 10 + i),
                    'blood_group': random.choice(['A+', 'B+', 'O+', 'AB+']),
                },
            )
            sp.class_room = classroom
            if i == 1:
                sp.parent = parent
            sp.save()
            Enrollment.objects.get_or_create(student=u, class_room=classroom)
            students.append(u)

        # Timetable Mon–Fri
        slots = [
            (0, subjects['MATH10'], time(9, 0), time(9, 45), 'R201'),
            (0, subjects['PHY10'], time(10, 0), time(10, 45), 'Lab1'),
            (1, subjects['ENG10'], time(9, 0), time(9, 45), 'R201'),
            (1, subjects['CS10'], time(11, 0), time(11, 45), 'Lab2'),
            (2, subjects['CHEM10'], time(9, 0), time(9, 45), 'Lab3'),
            (2, subjects['MATH10'], time(10, 0), time(10, 45), 'R201'),
            (3, subjects['PHY10'], time(9, 0), time(9, 45), 'Lab1'),
            (3, subjects['ENG10'], time(10, 0), time(10, 45), 'R201'),
            (4, subjects['CS10'], time(9, 0), time(9, 45), 'Lab2'),
            (4, subjects['MATH10'], time(11, 0), time(11, 45), 'R201'),
        ]
        for day, sub, start, end, room in slots:
            TimetableSlot.objects.get_or_create(
                class_room=classroom, subject=sub, day_of_week=day, start_time=start,
                defaults={'teacher': teacher, 'end_time': end, 'room': room},
            )

        # Attendance sessions + records (last 14 days)
        today = timezone.localdate()
        for d in range(14):
            day = today - timedelta(days=d)
            if day.weekday() >= 5:
                continue
            session, _ = AttendanceSession.objects.get_or_create(
                class_room=classroom,
                teacher=teacher,
                date=day,
                period='Period 1',
                defaults={
                    'subject': subjects['MATH10'],
                    'expires_at': timezone.now() + timedelta(minutes=30),
                    'is_active': d == 0,
                },
            )
            for idx, stu in enumerate(students):
                # Make student5 chronically absent for InsightAI
                if stu.username == 'student5' and d % 2 == 0:
                    status = AttendanceRecord.Status.ABSENT
                elif stu.username == 'student3' and d % 4 == 0:
                    status = AttendanceRecord.Status.LATE
                else:
                    status = AttendanceRecord.Status.PRESENT if random.random() > 0.08 else AttendanceRecord.Status.ABSENT
                AttendanceRecord.objects.update_or_create(
                    session=session, student=stu,
                    defaults={'status': status, 'method': AttendanceRecord.Method.MANUAL},
                )

        # Active QR session for today
        active, _ = AttendanceSession.objects.get_or_create(
            class_room=classroom, teacher=teacher, date=today, period='Pulse Live',
            defaults={
                'subject': subjects['PHY10'],
                'is_active': True,
                'expires_at': timezone.now() + timedelta(hours=2),
            },
        )
        active.is_active = True
        active.expires_at = timezone.now() + timedelta(hours=2)
        active.save()

        # Fees
        tuition, _ = FeeCategory.objects.get_or_create(
            name='Tuition', defaults={'description': 'Term tuition fee'}
        )
        transport, _ = FeeCategory.objects.get_or_create(
            name='Transport', defaults={'description': 'Bus / transport'}
        )
        lab, _ = FeeCategory.objects.get_or_create(
            name='Lab', defaults={'description': 'Science lab charges'}
        )

        for i, stu in enumerate(students):
            inv, _ = FeeInvoice.objects.get_or_create(
                student=stu, title=f'Term 1 Tuition — {stu.first_name}',
                defaults={
                    'category': tuition,
                    'amount': Decimal('25000'),
                    'amount_paid': Decimal('25000') if i < 3 else Decimal('10000') if i == 3 else Decimal('0'),
                    'due_date': today - timedelta(days=5 if i >= 3 else -20),
                    'academic_year': '2025-26',
                },
            )
            inv.refresh_status()
            if i < 3 and not inv.payments.exists():
                Payment.objects.create(
                    invoice=inv, amount=inv.amount, method=Payment.Method.UPI,
                    transaction_ref=f'UPI-DEMO-{i}', recorded_by=admin,
                )
            if i == 0:
                tinv, _ = FeeInvoice.objects.get_or_create(
                    student=stu, title='Transport Q2',
                    defaults={
                        'category': transport,
                        'amount': Decimal('4500'),
                        'amount_paid': Decimal('0'),
                        'due_date': today + timedelta(days=10),
                    },
                )
                tinv.refresh_status()

        # Assignments & exams
        assignment, _ = Assignment.objects.get_or_create(
            title='Quadratic Equations Worksheet',
            class_room=classroom,
            defaults={
                'description': 'Solve problems 1–20 from Chapter 4.',
                'subject': subjects['MATH10'],
                'teacher': teacher,
                'due_date': timezone.now() + timedelta(days=5),
                'max_score': Decimal('50'),
            },
        )
        for stu in students[:3]:
            Submission.objects.get_or_create(
                assignment=assignment, student=stu,
                defaults={
                    'content': f'Submission from {stu.first_name}',
                    'status': Submission.Status.GRADED if stu.username != 'student3' else Submission.Status.SUBMITTED,
                    'score': Decimal('42') if stu.username == 'student1' else Decimal('35'),
                    'feedback': 'Good work' if stu.username == 'student1' else '',
                },
            )

        exam, _ = Exam.objects.get_or_create(
            title='Mid-Term Mathematics',
            class_room=classroom,
            defaults={
                'subject': subjects['MATH10'],
                'date': today - timedelta(days=10),
                'max_score': Decimal('100'),
            },
        )
        scores = [88, 76, 62, 54, 41]
        for stu, sc in zip(students, scores):
            ExamResult.objects.update_or_create(
                exam=exam, student=stu, defaults={'score': Decimal(sc)}
            )

        phy_exam, _ = Exam.objects.get_or_create(
            title='Physics Unit Test',
            class_room=classroom,
            defaults={
                'subject': subjects['PHY10'],
                'date': today - timedelta(days=3),
                'max_score': Decimal('50'),
            },
        )
        for stu, sc in zip(students, [45, 38, 30, 22, 18]):
            ExamResult.objects.update_or_create(
                exam=phy_exam, student=stu, defaults={'score': Decimal(sc)}
            )

        Announcement.objects.get_or_create(
            title='Welcome to EduNexus',
            defaults={
                'body': 'Our new school OS is live — Pulse Attendance, FeeGuard, and InsightAI are ready.',
                'audience': Announcement.Audience.ALL,
                'author': admin,
                'pinned': True,
            },
        )
        Announcement.objects.get_or_create(
            title='Parent–Teacher Meet',
            defaults={
                'body': 'PTM scheduled this Saturday 10 AM in the auditorium.',
                'audience': Announcement.Audience.PARENTS,
                'author': teacher,
                'pinned': False,
            },
        )

        thread, _ = MessageThread.objects.get_or_create(
            subject='Regarding Aarav\'s Maths progress',
            defaults={'student': students[0]},
        )
        thread.participants.add(teacher, parent, students[0])
        if not thread.messages.exists():
            Message.objects.create(
                thread=thread, sender=teacher,
                body='Aarav is doing well in Maths. A bit more practice on word problems would help.',
            )
            Message.objects.create(
                thread=thread, sender=parent,
                body='Thank you! We will revise together this weekend.',
            )

        self.stdout.write(self.style.SUCCESS('Demo data ready.'))
        self.stdout.write('  admin / admin123')
        self.stdout.write('  teacher1 / demo1234')
        self.stdout.write('  student1..student5 / demo1234')
        self.stdout.write('  parent1 / demo1234')
