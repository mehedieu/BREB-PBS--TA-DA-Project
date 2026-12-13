from django.core.management.base import BaseCommand

from tada import data
from tada.models import Designation, OfficeDistance


class Command(BaseCommand):
    help = "পদবী ও অফিস-দূরত্বের ডিফল্ট তথ্য লোড করে (বারবার চালালেও সমস্যা নেই)"

    def handle(self, *args, **opts):
        for en, bn in data.DESIGNATIONS:
            Designation.objects.update_or_create(name_en=en, defaults={"name_bn": bn})
        for name, km in data.PBS_DISTANCES:
            OfficeDistance.objects.update_or_create(name=name, defaults={"office_type": "PBS", "distance_km": km})
        for name, km in data.SE_DISTANCES:
            OfficeDistance.objects.update_or_create(name=name, defaults={"office_type": "SE", "distance_km": km})
        self.stdout.write(self.style.SUCCESS(
            f"পদবী: {Designation.objects.count()}, অফিস: {OfficeDistance.objects.count()} টি লোড হয়েছে"))
