from django import forms

from .models import AlumniProfile


class AlumniNetworkForm(forms.ModelForm):
    """Public alumni registration form saved for admin review in the dashboard."""

    class Meta:
        model = AlumniProfile
        fields = [
            "full_name",
            "graduation_year",
            "course",
            "former_ministry_role",
            "phone",
            "whatsapp",
            "email",
            "current_profession",
            "organization",
            "location",
            "support_areas",
            "short_biography",
            "testimony",
            "photo_url",
            "public_profile_consent",
            "public_photo_consent",
            "public_testimony_consent",
        ]
        labels = {
            "full_name": "Full name",
            "course": "Course or program",
            "former_ministry_role": "Former Campus Pulse role",
            "current_profession": "Current profession",
            "organization": "Organization",
            "support_areas": "Areas willing to support",
            "short_biography": "Short Campus Pulse memory",
            "testimony": "Testimony or reflection",
            "photo_url": "Profile photo URL",
            "public_profile_consent": "Campus Pulse may display my alumni profile publicly.",
            "public_photo_consent": "Campus Pulse may display my photo publicly.",
            "public_testimony_consent": "Campus Pulse may display my testimony publicly.",
        }
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Your full name"}),
            "graduation_year": forms.NumberInput(attrs={"placeholder": "2026", "min": 1990, "max": 2100}),
            "course": forms.TextInput(attrs={"placeholder": "Course or program"}),
            "former_ministry_role": forms.TextInput(attrs={"placeholder": "Papa, Mama, Elder, Worship Lead..."}),
            "phone": forms.TextInput(attrs={"placeholder": "+256 ..."}),
            "whatsapp": forms.TextInput(attrs={"placeholder": "+256 WhatsApp number"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "current_profession": forms.TextInput(attrs={"placeholder": "Teacher, developer, pastor, entrepreneur..."}),
            "organization": forms.TextInput(attrs={"placeholder": "Company, ministry, or organization"}),
            "location": forms.TextInput(attrs={"placeholder": "City / country"}),
            "support_areas": forms.TextInput(attrs={"placeholder": "Mentorship, prayer, career, events, opportunities..."}),
            "short_biography": forms.Textarea(attrs={"rows": 4, "placeholder": "Share one Campus Pulse memory."}),
            "testimony": forms.Textarea(attrs={"rows": 5, "placeholder": "How did Campus Pulse shape your faith, leadership, or purpose?"}),
            "photo_url": forms.URLInput(attrs={"placeholder": "Paste a hosted image URL"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["graduation_year"].min_value = 1990
        for field in self.fields.values():
            input_type = getattr(field.widget, "input_type", "")
            css_class = "form-check-input" if input_type == "checkbox" else "form-control"
            field.widget.attrs["class"] = f"{field.widget.attrs.get('class', '')} {css_class}".strip()
