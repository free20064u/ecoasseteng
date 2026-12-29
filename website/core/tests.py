from django.test import TestCase
from django.urls import reverse


class RequestAQuoteFormRenderingTests(TestCase):
    def setUp(self):
        self.quote_url = reverse('request_a_quote')

    def test_quote_page_renders_fields_from_the_bound_form(self):
        response = self.client.get(self.quote_url)

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'name="name"')
        self.assertContains(response, 'name="email"')
        self.assertContains(response, 'name="service"')
        self.assertContains(response, 'name="industry"')
        self.assertContains(response, 'name="details"')
        self.assertContains(response, 'name="attachment"')
        self.assertContains(response, 'type="tel"')
        self.assertContains(response, 'accept=".pdf,.doc,.docx,image/*"')
        self.assertContains(response, 'Instrumentation and Automation')

    def test_invalid_submission_renders_bound_values_and_field_errors(self):
        response = self.client.post(self.quote_url, {
            'name': 'Client Example',
            'email': 'not-an-email',
            'details': 'Inspect the facility.',
        })

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'value="Client Example"')
        self.assertContains(response, 'Enter a valid email address.')
        self.assertContains(response, 'Please correct the errors shown above')
