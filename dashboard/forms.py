from django import forms

from communications.models import Announcement
from members.models import JoinRequest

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


class AnnouncementForm(forms.ModelForm):
    class Meta:
        model = Announcement
        fields = ["title", "message", "audience", "recipient"]
        widgets = {
            "message": forms.Textarea(attrs={"rows": 6}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["recipient"].queryset = JoinRequest.objects.filter(
            status__in=("new", "contacted", "approved", "joined"),
        ).exclude(email="").order_by("full_name", "email")
        self.fields["recipient"].required = False
        self.fields["recipient"].label_from_instance = lambda member: f"{member.full_name} — {member.email}"
        self.fields["recipient"].help_text = "Only used when the audience is One registered person."
        self.fields["audience"].help_text = "All sends to each distinct registered email address."

    def clean(self):
        cleaned_data = super().clean()
        audience = cleaned_data.get("audience")
        recipient = cleaned_data.get("recipient")
        if audience == "individual" and not recipient:
            self.add_error("recipient", "Choose the registered person who should receive this announcement.")
        elif audience == "all":
            cleaned_data["recipient"] = None
        return cleaned_data
