from django import forms

from .models import MinistryInterest


class MinistryInterestForm(forms.ModelForm):
    class Meta:
        model = MinistryInterest
        fields = ["full_name", "email", "phone", "message"]
        widgets = {
            "full_name": forms.TextInput(attrs={"class": "form-control", "placeholder": "Your full name"}),
            "email": forms.EmailInput(attrs={"class": "form-control", "placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"class": "form-control", "placeholder": "+256 ..."}),
            "message": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 4,
                    "placeholder": "Tell the ministry leader why you are interested.",
                }
            ),
        }
