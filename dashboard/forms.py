from django import forms

from .models import AdminAccessRequest


class AdminAccessRequestForm(forms.ModelForm):
    secure_password = forms.CharField(
        widget=forms.PasswordInput(attrs={"placeholder": "Create a secure password"}),
        help_text="This does not create dashboard access automatically. A super admin must approve the request.",
    )

    class Meta:
        model = AdminAccessRequest
        fields = ["full_name", "ministry_department", "institutional_email"]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Enter your official name"}),
            "ministry_department": forms.Select(
                choices=[
                    ("", "Select your department"),
                    ("Worship & Arts", "Worship & Arts"),
                    ("Small Groups", "Small Groups"),
                    ("Event Production", "Event Production"),
                    ("Campus Outreach", "Campus Outreach"),
                    ("Media & Communications", "Media & Communications"),
                    ("Prayer Ministry", "Prayer Ministry"),
                    ("Leadership", "Leadership"),
                ]
            ),
            "institutional_email": forms.EmailInput(attrs={"placeholder": "name@campuspulse.org"}),
        }
