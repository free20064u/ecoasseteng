from django.urls import path

from core.views import (
    AboutView,
    AssetIntegrityView,
    ContactView,
    HomeView,
    IndustriesView,
    InstrumentationAutomationView,
    MechanicalElectricalView,
    ProcurementView,
    ProjectsView,
    QhseEsgView,
    RemediationView,
    RequestAQuoteView,
    ServicesView,
    WhyEcoassetView,
)

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('about.html', AboutView.as_view(), name='about'),
    path('services.html', ServicesView.as_view(), name='services'),
    path('industries.html', IndustriesView.as_view(), name='industries'),
    path('why-ecoasset.html', WhyEcoassetView.as_view(), name='why_ecoasset'),
    path('projects.html', ProjectsView.as_view(), name='projects'),
    path('request-a-quote.html', RequestAQuoteView.as_view(), name='request_a_quote'),
    path('contact.html', ContactView.as_view(), name='contact'),
    path('asset-integrity.html', AssetIntegrityView.as_view(), name='asset_integrity'),
    path('mechanical-electrical.html', MechanicalElectricalView.as_view(), name='mechanical_electrical'),
    path('instrumentation-automation.html', InstrumentationAutomationView.as_view(), name='instrumentation_automation'),
    path('qhse-esg.html', QhseEsgView.as_view(), name='qhse_esg'),
    path('remediation.html', RemediationView.as_view(), name='remediation'),
    path('procurement.html', ProcurementView.as_view(), name='procurement'),
]