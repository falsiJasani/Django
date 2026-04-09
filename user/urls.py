from django.urls import path
from .views import (
    LoginAPIView,
    RegisterAPIView,
    SendOTPAPIView,
    UserListAPIView,
    VerifyOTPAPIView,
)

urlpatterns = [
    path("users/", UserListAPIView.as_view()),
    path("auth/register/", RegisterAPIView.as_view(), name="register"),
    path("auth/login/", LoginAPIView.as_view(), name="login"),
    path("auth/send-otp/", SendOTPAPIView.as_view(), name="send-otp"),
    path("auth/verify-otp/", VerifyOTPAPIView.as_view(), name="verify-otp"),
]
