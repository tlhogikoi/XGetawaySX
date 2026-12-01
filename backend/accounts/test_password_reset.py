from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.test import override_settings
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode
from rest_framework.test import APITestCase

User = get_user_model()


@override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend", FRONTEND_URL="https://xgetawaysx-staging.vercel.app", DEFAULT_FROM_EMAIL="testing@xgetawaysx.co.za")
class PasswordResetApiTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="traveller@example.com", password="Old-Strong-Passphrase-2026!")

    def test_reset_request_sends_link_for_existing_account(self):
        response = self.client.post("/api/v1/accounts/password-reset/", {"email": self.user.email}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("/reset-password?uid=", mail.outbox[0].body)

    def test_reset_request_response_does_not_disclose_unknown_email(self):
        known = self.client.post("/api/v1/accounts/password-reset/", {"email": self.user.email}, format="json")
        unknown = self.client.post("/api/v1/accounts/password-reset/", {"email": "unknown@example.com"}, format="json")
        self.assertEqual(known.status_code, unknown.status_code)
        self.assertEqual(known.data, unknown.data)
        self.assertEqual(len(mail.outbox), 1)

    def test_valid_token_changes_password_and_invalidates_token(self):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        response = self.client.post("/api/v1/accounts/password-reset/confirm/", {
            "uid": uid, "token": token, "password": "New-Strong-Passphrase-2026!"
        }, format="json")
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("New-Strong-Passphrase-2026!"))
        self.assertFalse(default_token_generator.check_token(self.user, token))

    def test_invalid_token_is_rejected(self):
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        response = self.client.post("/api/v1/accounts/password-reset/confirm/", {
            "uid": uid, "token": "invalid-token", "password": "New-Strong-Passphrase-2026!"
        }, format="json")
        self.assertEqual(response.status_code, 400)
