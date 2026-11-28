import uuid
from datetime import timedelta

from django.conf import settings
from django.db import models
from django.utils import timezone


class AttendanceSession(models.Model):
    class_room = models.ForeignKey('academics.ClassRoom', on_delete=models.CASCADE, related_name='attendance_sessions')
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='attendance_sessions')
    subject = models.ForeignKey(
        'academics.Subject', on_delete=models.SET_NULL, null=True, blank=True, related_name='attendance_sessions'
    )
    date = models.DateField(default=timezone.localdate)
    period = models.CharField(max_length=40, blank=True)
    token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    is_active = models.BooleanField(default=True)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if not self.expires_at:
            self.expires_at = timezone.now() + timedelta(minutes=30)
        super().save(*args, **kwargs)

    @property
    def qr_payload(self):
        return f'EDUNEXUS-ATTEND:{self.token}'

    def __str__(self):
        return f'{self.class_room} @ {self.date} ({self.token})'


class AttendanceRecord(models.Model):
    class Status(models.TextChoices):
        PRESENT = 'PRESENT', 'Present'
        ABSENT = 'ABSENT', 'Absent'
        LATE = 'LATE', 'Late'
        EXCUSED = 'EXCUSED', 'Excused'

    class Method(models.TextChoices):
        QR = 'QR', 'QR Scan'
        MANUAL = 'MANUAL', 'Manual'

    session = models.ForeignKey(AttendanceSession, on_delete=models.CASCADE, related_name='records')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='attendance_records')
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PRESENT)
    marked_at = models.DateTimeField(auto_now_add=True)
    method = models.CharField(max_length=20, choices=Method.choices, default=Method.MANUAL)

    class Meta:
        unique_together = ('session', 'student')
        ordering = ['-marked_at']

    def __str__(self):
        return f'{self.student} — {self.status}'
