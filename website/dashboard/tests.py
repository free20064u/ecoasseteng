from tempfile import TemporaryDirectory

from django.contrib.auth import get_user_model
from django.core import mail
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse

from core.models import QuoteRequest


@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class DashboardTests(TestCase):
    def setUp(self):
        self.staff = get_user_model().objects.create_user(
            email='staff@example.com',
            password='test-password',
            is_staff=True,
        )
        self.first_quote = QuoteRequest.objects.create(
            name='Ama Mensah',
            company='Northstar Energy',
            email='ama@example.com',
            service=QuoteRequest.Service.ASSET_INTEGRITY,
            details='Inspect pressure vessels at the Tema site.',
        )
        QuoteRequest.objects.create(
            name='Kojo Boateng',
            email='kojo@example.com',
            service=QuoteRequest.Service.PROCUREMENT,
            details='Procurement support for a new facility.',
            status=QuoteRequest.Status.CLOSED,
        )
        self.dashboard_url = reverse('dashboard:dashboard')

    def test_dashboard_requires_login_and_staff_access(self):
        response = self.client.get(self.dashboard_url)
        self.assertRedirects(
            response,
            f"{reverse('accounts:login')}?next={self.dashboard_url}",
        )

        regular_user = get_user_model().objects.create_user(
            email='client@example.com',
            password='test-password',
        )
        self.client.force_login(regular_user)
        self.assertEqual(self.client.get(self.dashboard_url).status_code, 403)

    def test_staff_can_search_and_filter_quote_requests(self):
        self.client.force_login(self.staff)
        response = self.client.get(self.dashboard_url, {
            'q': 'Northstar',
            'status': QuoteRequest.Status.NEW,
            'service': QuoteRequest.Service.ASSET_INTEGRITY,
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Ama Mensah')
        self.assertNotContains(response, 'Kojo Boateng')
        self.assertEqual(list(response.context['quote_requests']), [self.first_quote])

    def test_staff_can_update_quote_status(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse('dashboard:update_status', args=[self.first_quote.pk]),
            {'status': QuoteRequest.Status.IN_PROGRESS, 'return_to': self.dashboard_url},
        )

        self.assertRedirects(response, self.dashboard_url)
        self.first_quote.refresh_from_db()
        self.assertEqual(self.first_quote.status, QuoteRequest.Status.IN_PROGRESS)

    def test_invalid_status_does_not_change_quote(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse('dashboard:update_status', args=[self.first_quote.pk]),
            {'status': 'Not a status'},
        )

        self.assertRedirects(response, self.dashboard_url)
        self.first_quote.refresh_from_db()
        self.assertEqual(self.first_quote.status, QuoteRequest.Status.NEW)

    def test_staff_can_view_full_quote_details_and_email_draft(self):
        self.client.force_login(self.staff)
        response = self.client.get(
            reverse('dashboard:quote_detail', args=[self.first_quote.pk])
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Inspect pressure vessels at the Tema site.')
        self.assertContains(response, 'Northstar Energy')
        self.assertContains(response, 'mailto:ama%40example.com')
        self.assertContains(response, 'Open email draft')

    def test_staff_can_download_quote_attachment(self):
        attachment_url = reverse(
            'dashboard:quote_attachment',
            args=[self.first_quote.pk],
        )
        with TemporaryDirectory() as media_root, override_settings(MEDIA_ROOT=media_root):
            self.first_quote.attachment = SimpleUploadedFile(
                'scope.pdf',
                b'%PDF-1.4 test attachment',
                content_type='application/pdf',
            )
            self.first_quote.save(update_fields=['attachment'])

            response = self.client.get(attachment_url)
            self.assertEqual(response.status_code, 302)

            self.client.force_login(self.staff)
            response = self.client.get(attachment_url)

            self.assertEqual(response.status_code, 200)
            self.assertIn('attachment; filename="scope.pdf"', response['Content-Disposition'])
            self.assertEqual(response['X-Content-Type-Options'], 'nosniff')
            self.assertEqual(b''.join(response.streaming_content), b'%PDF-1.4 test attachment')

    def test_quote_without_attachment_returns_not_found(self):
        self.client.force_login(self.staff)
        response = self.client.get(
            reverse('dashboard:quote_attachment', args=[self.first_quote.pk])
        )

        self.assertEqual(response.status_code, 404)

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_staff_can_send_a_reply_from_the_dashboard(self):
        self.client.force_login(self.staff)
        detail_url = reverse('dashboard:quote_detail', args=[self.first_quote.pk])
        response = self.client.post(detail_url, {
            'subject': 'Re: Vessel inspection',
            'message': 'Thank you for your enquiry. We will follow up shortly.',
        })

        self.assertRedirects(response, detail_url)
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ['ama@example.com'])
        self.assertEqual(mail.outbox[0].reply_to, ['staff@example.com'])
        self.assertEqual(mail.outbox[0].subject, 'Re: Vessel inspection')

    @override_settings(EMAIL_BACKEND='django.core.mail.backends.locmem.EmailBackend')
    def test_reply_rejects_newlines_in_subject(self):
        self.client.force_login(self.staff)
        response = self.client.post(
            reverse('dashboard:quote_detail', args=[self.first_quote.pk]),
            {'subject': 'Hello\r\nBcc: other@example.com', 'message': 'A reply.'},
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'The subject must be a single line.')
        self.assertEqual(len(mail.outbox), 0)
