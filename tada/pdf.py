"""HTML রিপোর্ট -> PDF (Playwright/Chromium; বাংলা যুক্তাক্ষর সঠিকভাবে রেন্ডার হয়)

ফন্ট নীতি: বাংলা অক্ষর = Kalpurush, ইংরেজি অক্ষর ও সংখ্যা = Times New Roman
"""
import tempfile
from pathlib import Path

from django.template.loader import render_to_string

FONT_DIR = Path(__file__).resolve().parent / "static" / "tada" / "fonts"
KALPURUSH_PATH = FONT_DIR / "Kalpurush.ttf"            # বাংলার মূল ফন্ট
FALLBACK_FONT_PATH = FONT_DIR / "NotoSansBengali.ttf"  # Kalpurush না থাকলে বিকল্প


def _resolve_kalpurush_path():
    if KALPURUSH_PATH.exists():
        return KALPURUSH_PATH
    lower = FONT_DIR / "kalpurush.ttf"
    return lower if lower.exists() else None


def render_report_pdf(ctx: dict) -> bytes:
    from playwright.sync_api import sync_playwright

    k_path = _resolve_kalpurush_path()
    ctx = {**ctx, "pdf_mode": True,
           "font_uri": FALLBACK_FONT_PATH.as_uri(),
           "kalpurush_uri": k_path.as_uri() if k_path else ""}
    html = render_to_string("tada/report.html", ctx)
    with tempfile.TemporaryDirectory() as tmp:
        html_file = Path(tmp) / "report.html"
        html_file.write_text(html, encoding="utf-8")
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page()
            page.goto(html_file.as_uri())
            page.evaluate("document.fonts.ready")
            pdf = page.pdf(prefer_css_page_size=True, print_background=True)
            browser.close()
    return pdf
