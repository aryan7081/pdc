from django.conf import settings
from django.db import models


class Assignment(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    subject = models.ForeignKey('academics.Subject', on_delete=models.CASCADE, related_name='assignments')
    class_room = models.ForeignKey('academics.ClassRoom', on_delete=models.CASCADE, related_name='assignments')
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='assignments')
    due_date = models.DateTimeField()
    max_score = models.DecimalField(max_digits=6, decimal_places=2, default=100)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-due_date']

    def __str__(self):
        return self.title


class Submission(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        SUBMITTED = 'SUBMITTED', 'Submitted'
        GRADED = 'GRADED', 'Graded'

    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE, related_name='submissions')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='submissions')
    content = models.TextField(blank=True)
    file_url = models.URLField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)
    score = models.DecimalField(max_digits=6, decimal_places=2, null=True, blank=True)
    feedback = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUBMITTED)

    class Meta:
        unique_together = ('assignment', 'student')
        ordering = ['-submitted_at']

    def __str__(self):
        return f'{self.student} → {self.assignment}'


class Exam(models.Model):
    title = models.CharField(max_length=200)
    subject = models.ForeignKey('academics.Subject', on_delete=models.CASCADE, related_name='exams')
    class_room = models.ForeignKey('academics.ClassRoom', on_delete=models.CASCADE, related_name='exams')
    date = models.DateField()
    max_score = models.DecimalField(max_digits=6, decimal_places=2, default=100)

    class Meta:
        ordering = ['-date']

    def __str__(self):
        return self.title


class ExamResult(models.Model):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name='results')
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='exam_results')
    score = models.DecimalField(max_digits=6, decimal_places=2)
    grade_letter = models.CharField(max_length=5, blank=True)

    class Meta:
        unique_together = ('exam', 'student')

    def save(self, *args, **kwargs):
        if not self.grade_letter and self.exam.max_score:
            pct = float(self.score) / float(self.exam.max_score) * 100
            if pct >= 90:
                self.grade_letter = 'A+'
            elif pct >= 80:
                self.grade_letter = 'A'
            elif pct >= 70:
                self.grade_letter = 'B'
            elif pct >= 60:
                self.grade_letter = 'C'
            elif pct >= 50:
                self.grade_letter = 'D'
            else:
                self.grade_letter = 'F'
        super().save(*args, **kwargs)

    def __str__(self):
        return f'{self.student} — {self.exam}: {self.score}'
