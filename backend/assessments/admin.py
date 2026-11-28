from django.contrib import admin
from .models import Assignment, Exam, ExamResult, Submission

admin.site.register(Assignment)
admin.site.register(Submission)
admin.site.register(Exam)
admin.site.register(ExamResult)
