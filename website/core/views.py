from django.http import HttpResponse
from django.views import View
from django.views.generic import CreateView, TemplateView

from .forms import QuoteRequestForm
from .models import QuoteRequest


class RobotsTxtView(View):
    '''Serves robots.txt as text/plain for search engines.'''

    def get(self, request):
        lines = [
            'User-agent: *',
            'Allow: /',
            'Disallow: /admin/',
            'Disallow: /dashboard/',
            'Disallow: /accounts/',
            'Sitemap: https://ecoasseteng.com/sitemap.xml',
        ]
        content = '\n'.join(lines) + '\n'
        return HttpResponse(content, content_type='text/plain')


class HomeView(TemplateView):
    template_name = 'core/index.html'


class AboutView(TemplateView):
    template_name = 'core/about.html'


class ServicesView(TemplateView):
    template_name = 'core/services.html'


class IndustriesView(TemplateView):
    template_name = 'core/industries.html'


class WhyEcoassetView(TemplateView):
    template_name = 'core/why-ecoasset.html'


class ProjectsView(TemplateView):
    template_name = 'core/projects.html'


class RequestAQuoteView(CreateView):
    model = QuoteRequest
    form_class = QuoteRequestForm
    template_name = 'core/request-a-quote.html'
    success_url = '/request-a-quote.html?submitted=1'
    


class ContactView(TemplateView):
    template_name = 'core/contact.html'


class AssetIntegrityView(TemplateView):
    template_name = 'core/asset-integrity.html'


class MechanicalElectricalView(TemplateView):
    template_name = 'core/mechanical-electrical.html'


class InstrumentationAutomationView(TemplateView):
    template_name = 'core/instrumentation-automation.html'


class QhseEsgView(TemplateView):
    template_name = 'core/qhse-esg.html'


class RemediationView(TemplateView):
    template_name = 'core/remediation.html'


class ProcurementView(TemplateView):
    template_name = 'core/procurement.html'
