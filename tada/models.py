from decimal import Decimal

from django.conf import settings
from django.db import models

from . import data

ZERO = Decimal("0.00")


class Designation(models.Model):
    name_en = models.CharField("পদবী (English)", max_length=100, unique=True)
    name_bn = models.CharField("পদবী (বাংলা)", max_length=100, blank=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "পদবী"
        verbose_name_plural = "পদবী"

    def __str__(self):
        return self.name_en


class OfficeDistance(models.Model):
    OFFICE_TYPES = [("PBS", "পল্লী বিদ্যুৎ সমিতি"), ("SE", "তত্ত্বাবধায়ক প্রকৌশলীর কার্যালয়"),
                    ("OTHER", "অন্যান্য")]
    name = models.CharField("অফিসের নাম", max_length=200, unique=True)
    office_type = models.CharField("ধরন", max_length=10, choices=OFFICE_TYPES, default="PBS")
    distance_km = models.PositiveIntegerField("বাপবিবোর্ড হতে দূরত্ব (কি.মি.)")

    class Meta:
        ordering = ["name"]
        verbose_name = "অফিসের দূরত্ব"
        verbose_name_plural = "অফিসের দূরত্ব"

    def __str__(self):
        return f"{self.name} ({self.distance_km} কি.মি.)"


class EmployeeProfile(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name="profile", verbose_name="ইউজার",
    )
    name_bn = models.CharField("নাম (বাংলা)", max_length=150, blank=True)
    name_en = models.CharField("Name (English)", max_length=150, blank=True)
    designation = models.ForeignKey(
        Designation, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="পদবী"
    )
    grade = models.PositiveSmallIntegerField(
        "বেতন ক্রম/গ্রেড", choices=data.GRADE_CHOICES, null=True, blank=True
    )
    basic_pay = models.DecimalField(
        "বর্তমান মূল বেতন", max_digits=12, decimal_places=2, null=True, blank=True
    )
    office_name = models.CharField("দপ্তর/পরিদপ্তরের নাম", max_length=200, blank=True)
    bank_name = models.CharField("ব্যাংকের নাম", max_length=150, blank=True)
    branch_name = models.CharField("শাখার নাম", max_length=150, blank=True)
    account_no = models.CharField("হিসাব নম্বর", max_length=50, blank=True)

    class Meta:
        verbose_name = "কর্মচারীর তথ্য"
        verbose_name_plural = "কর্মচারীর তথ্য"

    def __str__(self):
        return self.name_en or self.name_bn or self.user.username

    def bill_initial(self):
        fields = ["name_bn", "name_en", "designation", "grade", "basic_pay",
                  "office_name", "bank_name", "branch_name", "account_no"]
        out = {}
        for f in fields:
            val = getattr(self, f)
            if val not in (None, ""):
                out[f] = val
        return out


class TadaBill(models.Model):
    # ---- পাতা ১: কর্মকর্তার তথ্য ----
    bill_month = models.CharField("বিলের মাস", max_length=30, help_text="যেমন: June-2023")
    name_bn = models.CharField("নাম (বাংলা)", max_length=150)
    name_en = models.CharField("Name (English)", max_length=150)
    designation = models.ForeignKey(Designation, on_delete=models.PROTECT, verbose_name="পদবী")
    grade = models.PositiveSmallIntegerField("বেতন ক্রম/গ্রেড", choices=data.GRADE_CHOICES)
    basic_pay = models.DecimalField("বর্তমান মূল বেতন", max_digits=12, decimal_places=2)
    office_name = models.CharField("দপ্তর/পরিদপ্তরের নাম", max_length=200, blank=True)
    bank_name = models.CharField("ব্যাংকের নাম", max_length=150)
    branch_name = models.CharField("শাখার নাম", max_length=150)
    account_no = models.CharField("হিসাব নম্বর", max_length=50)

    # ---- ভ্রমণের ধরন ----
    TRAVEL_TYPES = [("TOUR", "সাধারণ ভ্রমণ/পরিদর্শন"), ("TRANSFER", "বদলিজনিত ভ্রমণ")]
    TRANSFER_MODES = [("SOLO", "একাকী ভ্রমণ"), ("FAMILY", "স-পরিবারে ভ্রমণ")]
    travel_type = models.CharField("ভ্রমণের ধরন", max_length=10, choices=TRAVEL_TYPES, default="TOUR")
    transfer_mode = models.CharField("বদলির ভ্রমণ পদ্ধতি", max_length=10, choices=TRANSFER_MODES, default="SOLO")
    family_members = models.PositiveSmallIntegerField(
        "সহগামী পরিবার সদস্য (স্ত্রীসহ সর্বোচ্চ ৩)", default=0)

    # ---- দৈনিক ভাতা ----
    expensive_place = models.BooleanField("ব্যয়বহুল স্থান (+৩০%)", default=False)
    days_75 = models.PositiveSmallIntegerField("৭৫% হারে দিন", default=0)
    days_50 = models.PositiveSmallIntegerField("৫০% হারে দিন", default=0)
    days_special = models.PositiveSmallIntegerField("বিশেষ হারে দিন", default=0)
    special_rate = models.DecimalField("বিশেষ হার (টাকা)", max_digits=10, decimal_places=2, default=ZERO)

    # ---- অন্যান্য খরচ ----
    mileage_km = models.DecimalField("মাইলেজ (কি.মি.)", max_digits=10, decimal_places=2, default=ZERO)
    mileage_rate = models.DecimalField("মাইলেজ হার (টাকা/কি.মি.)", max_digits=8, decimal_places=2, default=ZERO)
    luggage_fare = models.DecimalField("মালামাল ভাড়া", max_digits=12, decimal_places=2, default=ZERO)
    advance = models.DecimalField("অগ্রীম", max_digits=12, decimal_places=2, default=ZERO)
    other_deduction = models.DecimalField("অন্যান্য কর্তন", max_digits=12, decimal_places=2, default=ZERO)

    # ---- হিসাবকৃত (সংরক্ষিত) ----
    da_base_rate = models.DecimalField(max_digits=10, decimal_places=2, default=ZERO, editable=False)
    transport_total = models.DecimalField(max_digits=12, decimal_places=2, default=ZERO, editable=False)
    mileage_total = models.DecimalField(max_digits=12, decimal_places=2, default=ZERO, editable=False)
    da_total = models.DecimalField(max_digits=12, decimal_places=2, default=ZERO, editable=False)
    gross_total = models.DecimalField(max_digits=12, decimal_places=2, default=ZERO, editable=False)
    net_claim = models.DecimalField(max_digits=12, decimal_places=2, default=ZERO, editable=False)

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="tada_bills", verbose_name="তৈরিকারী",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-id"]
        verbose_name = "TA/DA বিল"
        verbose_name_plural = "TA/DA বিল"

    def __str__(self):
        return f"{self.name_en} - {self.bill_month}"

    # গ্রেড অনুযায়ী দৈনিক ভাতার সাধারণ হার
    @property
    def category(self):
        return data.DA_RATES[self.grade][0]

    def base_da_rate(self):
        rate = data.DA_RATES[self.grade][1]
        if self.expensive_place:
            rate = rate * (1 + data.EXPENSIVE_PLACE_EXTRA)
        return rate.quantize(Decimal("0.01"))

    def days_100_total(self):
        """পাতা ১-এর 'সাধারন' কলামের দিনের যোগফল = ১০০% হারের দিন"""
        return sum((l.da_general_days for l in self.lines.all()), 0) if self.pk else 0

    def da_rows(self):
        """দৈনিক ভাতার টেবিলের সারি: (লেবেল, দিন, হার, টাকা)"""
        base = self.base_da_rate()
        rows = [
            ("১০০% হারে দিনের সংখ্যা", self.days_100_total(), base),
            ("৭৫% হারে দিনের সংখ্যা", self.days_75, base * Decimal("0.75")),
            ("৫০% হারে দিনের সংখ্যা", self.days_50, base * Decimal("0.50")),
            ("বিশেষ হারে দিনের সংখ্যা", self.days_special, self.special_rate),
        ]
        return [(l, d, r.quantize(Decimal("0.01")), (r * d).quantize(Decimal("0.01")))
                for l, d, r in rows]

    @property
    def subtotal(self):
        """পাতা ২-এর 'মোট': ১-৩ নং ক্রমের (যানবাহন ভাড়া + মাইলেজ + দৈনিক ভাতা) যোগফল, মালামাল ভাড়া ছাড়া"""
        return self.transport_total + self.mileage_total + self.da_total

    @property
    def is_transfer(self):
        return self.travel_type == "TRANSFER"

    def transfer_qty(self):
        """বদলিতে ভাড়ার কতগুন: নিজে ১ + সহগামী সদস্য (সর্বোচ্চ ৩ => মোট ৪)"""
        if self.transfer_mode == "FAMILY":
            return 1 + min(self.family_members, data.MAX_FAMILY_MEMBERS)
        return 1

    def transfer_luggage_fare(self):
        solo, fam, rate = data.TRANSFER_LUGGAGE[self.category]
        fixed = fam if self.transfer_mode == "FAMILY" else solo
        # দূরত্ব = ভ্রমণ সারিগুলোর একমুখী দূরত্বের যোগফল (যাত্রা/কতগুন দিয়ে গুণ হয় না)
        dist = sum((l.distance_km for l in self.lines.all()), ZERO)
        return (fixed + dist * rate).quantize(Decimal("0.01"))

    def luggage_formula(self):
        """যেমন: স-পরিবার: 2,400.00 + 122 কি.মি. × 45 = 7,890.00"""
        if not self.is_transfer:
            return ""
        solo, fam, rate = data.TRANSFER_LUGGAGE[self.category]
        fam_mode = self.transfer_mode == "FAMILY"
        dist = sum((l.distance_km for l in self.lines.all()), ZERO)
        return (f"{'স-পরিবার' if fam_mode else 'একাকী'}: {(fam if fam_mode else solo):,.2f} + "
                f"{dist.normalize():f} কি.মি. × {rate.normalize():f} = {self.transfer_luggage_fare():,.2f}")

    def recalc(self, save=True):
        lines = list(self.lines.all()) if self.pk else []
        for l in lines:
            l.compute(self)
            l.save()
        if self.is_transfer:
            self.luggage_fare = self.transfer_luggage_fare()
        self.da_base_rate = self.base_da_rate()
        self.transport_total = sum((l.fare_amount + l.km_claim for l in lines), ZERO)
        self.mileage_total = (self.mileage_km * self.mileage_rate).quantize(Decimal("0.01"))
        self.da_total = sum((r[3] for r in self.da_rows()), ZERO)
        self.gross_total = (self.transport_total + self.mileage_total
                            + self.da_total + self.luggage_fare)
        self.net_claim = self.gross_total - self.advance - self.other_deduction
        if save:
            self.save()


class TravelLine(models.Model):
    VEHICLES = [(v, v) for v in ["Train", "Bus", "Launch/Steamer", "Air", "Car/Microbus",
                                 "CNG/Auto", "Rickshaw", "Own Vehicle", "Office Vehicle", "Other"]]
    CLASSES = [(c, c) for c in ["First Class", "Second Class", "AC", "Non-AC", "Economy",
                                "Business", "Cabin", "Deck", "General"]]

    bill = models.ForeignKey(TadaBill, on_delete=models.CASCADE, related_name="lines")
    from_place = models.CharField("প্রস্থানের স্টেশন", max_length=200)
    dep_date = models.DateField("প্রস্থানের তারিখ")
    dep_time = models.TimeField("প্রস্থানের সময়", null=True, blank=True)
    to_place = models.CharField("আগমনের স্টেশন", max_length=200)
    arr_date = models.DateField("আগমনের তারিখ")
    arr_time = models.TimeField("আগমনের সময়", null=True, blank=True)
    vehicle = models.CharField("যানবাহনের প্রকার", max_length=30, choices=VEHICLES)
    distance_km = models.DecimalField("দুরত্ব কিঃমিঃ হিসাবে (একবার)", max_digits=8, decimal_places=2, default=ZERO)
    travel_class = models.CharField("শ্রেণি", max_length=30, choices=CLASSES, blank=True)
    fare_qty = models.PositiveSmallIntegerField("ভাড়ার কতগুন", default=1)
    fare_amount = models.DecimalField("ভাড়ার পরিমান (টাকায়)", max_digits=12, decimal_places=2, default=ZERO)
    TRIP_FACTORS = [(1, "একবার"), (2, "আসা-যাওয়া (দুইবার)")]
    trip_factor = models.PositiveSmallIntegerField("যাত্রা", choices=TRIP_FACTORS, default=1)
    km_claim = models.DecimalField("কিঃমিঃ খরচ দাবী (স্বয়ংক্রিয়)", max_digits=12, decimal_places=2,
                                   default=ZERO, editable=False)
    da_general_days = models.PositiveSmallIntegerField("দৈনিক ভাতা - সাধারন (দিন)", default=0)
    da_incidental_days = models.PositiveSmallIntegerField("দৈনিক ভাতা - আনুষঙ্গিক (দিন)", default=0)
    luggage_info = models.CharField("মালামাল সংক্রান্ত তথ্য", max_length=200, blank=True)
    purpose = models.CharField("ভ্রমণের উদ্দেশ্য", max_length=300, blank=True)

    def compute(self, bill):
        """কিঃমিঃ খরচ দাবী = দূরত্ব × ক্যাটেগরির হার × যাত্রা × কতগুন"""
        if bill.is_transfer:
            self.fare_qty = bill.transfer_qty()
        rate = data.ta_rate(bill.category, self.distance_km, is_air=(self.vehicle == "Air"))
        self.km_claim = (self.distance_km * rate * self.trip_factor * self.fare_qty).quantize(Decimal("0.01"))
        if bill.is_transfer and not self.luggage_info:
            mode = "স-পরিবার" if bill.transfer_mode == "FAMILY" else "একাকী"
            self.luggage_info = f"বদলি ({mode})"

    class Meta:
        ordering = ["dep_date", "dep_time", "id"]
        verbose_name = "ভ্রমণ সারি"
        verbose_name_plural = "ভ্রমণ সারি"
