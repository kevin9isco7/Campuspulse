from django import forms
from django.core.exceptions import ValidationError

from communications.models import ContactMessage
from members.models import JoinRequest
from .models import BirthdayGift, MerchandiseOrder


class StyledModelForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.Select):
                css_class = "form-select"
            else:
                css_class = "form-control"
            widget.attrs["class"] = f"{widget.attrs.get('class', '')} {css_class}".strip()


class ContactMessageForm(StyledModelForm):
    class Meta:
        model = ContactMessage
        fields = ["name", "email", "phone", "subject", "message"]
        widgets = {
            "name": forms.TextInput(attrs={"placeholder": "Your full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "+256 ..."}),
            "subject": forms.TextInput(attrs={"placeholder": "How can we help?"}),
            "message": forms.Textarea(attrs={"rows": 5, "placeholder": "Write your message here..."}),
        }


class JoinRequestForm(StyledModelForm):
    class Meta:
        model = JoinRequest
        fields = [
            "full_name",
            "email",
            "phone",
            "course_program",
            "year_of_study",
            "residence_hostel",
            "ministry_interests",
            "how_they_heard",
            "message",
        ]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Your full name"}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "phone": forms.TextInput(attrs={"placeholder": "+256 ..."}),
            "course_program": forms.TextInput(attrs={"placeholder": "Course or program"}),
            "year_of_study": forms.TextInput(attrs={"placeholder": "Year of study"}),
            "residence_hostel": forms.TextInput(attrs={"placeholder": "Residence or hostel"}),
            "ministry_interests": forms.TextInput(attrs={"placeholder": "Worship, prayer, media, outreach..."}),
            "how_they_heard": forms.TextInput(attrs={"placeholder": "Friend, service, social media..."}),
            "message": forms.Textarea(attrs={"rows": 4, "placeholder": "Tell us how you want to connect."}),
        }


class MerchandiseOrderForm(StyledModelForm):
    class Meta:
        model = MerchandiseOrder
        fields = ["item", "full_name", "phone", "email", "color", "size", "quantity", "message"]
        widgets = {
            "full_name": forms.TextInput(attrs={"placeholder": "Your full name"}),
            "phone": forms.TextInput(attrs={"placeholder": "+256 ..."}),
            "email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "size": forms.TextInput(attrs={"placeholder": "S, M, L, XL"}),
            "quantity": forms.NumberInput(attrs={"min": 1}),
            "message": forms.Textarea(attrs={"rows": 3, "placeholder": "Preferred color, delivery note, or payment question..."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["item"].queryset = self.fields["item"].queryset.filter(is_active=True)
        self.fields["item"].empty_label = "Choose item"


class BirthdayGiftForm(StyledModelForm):
    class Meta:
        model = BirthdayGift
        fields = ["celebrant", "giver_name", "giver_phone", "giver_email", "gift_type", "message"]
        widgets = {
            "giver_name": forms.TextInput(attrs={"placeholder": "Your full name"}),
            "giver_phone": forms.TextInput(attrs={"placeholder": "+256 ..."}),
            "giver_email": forms.EmailInput(attrs={"placeholder": "you@example.com"}),
            "message": forms.Textarea(attrs={"rows": 3, "placeholder": "Birthday message, gift note, or reward details..."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["celebrant"].queryset = self.fields["celebrant"].queryset.filter(is_active=True)
        self.fields["celebrant"].empty_label = "Choose birthday person"

    def clean_message(self):
        message = self.cleaned_data.get("message", "").strip()
        risky_terms = ["nude", "porn", "sex", "betting", "loan", "crypto", "casino"]
        lowered = message.lower()
        if any(term in lowered for term in risky_terms) or "http://" in lowered or "https://" in lowered:
            raise ValidationError("This message needs admin review. Please remove links or unsafe words before sending.")
        return message

    def clean_giver_name(self):
        name = self.cleaned_data.get("giver_name", "").strip()
        lowered = name.lower()
        if "http://" in lowered or "https://" in lowered:
            raise ValidationError("Please enter your real name, not a link.")
        return name
