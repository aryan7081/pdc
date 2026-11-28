from django.conf import settings
from django.db import models
from django.utils import timezone


class FeeCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    def __str__(self):
        return self.name


class FeeInvoice(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        PARTIAL = 'PARTIAL', 'Partial'
        PAID = 'PAID', 'Paid'
        OVERDUE = 'OVERDUE', 'Overdue'

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='fee_invoices')
    category = models.ForeignKey(FeeCategory, on_delete=models.SET_NULL, null=True, related_name='invoices')
    title = models.CharField(max_length=200)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    amount_paid = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    academic_year = models.CharField(max_length=20, default='2025-26')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-due_date']

    def __str__(self):
        return f'{self.title} — {self.student}'

    @property
    def remaining(self):
        return max(self.amount - self.amount_paid, 0)

    @property
    def days_overdue(self):
        if self.status == self.Status.PAID:
            return 0
        today = timezone.localdate()
        if today > self.due_date:
            return (today - self.due_date).days
        return 0

    @property
    def overdue_score(self):
        """FeeGuard risk: days overdue weighted by remaining amount."""
        if self.remaining <= 0:
            return 0
        return round(float(self.days_overdue) * (float(self.remaining) / 1000), 2)

    def refresh_status(self):
        if self.amount_paid >= self.amount:
            self.status = self.Status.PAID
        elif self.amount_paid > 0:
            self.status = self.Status.PARTIAL
        elif self.days_overdue > 0:
            self.status = self.Status.OVERDUE
        else:
            self.status = self.Status.PENDING
        self.save(update_fields=['status'])


class Payment(models.Model):
    class Method(models.TextChoices):
        UPI = 'UPI', 'UPI'
        CARD = 'CARD', 'Card'
        CASH = 'CASH', 'Cash'
        ONLINE = 'ONLINE', 'Online'

    invoice = models.ForeignKey(FeeInvoice, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=20, choices=Method.choices, default=Method.ONLINE)
    paid_at = models.DateTimeField(auto_now_add=True)
    transaction_ref = models.CharField(max_length=100, blank=True)
    recorded_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, related_name='recorded_payments'
    )

    class Meta:
        ordering = ['-paid_at']

    def __str__(self):
        return f'{self.amount} on {self.invoice}'
