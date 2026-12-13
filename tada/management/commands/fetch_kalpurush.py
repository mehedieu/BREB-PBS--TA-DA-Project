import urllib.request

from django.core.management.base import BaseCommand, CommandError

from tada.pdf import KALPURUSH_PATH

URL = "https://www.omicronlab.com/download/fonts/kalpurush.ttf"


def repair_name_table(path):
    """ফন্ট ফাইলের name টেবিলে ত্রুটি থাকলে Chrome/Chromium ফন্টটি বাতিল করে দেয়;
    ত্রুটিপূর্ণ রেকর্ড বাদ দিয়ে ফাইলটি ঠিক করা হয়।"""
    from fontTools.ttLib import TTFont
    from fontTools.ttLib.tables._n_a_m_e import NameRecord

    font = TTFont(str(path))
    name = font["name"]
    good = []
    for r in name.names:
        try:
            s = r.toUnicode()
        except Exception:
            continue
        if r.nameID <= 7 and (r.platformID, r.platEncID, r.langID) in ((3, 1, 0x409), (1, 0, 0)) and len(s) < 250:
            good.append(r)
    have = {(r.platformID, r.nameID) for r in good}
    for nid, val in {1: "Kalpurush", 2: "Regular", 3: "Kalpurush Regular", 4: "Kalpurush", 5: "Version 1.00", 6: "Kalpurush"}.items():
        if (3, nid) not in have:
            r = NameRecord()
            r.nameID, r.platformID, r.platEncID, r.langID = nid, 3, 1, 0x409
            r.string = val.encode("utf_16_be")
            good.append(r)
    name.names = good
    font.save(str(path))


class Command(BaseCommand):
    help = "OmicronLab থেকে Kalpurush.ttf ডাউনলোড করে ঠিক করে tada/static/tada/fonts/ এ রাখে"

    def add_arguments(self, parser):
        parser.add_argument("--repair", action="store_true", help="হাতে বসানো Kalpurush.ttf শুধু ঠিক করুন (ডাউনলোড ছাড়া)")

    def handle(self, *args, **opts):
        if opts["repair"]:
            if not KALPURUSH_PATH.exists():
                raise CommandError(f"{KALPURUSH_PATH} পাওয়া যায়নি")
            repair_name_table(KALPURUSH_PATH)
            self.stdout.write(self.style.SUCCESS("Kalpurush.ttf ঠিক করা হয়েছে"))
            return
        self.stdout.write(f"ডাউনলোড হচ্ছে: {URL}")
        try:
            req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
            data = urllib.request.urlopen(req, timeout=60).read()
        except Exception as exc:
            raise CommandError(
                f"ডাউনলোড ব্যর্থ: {exc}\n"
                f"ব্রাউজারে লিংকটি খুলে ফাইলটি {KALPURUSH_PATH} এ রাখুন, তারপর `python manage.py fetch_kalpurush --repair` চালান।"
            )
        if data[:4] not in (b"\x00\x01\x00\x00", b"true", b"OTTO"):
            raise CommandError("ডাউনলোড করা ফাইলটি ফন্ট বলে মনে হচ্ছে না।")
        KALPURUSH_PATH.write_bytes(data)
        repair_name_table(KALPURUSH_PATH)
        self.stdout.write(self.style.SUCCESS(f"Kalpurush.ttf সংরক্ষিত ও ঠিক করা হয়েছে: {KALPURUSH_PATH}"))
