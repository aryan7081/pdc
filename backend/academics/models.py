from django.conf import settings
from django.db import models


class ClassRoom(models.Model):
    name = models.CharField(max_length=80)
    section = models.CharField(max_length=20, blank=True)
    academic_year = models.CharField(max_length=20, default='2025-26')
    class_teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name='homeroom_classes'
    )

    class Meta:
        unique_together = ('name', 'section', 'academic_year')
        ordering = ['name', 'section']

    def __str__(self):
        return f'{self.name}-{self.section}' if self.section else self.name

    @property
    def display_name(self):
        return str(self)


class Subject(models.Model):
    name = models.CharField(max_length=100)
    code = models.CharField(max_length=20)
    class_room = models.ForeignKey(ClassRoom, on_delete=models.CASCADE, related_name='subjects')

    class Meta:
        unique_together = ('code', 'class_room')
        ordering = ['name']

    def __str__(self):
        return f'{self.name} ({self.code})'


class Enrollment(models.Model):
    student = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='enrollments'
    )
    class_room = models.ForeignKey(ClassRoom, on_delete=models.CASCADE, related_name='enrollments')
    enrolled_on = models.DateField(auto_now_add=True)

    class Meta:
        unique_together = ('student', 'class_room')

    def __str__(self):
        return f'{self.student} → {self.class_room}'


class TimetableSlot(models.Model):
    DAYS = (
        (0, 'Monday'),
        (1, 'Tuesday'),
        (2, 'Wednesday'),
        (3, 'Thursday'),
        (4, 'Friday'),
        (5, 'Saturday'),
        (6, 'Sunday'),
    )
    class_room = models.ForeignKey(ClassRoom, on_delete=models.CASCADE, related_name='timetable')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='slots')
    teacher = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='teaching_slots'
    )
    day_of_week = models.IntegerField(choices=DAYS)
    start_time = models.TimeField()
    end_time = models.TimeField()
    room = models.CharField(max_length=40, blank=True)

    class Meta:
        ordering = ['day_of_week', 'start_time']

    def __str__(self):
        return f'{self.class_room} {self.get_day_of_week_display()} {self.start_time}'
