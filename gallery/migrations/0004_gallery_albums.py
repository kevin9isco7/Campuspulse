from django.db import migrations, models
import django.db.models.deletion


def attach_existing_photos(apps, schema_editor):
    Album = apps.get_model("gallery", "GalleryAlbum")
    Item = apps.get_model("gallery", "GalleryItem")
    db = schema_editor.connection.alias

    labels = {
        "night_encounter": "Night Encounter",
        "outreach": "Outreach",
        "colour_fest": "Colorfest",
        "handover": "Handover",
        "mission_week": "Mission Week",
        "bonfire": "Bonfire",
        "ndejje_week": "Ndejje Week",
        "dance_outreach": "Dance Outreach",
        "sunday_services": "Sunday Services",
        "fellowships": "Fellowships",
        "leadership": "Leadership",
        "alumni": "Alumni",
        "other": "Other Moments",
    }
    albums = {}
    for key in ("night_encounter", "outreach", "colour_fest", "handover", "mission_week"):
        label = labels[key]
        album, _ = Album.objects.using(db).get_or_create(
            slug=key.replace("_", "-"), defaults={"title": label}
        )
        albums[key] = album

    for item in Item.objects.using(db).all().iterator():
        category = item.category or "other"
        caption = (item.caption or "").casefold().replace(" ", "")
        if category == "bonfire" and "encounter" in caption:
            category = "night_encounter"
        elif category == "dance_outreach":
            category = "outreach"
        elif category == "other" and ("handover" in caption or "handoff" in caption):
            category = "handover"
        if category not in albums:
            album, _ = Album.objects.using(db).get_or_create(
                slug=category.replace("_", "-"), defaults={"title": labels.get(category, "Other Moments")}
            )
            albums[category] = album
        album = albums[category]
        Item.objects.using(db).filter(pk=item.pk).update(album_id=album.pk)


class Migration(migrations.Migration):
    dependencies = [("gallery", "0003_gallery_event_categories")]

    operations = [
        migrations.CreateModel(
            name="GalleryAlbum",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("title", models.CharField(max_length=100, unique=True)),
                ("slug", models.SlugField(blank=True, max_length=110, unique=True)),
                ("description", models.CharField(blank=True, max_length=240)),
            ],
            options={"ordering": ["title"], "verbose_name": "Gallery category", "verbose_name_plural": "Gallery categories"},
        ),
        migrations.AddField(
            model_name="galleryitem",
            name="album",
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="photos", to="gallery.galleryalbum"),
        ),
        migrations.AlterField(
            model_name="galleryitem",
            name="category",
            field=models.CharField(blank=True, choices=[
                ("night_encounter", "Night Encounter"), ("outreach", "Outreach"),
                ("colour_fest", "Colorfest"), ("handover", "Handover"),
                ("mission_week", "Mission Week"), ("bonfire", "Bonfire"),
                ("ndejje_week", "Ndejje Week"), ("dance_outreach", "Dance Outreach"),
                ("sunday_services", "Sunday Services"), ("fellowships", "Fellowships"),
                ("leadership", "Leadership"), ("alumni", "Alumni"), ("other", "Other"),
            ], default="other", max_length=40),
        ),
        migrations.RunPython(attach_existing_photos, migrations.RunPython.noop),
    ]
