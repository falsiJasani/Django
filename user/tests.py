from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from .models import OTPMaster, User


class AuthenticationAPITestCase(APITestCase):
    def test_register_api_creates_user_with_hashed_password(self):
        response = self.client.post(
            reverse("register"),
            {
                "email": "newuser@example.com",
                "username": "newuser",
                "password": "StrongPass123",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        user = User.objects.get(email="newuser@example.com")
        self.assertNotEqual(user.password, "StrongPass123")
        self.assertTrue(user.check_password("StrongPass123"))

    def test_login_api_returns_jwt_token_for_valid_credentials(self):
        user = User.objects.create_user(
            email="login@example.com",
            username="loginuser",
            password="StrongPass123",
        )

        response = self.client.post(
            reverse("login"),
            {"email": user.email, "password": "StrongPass123"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("token", response.data)
        self.assertIn("refresh", response.data)

    def test_send_otp_api_creates_otp_record_with_expiry(self):
        response = self.client.post(
            reverse("send-otp"),
            {"email": "otpuser@example.com"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        otp_record = OTPMaster.objects.get(email="otpuser@example.com")
        self.assertEqual(len(otp_record.otp_code), 6)
        self.assertGreater(otp_record.expires_at, timezone.now())

    def test_verify_otp_api_marks_valid_otp_as_used(self):
        otp_record = OTPMaster.objects.create(
            email="verify@example.com",
            otp_code="123456",
        )

        response = self.client.post(
            reverse("verify-otp"),
            {"email": otp_record.email, "otp": otp_record.otp_code},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        otp_record.refresh_from_db()
        self.assertTrue(otp_record.is_used)

    def test_verify_otp_api_rejects_expired_otp(self):
        otp_record = OTPMaster.objects.create(
            email="expired@example.com",
            otp_code="123456",
            expires_at=timezone.now() - timedelta(minutes=1),
        )

        response = self.client.post(
            reverse("verify-otp"),
            {"email": otp_record.email, "otp": otp_record.otp_code},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["detail"][0], "OTP has expired.")
