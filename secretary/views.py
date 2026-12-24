from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.forms import modelform_factory
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods

from .models import MeetingNote, SecretaryDocument


SECRETARY_SECTIONS = {
    "documents": {
        "title": "Records & Decisions",
        "model": SecretaryDocument,
        "fields": ["title", "category", "document_date", "owner_role", "summary", "is_active"],
        "list_fields": ["title", "category", "document_date", "owner_role", "summary", "is_active"],
    },
    "meeting-notes": {
        "title": "Meeting Notes",
        "model": MeetingNote,
        "list_fields": ["title", "meeting_type", "meeting_date", "created_by", "is_active"],
        "exclude": ["created_by"],
    },
}


def secretary_has_access(user):
    return user.is_authenticated and (
        user.is_superuser or user.is_staff or user.groups.filter(name="Secretary").exists()
    )


def section_config(slug):
    try:
        return SECRETARY_SECTIONS[slug]
    except KeyError as exc:
        raise Http404("Secretary section not found.") from exc


def secretary_context(active="overview"):
    return {
        "secretary_sections": [{"slug": slug, **config} for slug, config in SECRETARY_SECTIONS.items()],
        "active_section": active,
    }


def display_value(obj, field_name):
    display_method = getattr(obj, f"get_{field_name}_display", None)
    value = display_method() if callable(display_method) else getattr(obj, field_name)
    if value is True:
        return "Yes"
    if value is False:
        return "No"
    if value is None or value == "":
        return "-"
    return value


def style_form(form):
    labels = {
        "owner_role": "Responsible office",
        "summary": "Record details / follow-up",
        "is_active": "Keep in active records",
    }
    help_texts = {
        "owner_role": "Who should keep or follow up this record: General Secretary, Chairperson, Treasurer, ministry lead, or committee.",
        "summary": "Write the key decision, where the file is kept, follow-up needed, and any deadline. Example: Minutes kept in secretary folder; Treasurer to confirm budget by Friday.",
        "is_active": "Turn this off when the record is archived but should not be lost.",
    }
    placeholders = {
        "title": "Example: Executive meeting decisions - August",
        "owner_role": "Example: General Secretary",
        "summary": "Key decision, location of the record, follow-up person, and deadline...",
    }
    for name, field in form.fields.items():
        if name in labels:
            field.label = labels[name]
        if name in help_texts:
            field.help_text = help_texts[name]
        widget = field.widget
        input_type = getattr(widget, "input_type", "")
        css_class = "form-check-input" if input_type == "checkbox" else "form-control"
        widget.attrs["class"] = f"{widget.attrs.get('class', '')} {css_class}".strip()
        if name in placeholders:
            widget.attrs["placeholder"] = placeholders[name]
        if name.endswith("_date"):
            widget.attrs["type"] = "date"
    return form


def secretary_form(config):
    if config.get("fields"):
        return modelform_factory(config["model"], fields=config["fields"])
    return modelform_factory(config["model"], fields="__all__", exclude=config.get("exclude"))


class SecretaryLoginView(LoginView):
    template_name = "secretary/login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse_lazy("secretary:overview")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["username"].widget.attrs.update({"placeholder": "secretary@campuspulse.org"})
        form.fields["password"].widget.attrs.update({"placeholder": "Enter secretary password"})
        return form


class SecretaryLogoutView(LogoutView):
    next_page = reverse_lazy("secretary:login")


@login_required(login_url="secretary:login")
def overview(request):
    if not secretary_has_access(request.user):
        return render(request, "errors/403.html", status=403)

    documents = SecretaryDocument.objects.filter(is_active=True)
    meeting_notes = MeetingNote.objects.filter(is_active=True)
    recent_documents = SecretaryDocument.objects.all()[:6]
    recent_notes = MeetingNote.objects.all()[:6]
    return render(
        request,
        "secretary/overview.html",
        {
            **secretary_context("overview"),
            "documents_count": documents.count(),
            "notes_count": meeting_notes.count(),
            "minutes_count": documents.filter(category="minutes").count(),
            "action_notes_count": meeting_notes.exclude(action_items="").count(),
            "recent_documents": recent_documents,
            "recent_notes": recent_notes,
        },
    )


@login_required(login_url="secretary:login")
def section_list(request, section):
    if not secretary_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    objects = config["model"].objects.all()
    fields = config["list_fields"]
    rows = [{"object": obj, "values": [display_value(obj, field) for field in fields]} for obj in objects]
    return render(
        request,
        "secretary/section_list.html",
        {**secretary_context(section), "section": {"slug": section, **config}, "fields": fields, "rows": rows},
    )


@login_required(login_url="secretary:login")
@require_http_methods(["GET", "POST"])
def section_create(request, section):
    if not secretary_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    Form = secretary_form(config)
    form = style_form(Form(request.POST or None))
    if form.is_valid():
        obj = form.save(commit=False)
        if hasattr(obj, "created_by") and not obj.created_by_id:
            obj.created_by = request.user
        obj.save()
        form.save_m2m()
        return redirect("secretary:section_list", section=section)
    return render(
        request,
        "secretary/section_form.html",
        {**secretary_context(section), "section": {"slug": section, **config}, "form": form, "mode": "Create"},
    )


@login_required(login_url="secretary:login")
@require_http_methods(["GET", "POST"])
def section_edit(request, section, pk):
    if not secretary_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    obj = get_object_or_404(config["model"], pk=pk)
    Form = secretary_form(config)
    form = style_form(Form(request.POST or None, instance=obj))
    if form.is_valid():
        edited = form.save(commit=False)
        if hasattr(edited, "created_by") and not edited.created_by_id:
            edited.created_by = request.user
        edited.save()
        form.save_m2m()
        return redirect("secretary:section_list", section=section)
    return render(
        request,
        "secretary/section_form.html",
        {**secretary_context(section), "section": {"slug": section, **config}, "form": form, "object": obj, "mode": "Edit"},
    )


@login_required(login_url="secretary:login")
@require_http_methods(["GET", "POST"])
def section_delete(request, section, pk):
    if not secretary_has_access(request.user):
        return render(request, "errors/403.html", status=403)
    config = section_config(section)
    obj = get_object_or_404(config["model"], pk=pk)
    if request.method == "POST":
        obj.delete()
        return redirect("secretary:section_list", section=section)
    return render(
        request,
        "secretary/confirm_delete.html",
        {**secretary_context(section), "section": {"slug": section, **config}, "object": obj},
    )
