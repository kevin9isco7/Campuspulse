from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.overview, name="overview"),
    path("login/", views.DashboardLoginView.as_view(), name="login"),
    path("signup/", views.signup, name="signup"),
    path("logout/", views.DashboardLogoutView.as_view(), name="logout"),
    path("maintenance/migrate/", views.apply_pending_migrations, name="apply_pending_migrations"),
    path("pages/<slug:page>/", views.page_editor, name="page_editor"),
    path("game-scores/<int:pk>/award/", views.game_score_award, name="game_score_award"),
    path("live-meetings/<int:pk>/go-live/", views.live_meeting_go_live, name="live_meeting_go_live"),
    path("live-meetings/<int:pk>/end-live/", views.live_meeting_end_live, name="live_meeting_end_live"),
    path("announcements/<int:pk>/publish/", views.announcement_publish, name="announcement_publish"),
    path("announcements/test-push/", views.announcement_test_push, name="announcement_test_push"),
    path("devotions/schedule-next/", views.devotion_schedule_next, name="devotion_schedule_next"),
    path("birthdays/<int:pk>/send-email/", views.birthday_email_send, name="birthday_email_send"),
    path("birthday-gifts/<int:pk>/send-whatsapp/", views.birthday_gift_send_whatsapp, name="birthday_gift_send_whatsapp"),
    path("birthday-gifts/<int:pk>/send-email/", views.birthday_gift_send_email, name="birthday_gift_send_email"),
    path("<slug:section>/", views.section_list, name="section_list"),
    path("<slug:section>/new/", views.section_create, name="section_create"),
    path("<slug:section>/<int:pk>/edit/", views.section_edit, name="section_edit"),
    path("<slug:section>/<int:pk>/approve/", views.section_approve, name="section_approve"),
    path("<slug:section>/<int:pk>/visibility/", views.section_toggle_visibility, name="section_toggle_visibility"),
    path("<slug:section>/<int:pk>/delete/", views.section_delete, name="section_delete"),
]
