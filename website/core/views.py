from django.views.generic import CreateView, TemplateView

from core.forms import QuoteRequestForm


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
    form_class = QuoteRequestForm
    template_name = 'core/request-a-quote.html'

    def get_success_url(self):
        return '/request-a-quote.html?submitted=1'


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
