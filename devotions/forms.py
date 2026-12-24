from django import forms

from .models import DevotionalComment


class DevotionalCommentForm(forms.ModelForm):
    class Meta:
        model = DevotionalComment
        fields = ["name", "email", "body"]
        widgets = {
            "body": forms.Textarea(attrs={"rows": 4, "placeholder": "Share a thoughtful comment..."}),
        }
        labels = {"body": "Comment", "email": "Email (optional)"}
