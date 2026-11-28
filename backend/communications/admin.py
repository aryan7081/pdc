from django.contrib import admin
from .models import Announcement, Message, MessageThread

admin.site.register(Announcement)
admin.site.register(MessageThread)
admin.site.register(Message)
