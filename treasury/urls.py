from django.urls import path

from . import views

app_name = "treasury"

urlpatterns = [
    path("", views.overview, name="overview"),
    path("login/", views.TreasuryLoginView.as_view(), name="login"),
    path("logout/", views.TreasuryLogoutView.as_view(), name="logout"),
    path("<slug:section>/", views.section_list, name="section_list"),
    path("<slug:section>/new/", views.section_create, name="section_create"),
    path("<slug:section>/<int:pk>/edit/", views.section_edit, name="section_edit"),
    path("<slug:section>/<int:pk>/approve/", views.section_approve, name="section_approve"),
    path("<slug:section>/<int:pk>/delete/", views.section_delete, name="section_delete"),
]
