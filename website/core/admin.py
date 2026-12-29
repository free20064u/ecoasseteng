from django.contrib import admin

from .models import QuoteRequest


@admin.register(QuoteRequest)
class QuoteRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'company', 'email', 'service', 'industry', 'status', 'created_at')
    list_filter = ('status', 'service', 'industry', 'created_at')
    search_fields = ('name', 'company', 'email', 'phone', 'details')
    readonly_fields = ('created_at',)
