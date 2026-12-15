from django.contrib.auth.hashers import check_password, make_password
from django.test import TestCase

from .models import Customer


class PasswordResetTests(TestCase):
    def setUp(self):
        self.customer = Customer.objects.create(
            name="Test User",
            mobile="9876543210",
            email="test@example.com",
            pwd=make_password("OldPassword123"),
            otp="123456",
        )
        session = self.client.session
        session["otp"] = "123456"
        session.save()

    def test_mismatched_passwords_do_not_change_password(self):
        response = self.client.post(
            "/updatePassword",
            {"pwd": "NewPassword123", "cpwd": "DifferentPassword123"},
        )

        self.assertEqual(response.status_code, 400)
        self.customer.refresh_from_db()
        self.assertTrue(check_password("OldPassword123", self.customer.pwd))
        self.assertEqual(self.customer.otp, "123456")

    def test_matching_passwords_update_password_and_clear_otp(self):
        response = self.client.post(
            "/updatePassword",
            {"pwd": "NewPassword123", "cpwd": "NewPassword123"},
        )

        self.assertRedirects(response, "/login")
        self.customer.refresh_from_db()
        self.assertTrue(check_password("NewPassword123", self.customer.pwd))
        self.assertEqual(self.customer.otp, "")
        self.assertNotIn("otp", self.client.session)

    def test_password_update_requires_verified_otp(self):
        session = self.client.session
        session.pop("otp", None)
        session.save()

        response = self.client.post(
            "/updatePassword",
            {"pwd": "NewPassword123", "cpwd": "NewPassword123"},
        )

        self.assertRedirects(response, "/verifyOtp")
        self.customer.refresh_from_db()
        self.assertTrue(check_password("OldPassword123", self.customer.pwd))
