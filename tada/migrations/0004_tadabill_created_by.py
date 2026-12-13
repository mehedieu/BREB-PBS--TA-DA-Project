from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('tada', '0003_remove_transfer_distance'),
    ]

    operations = [
        migrations.AddField(
            model_name='tadabill',
            name='created_by',
            field=models.ForeignKey(
                blank=True,
                null=True,
                on_delete=django.db.models.deletion.SET_NULL,
                related_name='tada_bills',
                to=settings.AUTH_USER_MODEL,
                verbose_name='তৈরিকারী',
            ),
        ),
    ]
