from django import forms

from .models import QuoteRequest


class QuoteRequestForm(forms.ModelForm):
    class Meta:
        model = QuoteRequest
        fields = [  # noqa: RUF012
            "name",
            "company",
            "email",
            "phone",
            "service",
            "industry",
            "details",
            "attachment",
        ]
        widgets = {  # noqa: RUF012
            "name": forms.TextInput(attrs={"autocomplete": "name", "required": True}),
            "company": forms.TextInput(attrs={"autocomplete": "organization"}),
            "email": forms.EmailInput(
                attrs={"autocomplete": "email", "required": True}
            ),
            "phone": forms.TextInput(attrs={"autocomplete": "tel", "type": "tel"}),
            "details": forms.Textarea(
                attrs={
                    "placeholder": "Briefly describe the asset, location and what you need.",
                    "required": True,
                }
            ),
            "attachment": forms.ClearableFileInput(
                attrs={
                    "accept": ".pdf,.doc,.docx,image/*",
                }
            ),
        }

    def clean_attachment(self):
        attachment = self.cleaned_data.get("attachment")
        if attachment and attachment.size > 10 * 1024 * 1024:
            raise forms.ValidationError("The selected file is larger than 10 MB.")
        return attachment
