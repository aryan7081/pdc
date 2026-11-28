from django.urls import path

from .views import AtRiskView, DashboardView

urlpatterns = [
    path('dashboard/', DashboardView.as_view(), name='insights-dashboard'),
    path('at-risk/', AtRiskView.as_view(), name='insights-at-risk'),
]
