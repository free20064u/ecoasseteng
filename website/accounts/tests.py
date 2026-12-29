from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.test import TestCase
from django.urls import reverse
from django.utils.encoding import force_bytes
from django.utils.http import urlsafe_base64_encode


class AccountSuccessMessageTests(TestCase):
    def setUp(self):
        self.password = 'Safe-test-password-123!'
        self.user = get_user_model().objects.create_user(
            email='account@example.com',
            password=self.password,
        )

    def assert_success_message(self, response, expected_message):
        self.assertIn(expected_message, [str(message) for message in response.context['messages']])

    def test_login_shows_success_message(self):
        response = self.client.post(
            reverse('accounts:login'),
            {'username': self.user.email, 'password': self.password},
            follow=True,
        )

        self.assert_success_message(response, 'You have successfully logged in.')

    def test_logout_shows_success_message(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('accounts:logout'), follow=True)

        self.assert_success_message(response, 'You have successfully logged out.')
        self.assertFalse(response.wsgi_request.user.is_authenticated)

    def test_profile_update_shows_success_message(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('accounts:profile'),
            {
                'email': 'updated@example.com',
                'first_name': 'Updated',
                'last_name': 'User',
            },
            follow=True,
        )

        self.assert_success_message(response, 'Your profile has been updated successfully.')

    def test_password_change_shows_success_message(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse('accounts:password_change'),
            {
                'old_password': self.password,
                'new_password1': 'Another-safe-password-456!',
                'new_password2': 'Another-safe-password-456!',
            },
            follow=True,
        )

        self.assert_success_message(response, 'Your password has been changed successfully.')

    def test_password_reset_completion_shows_success_message(self):
        uidb64 = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        confirm_url = reverse(
            'accounts:password_reset_confirm',
            kwargs={'uidb64': uidb64, 'token': token},
        )
        self.client.get(confirm_url, follow=True)

        response = self.client.post(
            reverse(
                'accounts:password_reset_confirm',
                kwargs={'uidb64': uidb64, 'token': 'set-password'},
            ),
            {
                'new_password1': 'Reset-safe-password-789!',
                'new_password2': 'Reset-safe-password-789!',
            },
            follow=True,
        )

        self.assert_success_message(response, 'Your password has been reset successfully.')


class AccountFormHelpTextTests(TestCase):
    def test_account_forms_do_not_show_help_text(self):
        user = get_user_model().objects.create_user(
            email='account@example.com',
            password='Safe-test-password-123!',
        )
        self.client.force_login(user)
        form_urls = (
            reverse('accounts:login'),
            reverse('accounts:signup'),
            reverse('accounts:profile'),
            reverse('accounts:password_change'),
            reverse('accounts:password_reset'),
        )

        for url in form_urls:
            with self.subTest(url=url):
                response = self.client.get(url)
                self.assertEqual(response.status_code, 200)
                self.assertTrue(response.context['form'].fields)
                self.assertTrue(
                    all(not field.help_text for field in response.context['form'].fields.values())
                )
