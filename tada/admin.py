from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from .models import Designation, EmployeeProfile, OfficeDistance, TadaBill, TravelLine

User = get_user_model()


class EmployeeProfileInline(admin.StackedInline):
    model = EmployeeProfile
    can_delete = False
    verbose_name_plural = "কর্মচারীর তথ্য (বিল অটো-ফিল)"


try:
    admin.site.unregister(User)
except admin.sites.NotRegistered:
    pass


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    inlines = [EmployeeProfileInline]


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ("user", "name_en", "name_bn", "designation", "grade", "office_name")
    search_fields = ("user__username", "name_en", "name_bn", "office_name")


class LineInline(admin.TabularInline):
    model = TravelLine
    extra = 0


@admin.register(TadaBill)
class TadaBillAdmin(admin.ModelAdmin):
    list_display = ("name_en", "designation", "grade", "bill_month", "net_claim", "created_by")
    list_filter = ("grade", "travel_type", "created_by")
    search_fields = ("name_en", "name_bn", "bill_month")
    inlines = [LineInline]


@admin.register(Designation)
class DesignationAdmin(admin.ModelAdmin):
    list_display = ("name_en", "name_bn")


@admin.register(OfficeDistance)
class OfficeDistanceAdmin(admin.ModelAdmin):
    list_display = ("name", "office_type", "distance_km")
    list_filter = ("office_type",)
    search_fields = ("name",)
