from django.urls import path

from dashboard.views import (
    DashboardView,
    QuoteAttachmentView,
    QuoteDetailView,
    QuoteStatusUpdateView,
)

app_name = 'dashboard'


urlpatterns = [
    path('', DashboardView.as_view(), name='dashboard'),
    path('quotes/<int:pk>/', QuoteDetailView.as_view(), name='quote_detail'),
    path('quotes/<int:pk>/attachment/', QuoteAttachmentView.as_view(), name='quote_attachment'),
    path('quotes/<int:pk>/status/', QuoteStatusUpdateView.as_view(), name='update_status'),
]