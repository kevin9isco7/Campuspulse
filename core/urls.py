from django.urls import path

from . import views

app_name = "core"

urlpatterns = [
    path("", views.home, name="home"),
    path("app/", views.app_download, name="app_download"),
    path("app/login/", views.app_login, name="app_login"),
    path("app/login/request-code/", views.app_request_login_code, name="app_request_login_code"),
    path("app/login/verify/", views.app_verify_login_code, name="app_verify_login_code"),
    path("app/profile/", views.app_profile, name="app_profile"),
    path("app/announcements/", views.app_announcements, name="app_announcements"),
    path("app/push/firebase-config.js", views.firebase_push_config, name="firebase_push_config"),
    path("app/push/register/", views.app_register_push_device, name="app_register_push_device"),
    path("about/", views.about, name="about"),
    path("the-pulse/", views.the_pulse, name="the_pulse"),
    path("the-pulse/<slug:slug>/", views.pulse_blog_detail, name="pulse_blog_detail"),
    path("devotions/", views.devotions, name="devotions"),
    path("devotions/<slug:slug>/", views.devotional_detail, name="devotional_detail"),
    path("devotions/<slug:slug>/like/", views.devotional_like, name="devotional_like"),
    path("devotions/<slug:slug>/share/", views.devotional_share, name="devotional_share"),
    path("bible/", views.simple_page, {"template_name": "core/bible.html", "title": "Bible"}, name="bible"),
    path("bible/passage/", views.bible_passage, name="bible_passage"),
    path("notes/", views.simple_page, {"template_name": "core/notes.html", "title": "Notes"}, name="notes"),
    path("games/", views.games, name="games"),
    path("games/score/", views.game_score_submit, name="game_score_submit"),
    path("games/player/lookup/", views.game_player_lookup, name="game_player_lookup"),
    path("games/rooms/create/", views.game_room_create, name="game_room_create"),
    path("games/rooms/join/", views.game_room_join, name="game_room_join"),
    path("games/rooms/<str:code>/state/", views.game_room_state, name="game_room_state"),
    path("games/rooms/<str:code>/action/", views.game_room_action, name="game_room_action"),
    path("cron/birthday-emails/", views.birthday_email_cron, name="birthday_email_cron"),
    path("gallery/", views.gallery, name="gallery"),
    path("testimonies/", views.testimonies, name="testimonies"),
    path("leadership/", views.leadership, name="leadership"),
    path("ministry-leaders/", views.ministry_leaders, name="ministry_leaders"),
    path("leadership/<slug:slug>/", views.leader_profile, name="leader_profile"),
    path("alumni/", views.alumni, name="alumni"),
    path("join/", views.join, name="join"),
    path("contact/", views.contact, name="contact"),
    path("search/", views.search, name="search"),
]
