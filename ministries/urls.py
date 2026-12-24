from django.urls import path

from . import views

app_name = "ministries"

urlpatterns = [
    path("", views.ministry_list, name="list"),
    path("<int:pk>/", views.ministry_detail, name="detail"),
]
