from django.urls import path

from .views import (
    AccountLoginView,
    AccountLogoutView,
    AccountPasswordChangeDoneView,
    AccountPasswordChangeView,
    AccountPasswordResetCompleteView,
    AccountPasswordResetConfirmView,
    AccountPasswordResetDoneView,
    AccountPasswordResetView,
    AccountProfileView,
    AccountSignupView,
)

app_name = 'accounts'

urlpatterns = [
    path('login/', AccountLoginView.as_view(), name='login'),
    path('logout/', AccountLogoutView.as_view(), name='logout'),
    path('signup/', AccountSignupView.as_view(), name='signup'),
    path('profile/', AccountProfileView.as_view(), name='profile'),
    path('password/change/', AccountPasswordChangeView.as_view(), name='password_change'),
    path('password/change/done/', AccountPasswordChangeDoneView.as_view(), name='password_change_done'),
    path('password/reset/', AccountPasswordResetView.as_view(), name='password_reset'),
    path('password/reset/done/', AccountPasswordResetDoneView.as_view(), name='password_reset_done'),
    path('password/reset/<uidb64>/<token>/', AccountPasswordResetConfirmView.as_view(), name='password_reset_confirm'),
    path('password/reset/complete/', AccountPasswordResetCompleteView.as_view(), name='password_reset_complete'),
]
