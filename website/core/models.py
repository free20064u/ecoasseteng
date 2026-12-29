from django.db import models


class QuoteRequest(models.Model):
    class Service(models.TextChoices):
        ASSET_INTEGRITY = 'Asset Integrity', 'Asset Integrity'
        MECHANICAL_ELECTRICAL = 'Mechanical and Electrical', 'Mechanical and Electrical'
        INSTRUMENTATION_AUTOMATION = 'Instrumentation and Automation', 'Instrumentation and Automation'
        QHSE_ESG = 'QHSE and ESG', 'QHSE and ESG'
        REMEDIATION = 'Remediation', 'Remediation'
        PROCUREMENT = 'Procurement', 'Procurement'
        OTHER = 'Other', 'Other'

    class Industry(models.TextChoices):
        OIL_AND_GAS = 'Oil and Gas', 'Oil and Gas'
        MANUFACTURING = 'Manufacturing', 'Manufacturing'
        SHIPPING_LOGISTICS = 'Shipping and Logistics', 'Shipping and Logistics'
        CONSTRUCTION = 'Construction', 'Construction'
        OTHER = 'Other', 'Other'

    class Status(models.TextChoices):
        NEW = 'New', 'New'
        IN_PROGRESS = 'In Progress', 'In Progress'
        CLOSED = 'Closed', 'Closed'

    name = models.CharField(max_length=150)
    company = models.CharField(max_length=150, blank=True)
    email = models.EmailField()
    phone = models.CharField(max_length=50, blank=True)
    service = models.CharField(max_length=50, choices=Service.choices, blank=True)
    industry = models.CharField(max_length=50, choices=Industry.choices, blank=True)
    details = models.TextField()
    attachment = models.FileField(upload_to='quote_requests/', blank=True)
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.NEW)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        company = f' - {self.company}' if self.company else ''
        return f'{self.name}{company} ({self.created_at:%Y-%m-%d})'
