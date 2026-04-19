# authentication/urls.py
from django.urls import path
from .views import (
    ApiRootView,
    RegisterView,
    LoginView, 
    VerifyEmailView, 
    RefreshTokenView,
    LogoutView,
    GoogleAuthView,
)

urlpatterns = [
    path('', ApiRootView.as_view(), name='api-root'),
    path('register/', RegisterView.as_view(), name='register'),
    path('login/', LoginView.as_view(), name='login'),
    path('verify-email/<str:token>/', VerifyEmailView.as_view(), name='verify-email'),
    path('refresh-token/', RefreshTokenView.as_view(), name='refresh-token'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('google/', GoogleAuthView.as_view(), name='google-login'),
]