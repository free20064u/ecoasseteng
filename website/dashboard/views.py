import logging
import smtplib
from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.core.mail import EmailMessage
from django.core.paginator import Paginator
from django.http import FileResponse, Http404
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views import View
from django.views.generic import FormView, TemplateView

from core.models import QuoteRequest
from dashboard.forms import QuoteReplyForm


logger = logging.getLogger(__name__)


class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff

    def handle_no_permission(self):
        if self.request.user.is_authenticated:
            raise PermissionDenied
        return super().handle_no_permission()


class DashboardView(StaffRequiredMixin, TemplateView):
    template_name = 'dashboard/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        requests = QuoteRequest.objects.all()

        search = self.request.GET.get('q', '').strip()
        status = self.request.GET.get('status', '')
        service = self.request.GET.get('service', '')

        if search:
            requests = requests.filter(
                Q(name__icontains=search)
                | Q(company__icontains=search)
                | Q(email__icontains=search)
                | Q(phone__icontains=search)
                | Q(service__icontains=search)
                | Q(industry__icontains=search)
                | Q(details__icontains=search)
            )
        if status in dict(QuoteRequest.Status.choices):
            requests = requests.filter(status=status)
        else:
            status = ''
        if service in dict(QuoteRequest.Service.choices):
            requests = requests.filter(service=service)
        else:
            service = ''

        page = Paginator(requests, 10).get_page(self.request.GET.get('page'))
        context.update({
            'quote_requests': page.object_list,
            'page_obj': page,
            'search': search,
            'selected_status': status,
            'selected_service': service,
            'statuses': QuoteRequest.Status.choices,
            'services': QuoteRequest.Service.choices,
            'total_quotes': QuoteRequest.objects.count(),
            'new_quotes': QuoteRequest.objects.filter(status=QuoteRequest.Status.NEW).count(),
            'in_progress_quotes': QuoteRequest.objects.filter(
                status=QuoteRequest.Status.IN_PROGRESS
            ).count(),
            'closed_quotes': QuoteRequest.objects.filter(status=QuoteRequest.Status.CLOSED).count(),
            'month_quotes': QuoteRequest.objects.filter(
                created_at__date__gte=timezone.localdate().replace(day=1)
            ).count(),
        })
        return context


class QuoteDetailView(StaffRequiredMixin, FormView):
    template_name = 'dashboard/quote-detail.html'
    form_class = QuoteReplyForm

    def get_quote(self):
        if not hasattr(self, 'quote_request'):
            self.quote_request = get_object_or_404(QuoteRequest, pk=self.kwargs['pk'])
        return self.quote_request

    def get_initial(self):
        quote = self.get_quote()
        return {
            'subject': 'Re: Your ecoASSET Engineering quote request',
            'message': (
                f'Hello {quote.name},\n\n'
                'Thank you for contacting ecoASSET Engineering. We have received your '
                'quote request and will follow up with you shortly.\n\n'
                'Kind regards,\n'
                f'{self.request.user.get_full_name() or "ecoASSET Engineering"}'
            ),
        }

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        quote = self.get_quote()
        form = context['form']
        context.update({
            'quote': quote,
            'statuses': QuoteRequest.Status.choices,
            'email_backend_is_console': (
                settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend'
            ),
            'draft_subject': form['subject'].value() or self.get_initial()['subject'],
            'draft_message': form['message'].value() or self.get_initial()['message'],
        })
        return context

    def get_success_url(self):
        return reverse('dashboard:quote_detail', kwargs={'pk': self.get_quote().pk})

    def form_valid(self, form):
        quote = self.get_quote()
        email = EmailMessage(
            subject=form.cleaned_data['subject'],
            body=form.cleaned_data['message'],
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[quote.email],
            reply_to=[self.request.user.email],
        )
        try:
            sent_count = email.send(fail_silently=False)
        except (OSError, smtplib.SMTPException):
            logger.exception('Could not send a quote reply for request %s', quote.pk)
            form.add_error(None, 'The reply could not be sent. Check the email configuration and try again.')
            return self.form_invalid(form)

        if sent_count != 1:
            form.add_error(None, 'The email service did not confirm delivery. Please try again.')
            return self.form_invalid(form)

        if settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend':
            messages.warning(
                self.request,
                'The reply was written to the development email console only; the client was not emailed.',
            )
        else:
            messages.success(self.request, f"Your reply to {quote.name} was sent.")
        return super().form_valid(form)


class QuoteAttachmentView(StaffRequiredMixin, View):
    def get(self, request, pk):
        quote_request = get_object_or_404(QuoteRequest, pk=pk)
        if not quote_request.attachment:
            raise Http404('This quote request has no attachment.')

        response = FileResponse(
            quote_request.attachment.open('rb'),
            as_attachment=True,
            filename=Path(quote_request.attachment.name).name,
        )
        response['X-Content-Type-Options'] = 'nosniff'
        return response


class QuoteStatusUpdateView(StaffRequiredMixin, View):
    def post(self, request, pk):
        status = request.POST.get('status')
        if status not in dict(QuoteRequest.Status.choices):
            messages.error(request, 'Choose a valid quote status.')
        else:
            quote_request = get_object_or_404(QuoteRequest, pk=pk)
            quote_request.status = status
            quote_request.save(update_fields=['status'])
            messages.success(request, f"{quote_request.name}'s quote status was updated.")

        return_to = request.POST.get('return_to', '')
        if return_to and url_has_allowed_host_and_scheme(
            url=return_to,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        ):
            return redirect(return_to)
        return redirect(reverse('dashboard:dashboard'))