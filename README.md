# TA/DA বিল জেনারেটর (বাপবিবো) — Django + Oracle

ইউজার ইনপুট → Oracle-এ সংরক্ষণ → `Tada_merged` PDF-এর মতো ২ পাতার (A4 Landscape) PDF রিপোর্ট।

## সেটআপ (VS Code টার্মিনাল)
```bash
python -m venv venv
venv\Scripts\activate            # Windows   (Linux/Mac: source venv/bin/activate)
pip install -r requirements.txt
playwright install chromium      # PDF তৈরির জন্য একবারই লাগবে
```

## Oracle ডাটাবেজ
1. `sql/oracle_setup.sql` SYSTEM/SYS দিয়ে চালিয়ে `TADA_USER` তৈরি করুন (DB ক্যারেক্টার সেট AL32UTF8 হতে হবে)।
2. কানেকশন বদলাতে Environment Variable দিন (অথবা `.vscode/launch.json` / `config/settings.py` এডিট করুন):
   `ORACLE_HOST, ORACLE_PORT, ORACLE_SERVICE, ORACLE_USER, ORACLE_PASSWORD`
3. টেবিল তৈরি ও ডিফল্ট ডাটা লোড:
```bash
python manage.py migrate
python manage.py seed_data        # পদবী + ৯১টি অফিসের দূরত্ব
python manage.py createsuperuser  # (ঐচ্ছিক) /admin এর জন্য
python manage.py runserver
```
ব্রাউজারে খুলুন: http://127.0.0.1:8000/

(Oracle ছাড়া দ্রুত টেস্টের জন্য: `set USE_SQLITE=1`)

## ইউজার লগইন প্যানেল
- সাইটে প্রবেশ করলে `/login/` পেজ দেখাবে; নতুন ইউজার `/register/` থেকে অ্যাকাউন্ট তৈরি করতে পারবেন।
- সাধারণ ইউজার শুধু নিজের তৈরি করা বিল দেখতে/সম্পাদনা/PDF করতে পারবেন; Admin/Staff (`is_staff`) ইউজার সব বিল দেখতে পারবেন।

## ব্যবহার
লগইন → নতুন বিল → তথ্য ও ভ্রমণ সারি দিন → সংরক্ষণ → রিপোর্ট পেজ থেকে **PDF ডাউনলোড**।

## ফাইল পরিচিতি
- `tada/data.py` — গ্রেড অনুযায়ী দৈনিক ভাতার হার, ব্যয়বহুল স্থানের +৩০%, অফিস-দূরত্ব তালিকা
- `tada/models.py` — Designation, OfficeDistance, TadaBill, TravelLine
- `tada/templates/tada/report.html` — PDF/রিপোর্ট লেআউট
- `tada/templates/tada/login.html`, `register.html` — ইউজার লগইন ও নিবন্ধন প্যানেল
- `tada/pdf.py` — HTML → PDF (Chromium, বাংলা ফন্ট এমবেডেড)

## ⚠ যাচাই করুন
`data.py`-র হার ও দূরত্ব স্ক্যান করা PDF থেকে টাইপ করা। মূল PDF-এর সাথে মিলিয়ে নিন;
দূরত্ব Admin প্যানেলের "অফিসের দূরত্ব" থেকে এবং দৈনিক ভাতার হার `data.py` থেকে ঠিক করা যাবে।

## Kalpurush ফন্ট
সবচেয়ে সহজ: `python manage.py fetch_kalpurush` (https://www.omicronlab.com/download/fonts/kalpurush.ttf থেকে নামিয়ে সঠিক ফোল্ডারে রাখে)।
ইনপুট ফর্ম ও PDF রিপোর্টের সব বাংলা লেখা Kalpurush ফন্টে দেখানোর ব্যবস্থা আছে। `Kalpurush.ttf` ফাইলটি
`tada/static/tada/fonts/` ফোল্ডারে রাখুন (কম্পিউটারে Kalpurush ইনস্টল থাকলে সেটিও স্বয়ংক্রিয়ভাবে ব্যবহার হবে)।
ফাইল না থাকলে Noto Sans Bengali বিকল্প হিসেবে দেখাবে।

নোট: হাতে ডাউনলোড করা Kalpurush.ttf ফোল্ডারে রাখার পর `python manage.py fetch_kalpurush --repair` চালান — ফন্ট ফাইলের name টেবিলে ত্রুটি থাকলে Chrome ফন্টটি বাতিল করে দিতে পারে।

## ফন্ট নীতি
বাংলা অক্ষর = Kalpurush; ইংরেজি অক্ষর ও ইংরেজি সংখ্যা = Times New Roman (ফর্ম ও PDF উভয়ে)।
