from rest_framework import serializers

from .models import FeeCategory, FeeInvoice, Payment


class FeeCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = FeeCategory
        fields = ('id', 'name', 'description')


class PaymentSerializer(serializers.ModelSerializer):
    recorded_by_name = serializers.SerializerMethodField()

    class Meta:
        model = Payment
        fields = (
            'id', 'invoice', 'amount', 'method', 'paid_at',
            'transaction_ref', 'recorded_by', 'recorded_by_name'
        )
        read_only_fields = ('recorded_by',)

    def get_recorded_by_name(self, obj):
        if obj.recorded_by:
            return obj.recorded_by.get_full_name() or obj.recorded_by.username
        return None


class FeeInvoiceSerializer(serializers.ModelSerializer):
    student_name = serializers.SerializerMethodField()
    category_name = serializers.CharField(source='category.name', read_only=True, default=None)
    remaining = serializers.SerializerMethodField()
    days_overdue = serializers.SerializerMethodField()
    overdue_score = serializers.SerializerMethodField()
    payments = PaymentSerializer(many=True, read_only=True)

    class Meta:
        model = FeeInvoice
        fields = (
            'id', 'student', 'student_name', 'category', 'category_name', 'title',
            'amount', 'amount_paid', 'remaining', 'due_date', 'status',
            'academic_year', 'created_at', 'days_overdue', 'overdue_score', 'payments'
        )

    def get_student_name(self, obj):
        return obj.student.get_full_name() or obj.student.username

    def get_remaining(self, obj):
        return obj.remaining

    def get_days_overdue(self, obj):
        return obj.days_overdue

    def get_overdue_score(self, obj):
        return obj.overdue_score
