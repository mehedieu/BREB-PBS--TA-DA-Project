from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('tada', '0004_tadabill_created_by'),
    ]

    operations = [
        migrations.AlterField(
            model_name='travelline',
            name='da_general_days',
            field=models.PositiveSmallIntegerField(default=0, verbose_name='দৈনিক ভাতা - সাধারন (দিন)'),
        ),
        migrations.AlterField(
            model_name='travelline',
            name='da_incidental_days',
            field=models.PositiveSmallIntegerField(default=0, verbose_name='দৈনিক ভাতা - আনুষঙ্গিক (দিন)'),
        ),
    ]
