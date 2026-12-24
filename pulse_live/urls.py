from django.urls import path

from . import views


app_name = "pulse_live"

urlpatterns = [
    path("", views.landing, name="landing"),
    path("history/", views.history, name="history"),
    path("<slug:slug>/presence/", views.presence, name="presence"),
    path("<slug:slug>/signal/", views.signal, name="signal"),
    path("<slug:slug>/", views.room, name="room"),
]
