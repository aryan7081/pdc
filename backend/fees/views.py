from decimal import Decimal

from django.db.models import Sum
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import User
from accounts.permissions import IsAdmin, IsAdminOrTeacher
from .models import FeeCategory, FeeInvoice, Payment
from .serializers import FeeCategorySerializer, FeeInvoiceSerializer, PaymentSerializer


class FeeCategoryViewSet(viewsets.ModelViewSet):
    queryset = FeeCategory.objects.all()
    serializer_class = FeeCategorySerializer
    permission_classes = [IsAdmin]


class FeeInvoiceViewSet(viewsets.ModelViewSet):
    serializer_class = FeeInvoiceSerializer
    permission_classes = [IsAdminOrTeacher]

    def get_queryset(self):
        qs = FeeInvoice.objects.select_related('student', 'category').prefetch_related('payments')
        user = self.request.user
        if user.role == User.Role.STUDENT:
            qs = qs.filter(student=user)
        elif user.role == User.Role.PARENT:
            qs = qs.filter(student__in=user.child_users)
        elif user.role == User.Role.TEACHER:
            # teachers can view invoices for their classes
            if hasattr(user, 'teacher_profile'):
                class_ids = user.teacher_profile.classes.values_list('id', flat=True)
                qs = qs.filter(student__student_profile__class_room_id__in=class_ids)
        student_id = self.request.query_params.get('student')
        if student_id:
            qs = qs.filter(student_id=student_id)
        status_filter = self.request.query_params.get('status')
        if status_filter:
            qs = qs.filter(status=status_filter.upper())
        return qs

    def get_permissions(self):
        from rest_framework.permissions import IsAuthenticated
        if self.action in ('list', 'retrieve', 'pay'):
            return [IsAuthenticated()]
        return [IsAdmin()]

    @action(detail=True, methods=['post'])
    def pay(self, request, pk=None):
        invoice = self.get_object()
        user = request.user
        # Students/parents can pay their own; admin can pay any
        if user.role == User.Role.STUDENT and invoice.student_id != user.id:
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)
        if user.role == User.Role.PARENT and invoice.student_id not in user.child_users.values_list('id', flat=True):
            return Response({'detail': 'Forbidden'}, status=status.HTTP_403_FORBIDDEN)

        amount = Decimal(str(request.data.get('amount', invoice.remaining)))
        method = request.data.get('method', Payment.Method.ONLINE)
        ref = request.data.get('transaction_ref', '')
        if amount <= 0:
            return Response({'detail': 'Invalid amount'}, status=status.HTTP_400_BAD_REQUEST)

        payment = Payment.objects.create(
            invoice=invoice,
            amount=amount,
            method=method,
            transaction_ref=ref or f'PAY-{invoice.id}-{Payment.objects.count()+1}',
            recorded_by=user,
        )
        invoice.amount_paid = (invoice.amount_paid or 0) + amount
        invoice.refresh_status()
        return Response({
            'payment': PaymentSerializer(payment).data,
            'invoice': FeeInvoiceSerializer(invoice).data,
        }, status=status.HTTP_201_CREATED)


class PaymentViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = PaymentSerializer
    permission_classes = [IsAdminOrTeacher]

    def get_queryset(self):
        qs = Payment.objects.select_related('invoice', 'recorded_by')
        user = self.request.user
        if user.role == User.Role.STUDENT:
            qs = qs.filter(invoice__student=user)
        elif user.role == User.Role.PARENT:
            qs = qs.filter(invoice__student__in=user.child_users)
        return qs


class FeeSummaryView(APIView):
    def get(self, request):
        qs = FeeInvoice.objects.all()
        user = request.user
        if user.role == User.Role.STUDENT:
            qs = qs.filter(student=user)
        elif user.role == User.Role.PARENT:
            qs = qs.filter(student__in=user.child_users)

        total = qs.aggregate(s=Sum('amount'))['s'] or 0
        collected = qs.aggregate(s=Sum('amount_paid'))['s'] or 0
        overdue = qs.filter(status=FeeInvoice.Status.OVERDUE)
        return Response({
            'total_billed': float(total),
            'total_collected': float(collected),
            'outstanding': float(total - collected),
            'overdue_count': overdue.count(),
            'overdue_amount': float(sum(i.remaining for i in overdue)),
            'high_risk': FeeInvoiceSerializer(
                sorted(overdue, key=lambda i: i.overdue_score, reverse=True)[:5],
                many=True
            ).data,
        })
