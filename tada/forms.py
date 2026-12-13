from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.forms import inlineformset_factory

from . import data
from .models import Designation, EmployeeProfile, TadaBill, TravelLine

C = {"class": "form-control"}
User = get_user_model()


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="ইউজারনেম",
        widget=forms.TextInput(attrs={**C, "placeholder": "আপনার ইউজারনেম লিখুন", "autofocus": True}),
    )
    password = forms.CharField(
        label="পাসওয়ার্ড",
        widget=forms.PasswordInput(attrs={**C, "placeholder": "পাসওয়ার্ড লিখুন", "id": "id_password"}),
    )


class RegisterForm(UserCreationForm):
    first_name = forms.CharField(
        label="পূর্ণ নাম (সংক্ষিপ্ত)",
        max_length=150,
        required=True,
        widget=forms.TextInput(attrs={**C, "placeholder": "যেমন: মো. করিম উদ্দিন"}),
    )
    email = forms.EmailField(
        label="ইমেইল (ঐচ্ছিক)",
        required=False,
        widget=forms.EmailInput(attrs={**C, "placeholder": "name@example.com"}),
    )

    # ---- কর্মকর্তার তথ্য (বিল ফর্ম অটো-ফিলের জন্য) ----
    name_bn = forms.CharField(label="নাম (বাংলা)", max_length=150, required=False, widget=forms.TextInput(attrs=C))
    name_en = forms.CharField(label="Name (English)", max_length=150, required=False, widget=forms.TextInput(attrs=C))
    designation = forms.ModelChoiceField(
        label="পদবী", queryset=Designation.objects.all(), required=False, widget=forms.Select(attrs=C)
    )
    grade = forms.TypedChoiceField(
        label="বেতন ক্রম/গ্রেড",
        choices=[("", "---------")] + list(data.GRADE_CHOICES),
        coerce=int,
        empty_value=None,
        required=False,
        widget=forms.Select(attrs=C),
    )
    basic_pay = forms.DecimalField(
        label="বর্তমান মূল বেতন", max_digits=12, decimal_places=2, required=False,
        widget=forms.NumberInput(attrs={**C, "step": "0.01"}),
    )
    office_name = forms.CharField(label="দপ্তর/পরিদপ্তরের নাম", max_length=200, required=False, widget=forms.TextInput(attrs=C))
    bank_name = forms.CharField(label="ব্যাংকের নাম", max_length=150, required=False, widget=forms.TextInput(attrs=C))
    branch_name = forms.CharField(label="শাখার নাম", max_length=150, required=False, widget=forms.TextInput(attrs=C))
    account_no = forms.CharField(label="হিসাব নম্বর", max_length=50, required=False, widget=forms.TextInput(attrs=C))

    class Meta:
        model = User
        fields = ("username", "first_name", "email")
        labels = {
            "username": "ইউজারনেম",
        }
        widgets = {
            "username": forms.TextInput(attrs={**C, "placeholder": "যেমন: karim_breb"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].label = "পাসওয়ার্ড"
        self.fields["password1"].widget = forms.PasswordInput(attrs={**C, "placeholder": "পাসওয়ার্ড দিন"})
        self.fields["password2"].label = "পাসওয়ার্ড নিশ্চিত করুন"
        self.fields["password2"].widget = forms.PasswordInput(attrs={**C, "placeholder": "আবার পাসওয়ার্ড লিখুন"})

    def save(self, commit=True):
        user = super().save(commit=commit)
        if commit:
            EmployeeProfile.objects.update_or_create(
                user=user,
                defaults={
                    "name_bn": self.cleaned_data.get("name_bn") or self.cleaned_data.get("first_name") or "",
                    "name_en": self.cleaned_data.get("name_en") or "",
                    "designation": self.cleaned_data.get("designation"),
                    "grade": self.cleaned_data.get("grade"),
                    "basic_pay": self.cleaned_data.get("basic_pay"),
                    "office_name": self.cleaned_data.get("office_name") or "",
                    "bank_name": self.cleaned_data.get("bank_name") or "",
                    "branch_name": self.cleaned_data.get("branch_name") or "",
                    "account_no": self.cleaned_data.get("account_no") or "",
                },
            )
        return user


class BillForm(forms.ModelForm):
    class Meta:
        model = TadaBill
        fields = ["travel_type", "transfer_mode", "family_members", "bill_month", "name_bn", "name_en", "designation", "grade", "basic_pay",
                  "office_name", "bank_name", "branch_name", "account_no",
                  "expensive_place", "days_75", "days_50", "days_special",
                  "special_rate", "mileage_km", "mileage_rate", "luggage_fare",
                  "advance", "other_deduction"]
        widgets = {
            "travel_type": forms.RadioSelect(),
            "transfer_mode": forms.RadioSelect(),
            "family_members": forms.NumberInput(attrs={**C, "min": 0, "max": 3}),
            "bill_month": forms.TextInput(attrs={**C, "placeholder": "June-2023"}),
            "name_bn": forms.TextInput(attrs=C),
            "name_en": forms.TextInput(attrs=C),
            "designation": forms.Select(attrs=C),
            "grade": forms.Select(attrs=C),
            "basic_pay": forms.NumberInput(attrs={**C, "step": "0.01"}),
            "office_name": forms.TextInput(attrs=C),
            "bank_name": forms.TextInput(attrs=C),
            "branch_name": forms.TextInput(attrs=C),
            "account_no": forms.TextInput(attrs=C),
            "expensive_place": forms.CheckboxInput(),
            **{f: forms.NumberInput(attrs={**C, "min": 0}) for f in
               ["days_75", "days_50", "days_special"]},
            **{f: forms.NumberInput(attrs={**C, "step": "0.01", "min": 0}) for f in
               ["special_rate", "mileage_km", "mileage_rate", "luggage_fare",
                "advance", "other_deduction"]},
        }


class LineForm(forms.ModelForm):
    class Meta:
        model = TravelLine
        exclude = ["bill"]
        widgets = {
            "from_place": forms.TextInput(attrs={**C, "autocomplete": "off", "class": "form-control place"}),
            "to_place": forms.TextInput(attrs={**C, "autocomplete": "off", "class": "form-control place"}),
            "dep_date": forms.DateInput(attrs={**C, "type": "date"}, format="%Y-%m-%d"),
            "arr_date": forms.DateInput(attrs={**C, "type": "date"}, format="%Y-%m-%d"),
            "dep_time": forms.TimeInput(attrs={**C, "type": "time"}, format="%H:%M"),
            "arr_time": forms.TimeInput(attrs={**C, "type": "time"}, format="%H:%M"),
            "vehicle": forms.Select(attrs=C),
            "travel_class": forms.Select(attrs=C),
            "trip_factor": forms.Select(attrs=C),
            "distance_km": forms.NumberInput(attrs={**C, "step": "0.01"}),
            "fare_qty": forms.NumberInput(attrs={**C, "min": 0}),
            "fare_amount": forms.NumberInput(attrs={**C, "step": "0.01"}),
            "km_claim": forms.NumberInput(attrs={**C, "step": "0.01"}),
            "da_general_days": forms.NumberInput(attrs={**C, "min": 0, "step": 1}),
            "da_incidental_days": forms.NumberInput(attrs={**C, "min": 0, "step": 1}),
            "luggage_info": forms.TextInput(attrs=C),
            "purpose": forms.TextInput(attrs=C),
        }


def line_formset_class(extra=1):
    """নতুন বিলে extra=1 (একটি ফাঁকা সারি), সম্পাদনায় extra=0 (বাড়তি সারি নয়)"""
    return inlineformset_factory(TadaBill, TravelLine, form=LineForm, extra=extra, can_delete=True)
