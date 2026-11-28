from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import FeeCategoryViewSet, FeeInvoiceViewSet, FeeSummaryView, PaymentViewSet

router = DefaultRouter()
router.register('categories', FeeCategoryViewSet, basename='fee-categories')
router.register('invoices', FeeInvoiceViewSet, basename='fee-invoices')
router.register('payments', PaymentViewSet, basename='fee-payments')

urlpatterns = [
    path('summary/', FeeSummaryView.as_view(), name='fee-summary'),
    path('', include(router.urls)),
]
