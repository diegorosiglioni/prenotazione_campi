"""Dates written inside a sentence (RNF-10)."""

from django import template
from django.utils.formats import date_format
from django.utils.translation import get_language

register = template.Library()


@register.filter
def weekday_date(day):
    """Weekday and date for the middle of a sentence: "martedì 03/11/2026", "Tuesday 03/11/2026".

    Django writes Italian weekdays with a capital letter, as at the start of a line; inside a
    sentence Italian writes them in lowercase, English keeps the capital.
    """
    weekday = date_format(day, "l")
    if (get_language() or "").startswith("it"):
        weekday = weekday.lower()
    return f"{weekday} {date_format(day)}"
