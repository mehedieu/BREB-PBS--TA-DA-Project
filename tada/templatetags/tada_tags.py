from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def money(value):
    """9500 -> 9,500.00  (নমুনা PDF-এর মতো)"""
    try:
        return f"{Decimal(value):,.2f}"
    except Exception:
        return ""


@register.filter
def dmy(value):
    return value.strftime("%d-%b-%y") if value else ""


@register.filter
def hm(value):
    return value.strftime("%H:%M") if value else ""


@register.filter
def money_blank(value):
    """শূন্য হলে ফাঁকা (নমুনা PDF-এর মতো)"""
    try:
        return f"{Decimal(value):,.2f}" if Decimal(value) != 0 else ""
    except Exception:
        return ""


@register.filter
def num(value):
    """5.00 -> 5 ; 2.50 -> 2.5"""
    try:
        d = Decimal(value)
        return str(int(d)) if d == d.to_integral() else f"{d.normalize():f}"
    except Exception:
        return ""
