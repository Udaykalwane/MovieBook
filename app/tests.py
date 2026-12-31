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
        session["password_reset_email"] = self.customer.email
        session["otp"] = "123456"
        session.set_expiry(600)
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

    def test_short_password_is_rejected(self):
        response = self.client.post(
            "/updatePassword",
            {"pwd": "short", "cpwd": "short"},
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
        self.assertNotIn("password_reset_email", self.client.session)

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

    def test_otp_is_scoped_to_the_email_that_requested_reset(self):
        other = Customer.objects.create(
            name="Other User",
            mobile="9876501234",
            email="other@example.com",
            pwd=make_password("OtherPassword123"),
            otp="654321",
        )
        session = self.client.session
        session["password_reset_email"] = self.customer.email
        session["otp"] = "654321"
        session.save()
        response = self.client.post(
            "/updatePassword",
            {"pwd": "ChangedPassword123", "cpwd": "ChangedPassword123"},
        )
        self.assertRedirects(response, "/forgotPassword")
        self.customer.refresh_from_db()
        other.refresh_from_db()
        self.assertTrue(check_password("OldPassword123", self.customer.pwd))
        self.assertTrue(check_password("OtherPassword123", other.pwd))


class RegistrationTests(TestCase):
    def test_registration_rejects_missing_required_fields(self):
        response = self.client.post("/reg", {})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(Customer.objects.count(), 0)

    def test_registration_creates_customer_with_hashed_password(self):
        response = self.client.post(
            "/reg",
            {
                "name": "New Test User",
                "mobile": "9876501234",
                "email": "new-test@example.com",
                "pwd": "StrongPass123",
            },
        )
        self.assertRedirects(response, "/login")
        customer = Customer.objects.get(email="new-test@example.com")
        self.assertTrue(check_password("StrongPass123", customer.pwd))

    def test_registration_rejects_duplicate_mobile(self):
        Customer.objects.create(
            name="Existing User",
            mobile="9876501234",
            email="existing@example.com",
            pwd=make_password("ExistingPass123"),
        )
        response = self.client.post(
            "/reg",
            {
                "name": "Another User",
                "mobile": "9876501234",
                "email": "another@example.com",
                "pwd": "StrongPass123",
            },
        )
        self.assertRedirects(response, "/reg")
        self.assertEqual(Customer.objects.count(), 1)

    def test_login_rejects_missing_credentials_without_server_error(self):
        response = self.client.post("/login", {})
        self.assertEqual(response.status_code, 200)
