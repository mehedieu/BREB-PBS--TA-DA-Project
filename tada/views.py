from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from . import data
from .forms import BillForm, RegisterForm, line_formset_class
from .models import EmployeeProfile, OfficeDistance, TadaBill
from .pdf import _resolve_kalpurush_path, render_report_pdf


def _user_bills_qs(user):
    qs = TadaBill.objects.select_related("designation", "created_by")
    if user.is_staff or user.is_superuser:
        return qs
    return qs.filter(created_by=user)


@login_required
def register_view(request):
    if not (request.user.is_staff or request.user.is_superuser):
        messages.error(request, "শুধুমাত্র অ্যাডমিন নতুন কর্মচারীর আইডি নিবন্ধন করতে পারবেন।")
        return redirect("bill_list")
    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, f"কর্মচারী '{user.username}'-এর অ্যাকাউন্ট সফলভাবে তৈরি হয়েছে।")
            return redirect("register")
    else:
        form = RegisterForm()
    return render(request, "tada/register.html", {"form": form})


@login_required
def bill_list(request):
    q = request.GET.get("q", "").strip()
    bills = _user_bills_qs(request.user)
    if q:
        bills = bills.filter(Q(name_en__icontains=q) | Q(name_bn__icontains=q)
                             | Q(bill_month__icontains=q))
    return render(request, "tada/list.html", {
        "bills": bills,
        "q": q,
        "kalpurush_missing": _resolve_kalpurush_path() is None,
    })


@login_required
def bill_edit(request, pk=None):
    bill = get_object_or_404(_user_bills_qs(request.user), pk=pk) if pk else None
    LineFormSet = line_formset_class(0 if (bill and bill.lines.exists()) else 1)
    if request.method == "POST":
        form = BillForm(request.POST, instance=bill)
        formset = LineFormSet(request.POST, instance=bill or TadaBill())
        if form.is_valid() and formset.is_valid():
            bill = form.save(commit=False)
            if bill.created_by_id is None:
                bill.created_by = request.user
            bill.save()
            formset.instance = bill
            formset.save()
            bill.recalc()
            if not request.user.is_staff and not EmployeeProfile.objects.filter(user=request.user).exists():
                EmployeeProfile.objects.create(
                    user=request.user,
                    name_bn=bill.name_bn,
                    name_en=bill.name_en,
                    designation=bill.designation,
                    grade=bill.grade,
                    basic_pay=bill.basic_pay,
                    office_name=bill.office_name,
                    bank_name=bill.bank_name,
                    branch_name=bill.branch_name,
                    account_no=bill.account_no,
                )
            messages.success(request, "বিল সংরক্ষিত হয়েছে।")
            return redirect("bill_report", pk=bill.pk)
    else:
        initial = {}
        if bill is None:
            try:
                initial = request.user.profile.bill_initial()
            except EmployeeProfile.DoesNotExist:
                pass
        form = BillForm(instance=bill, initial=initial)
        formset = LineFormSet(instance=bill or TadaBill())

    offices = list(OfficeDistance.objects.values("name", "distance_km"))
    ctx = {
        "form": form, "formset": formset, "bill": bill,
        "offices": offices,
        "hq_name": data.HQ_NAME,
        "da_rates": {g: float(r[1]) for g, r in data.DA_RATES.items()},
        "extra_pct": float(data.EXPENSIVE_PLACE_EXTRA),
        "cat_by_grade": {g: r[0] for g, r in data.DA_RATES.items()},
        "ta_rates": {c: {k: float(v) for k, v in r.items()} for c, r in data.TA_RATES.items()},
        "luggage": {c: [float(x) for x in v] for c, v in data.TRANSFER_LUGGAGE.items()},
    }
    return render(request, "tada/form.html", ctx)


@login_required
@require_POST
def bill_delete(request, pk):
    get_object_or_404(_user_bills_qs(request.user), pk=pk).delete()
    messages.success(request, "বিল মুছে ফেলা হয়েছে।")
    return redirect("bill_list")


def _report_context(bill):
    from .bn import taka_in_words
    return {
        "bill": bill,
        "lines": list(bill.lines.all()),
        "da_rows": bill.da_rows(),
        "net_words": taka_in_words(bill.net_claim),
        "gross_words": taka_in_words(bill.gross_total),
    }


@login_required
def bill_report(request, pk):
    bill = get_object_or_404(_user_bills_qs(request.user), pk=pk)
    ctx = _report_context(bill)
    ctx["pdf_mode"] = False
    return render(request, "tada/report.html", ctx)


@login_required
def bill_pdf(request, pk):
    bill = get_object_or_404(_user_bills_qs(request.user), pk=pk)
    ctx = _report_context(bill)
    try:
        pdf_bytes = render_report_pdf(ctx)
    except Exception as exc:  # Playwright/Chromium ইনস্টল না থাকলে
        return HttpResponse(
            "PDF তৈরি করা যায়নি। অনুগ্রহ করে টার্মিনালে চালান: <code>playwright install chromium</code><br>"
            f"ত্রুটি: {exc}<br><a href='/bill/{pk}/report/'>HTML রিপোর্ট দেখুন (Ctrl+P → Save as PDF)</a>",
            status=500)
    resp = HttpResponse(pdf_bytes, content_type="application/pdf")
    fname = f"TADA_{bill.name_en.replace(' ', '_')}_{bill.bill_month}.pdf"
    disp = "attachment" if request.GET.get("download") else "inline"
    resp["Content-Disposition"] = f'{disp}; filename="{fname}"'
    return resp
