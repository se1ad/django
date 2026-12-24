from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from django.urls import reverse

User = get_user_model()


class AccountTests(TestCase):
    def test_password_reset_console(self):
        User.objects.create_user(username="mailuser", password="BetterTestPassword123!", email="mail@example.com")
        response = self.client.post(reverse("password_reset"), {"email": "mail@example.com"})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)
        self.assertIn("/accounts/reset/", mail.outbox[0].body)

    def test_login_page(self):
        self.assertEqual(self.client.get(reverse("login")).status_code, 200)
        self.assertEqual(self.client.get(reverse("password_reset")).status_code, 200)


    def test_duplicate_email(self):
        from .forms import SignUpForm
        User.objects.create_user(username="user", email="student@example.org")
        form = SignUpForm(data={"username": "other", "email": "Student@Example.org"})
        self.assertIn("email", form.errors)
