from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("leadership", "0005_alter_leader_role"),
    ]

    operations = [
        migrations.AlterField(
            model_name="leader",
            name="role",
            field=models.CharField(
                choices=[
                    ("visionary", "Visionary Lead"),
                    ("pastor", "Campus Pastor"),
                    ("worship", "Worship Director"),
                    ("creative", "Creative Director"),
                    ("papa", "Papa"),
                    ("mama", "Mama"),
                    ("elder", "Elder"),
                    ("ministry_advisor", "Ministry Advisor"),
                    ("face_of_ministry", "Face of Ministry"),
                    ("vice_chairperson", "Vice Chairperson"),
                    ("secretary", "Secretary"),
                    ("general_secretary", "General Secretary"),
                    ("organising_secretary", "Organising Secretary"),
                    ("treasurer", "Treasurer"),
                    ("assistant_treasurer", "Assistant Treasurer"),
                    ("mobilizer", "Mobiliser"),
                    ("publicity_officer", "Publicity Officer"),
                    ("discipleship_prayer", "Discipleship Coordinator / Prayer Secretary"),
                    ("media", "Media Coordinator"),
                    ("prayer", "Prayer Coordinator"),
                    ("dance", "Dance Coordinator"),
                    ("executive", "Executive Member"),
                ],
                max_length=40,
            ),
        ),
    ]
