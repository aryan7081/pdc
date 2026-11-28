from django.contrib import admin
from .models import ClassRoom, Enrollment, Subject, TimetableSlot

admin.site.register(ClassRoom)
admin.site.register(Subject)
admin.site.register(Enrollment)
admin.site.register(TimetableSlot)
