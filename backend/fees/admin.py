from django.contrib import admin
from .models import FeeCategory, FeeInvoice, Payment

admin.site.register(FeeCategory)
admin.site.register(FeeInvoice)
admin.site.register(Payment)
