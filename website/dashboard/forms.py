from django import forms


class QuoteReplyForm(forms.Form):
    subject = forms.CharField(max_length=200)
    message = forms.CharField(
        max_length=10000,
        widget=forms.Textarea(attrs={
            'class': 'reply-textarea',
            'rows': 7,
            'placeholder': 'Write your reply to the client...',
        }),
    )

    def clean_subject(self):
        subject = self.cleaned_data['subject']
        if '\r' in subject or '\n' in subject:
            raise forms.ValidationError('The subject must be a single line.')
        return subject
