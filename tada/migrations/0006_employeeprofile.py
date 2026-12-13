from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ('tada', '0005_travelline_integer_da_days'),
    ]

    operations = [
        migrations.CreateModel(
            name='EmployeeProfile',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name_bn', models.CharField(blank=True, max_length=150, verbose_name='নাম (বাংলা)')),
                ('name_en', models.CharField(blank=True, max_length=150, verbose_name='Name (English)')),
                ('grade', models.PositiveSmallIntegerField(blank=True, choices=[
                    (1, 'গ্রেড-১'), (2, 'গ্রেড-২'), (3, 'গ্রেড-৩'), (4, 'গ্রেড-৪'),
                    (5, 'গ্রেড-৫'), (6, 'গ্রেড-৬'), (7, 'গ্রেড-৭'), (8, 'গ্রেড-৮'),
                    (9, 'গ্রেড-৯'), (10, 'গ্রেড-১০'), (11, 'গ্রেড-১১'), (12, 'গ্রেড-১২'),
                    (13, 'গ্রেড-১৩'), (14, 'গ্রেড-১৪'), (15, 'গ্রেড-১৫'), (16, 'গ্রেড-১৬'),
                    (17, 'গ্রেড-১৭'), (18, 'গ্রেড-১৮'), (19, 'গ্রেড-১৯'), (20, 'গ্রেড-২০'),
                ], null=True, verbose_name='বেতন ক্রম/গ্রেড')),
                ('basic_pay', models.DecimalField(blank=True, decimal_places=2, max_digits=12, null=True, verbose_name='বর্তমান মূল বেতন')),
                ('office_name', models.CharField(blank=True, max_length=200, verbose_name='দপ্তর/পরিদপ্তরের নাম')),
                ('bank_name', models.CharField(blank=True, max_length=150, verbose_name='ব্যাংকের নাম')),
                ('branch_name', models.CharField(blank=True, max_length=150, verbose_name='শাখার নাম')),
                ('account_no', models.CharField(blank=True, max_length=50, verbose_name='হিসাব নম্বর')),
                ('designation', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='tada.designation', verbose_name='পদবী')),
                ('user', models.OneToOneField(on_delete=django.db.models.deletion.CASCADE, related_name='profile', to=settings.AUTH_USER_MODEL, verbose_name='ইউজার')),
            ],
            options={
                'verbose_name': 'কর্মচারীর তথ্য',
                'verbose_name_plural': 'কর্মচারীর তথ্য',
            },
        ),
    ]
