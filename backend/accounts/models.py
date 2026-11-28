from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Admin'
        TEACHER = 'TEACHER', 'Teacher'
        STUDENT = 'STUDENT', 'Student'
        PARENT = 'PARENT', 'Parent'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.STUDENT)
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)

    def __str__(self):
        return f'{self.username} ({self.role})'

    @property
    def child_users(self):
        """Users (students) linked to this parent via StudentProfile.parent."""
        return User.objects.filter(student_profile__parent=self).select_related(
            'student_profile', 'student_profile__class_room'
        )


class StudentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    admission_no = models.CharField(max_length=40, unique=True)
    class_room = models.ForeignKey(
        'academics.ClassRoom', on_delete=models.SET_NULL, null=True, blank=True, related_name='students'
    )
    parent = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='children', limit_choices_to={'role': User.Role.PARENT}
    )
    date_of_birth = models.DateField(null=True, blank=True)
    blood_group = models.CharField(max_length=8, blank=True)

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} — {self.admission_no}'


class TeacherProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='teacher_profile')
    employee_id = models.CharField(max_length=40, unique=True)
    subjects = models.ManyToManyField('academics.Subject', blank=True, related_name='teachers')
    classes = models.ManyToManyField('academics.ClassRoom', blank=True, related_name='teachers')

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} — {self.employee_id}'


class ParentProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='parent_profile')
    occupation = models.CharField(max_length=120, blank=True)
    address = models.TextField(blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username
