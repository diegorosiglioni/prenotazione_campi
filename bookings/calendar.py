"""The day grid of the calendar (RF-11): one column per court, one row every 15 minutes.

Bookings, blocks and stretches where nothing can start are drawn as one cell as tall as they
last (`rowspan`, F12); a member sees the past hours of today folded into one row (F1).
"""

import datetime
from dataclasses import dataclass
from urllib.parse import urlencode

from django.urls import reverse
from django.utils import timezone

from bookings.models import Booking
from bookings.services.booking import CLOSING_TIME, OPENING_TIME, STEP_MINUTES, last_bookable_date, today
from common.clock import now
from courts.models import Court, CourtBlock, CourtType

STEP = datetime.timedelta(minutes=STEP_MINUTES)

# States that form one block when they follow each other in a column.
MERGED_STATES = ("booked", "blocked", "past", "unavailable")


@dataclass
class Cell:
    # "free" (a slot can start here), "unavailable" (free, but no slot fits),
    # "booked", "blocked" or "past".
    state: str
    court: Court
    start: datetime.datetime
    end: datetime.datetime
    booking: Booking | None = None
    own: bool = False  # the booking belongs to the viewer
    url: str = ""  # link to the summary of the slot starting here
    rows: int = 1  # how many rows the cell covers

    def key(self):
        """Cells with the same key, one under the other, become one block."""
        if self.state == "booked":
            return ("booked", self.booking.pk)
        if self.state in MERGED_STATES:
            return (self.state,)
        return None


def visible_day(day, viewer):
    """Members see from today to the last bookable day (RF-08); the admin sees any day."""
    if day is None:
        return today()
    if viewer.is_admin:
        return day
    return min(max(day, today()), last_bookable_date())


def slot_label(court_type):
    """The length of a slot as on the court signs: "1 h", "1 h 30" (F5)."""
    hours, minutes = divmod(court_type.slot_minutes, 60)
    parts = [f"{hours} h"] if hours else []
    if minutes:
        parts.append(f"{minutes:02d}" if hours else f"{minutes} min")
    return " ".join(parts)


def sports():
    """The four sports, in the order of the courts, with what the home and the calendars show:
    name, slot length, price and how many active courts (two for tennis)."""
    result = []
    for court_type in CourtType.objects.order_by("pk"):
        count = court_type.courts.filter(is_active=True).count()
        if count:
            court_type.slot_label = slot_label(court_type)
            court_type.court_count = count
            result.append(court_type)
    return result


def day_grid(day, viewer, sport=None):
    """Return the active courts, the rows of `day` and the folded past rows (or None).

    With `sport` (a court type code) only that sport's courts are shown: one for football,
    basketball and bocce, both courts for tennis. Without it, every court (the admin's grid).

    Each row has a time, `hour` (a whole hour, F40) and the cells that start in that row;
    a cell covering more rows is left out of the rows below it.
    """
    courts = Court.objects.filter(is_active=True).select_related("court_type")
    if sport is not None:
        courts = courts.filter(court_type__code=sport)
    courts = list(courts)
    for court in courts:
        court.slot_label = slot_label(court.court_type)
    opening = timezone.make_aware(datetime.datetime.combine(day, OPENING_TIME))
    closing = timezone.make_aware(datetime.datetime.combine(day, CLOSING_TIME))
    bookings = Booking.objects.filter(
        court__in=courts, status__in=Booking.OCCUPYING_STATUSES, start__lt=closing, end__gt=opening
    ).select_related("member")
    blocks = CourtBlock.objects.filter(court__in=courts, start__lt=closing, end__gt=opening)
    bookings_by_court = {court.pk: [] for court in courts}
    blocks_by_court = {court.pk: [] for court in courts}
    for booking in bookings:
        bookings_by_court[booking.court_id].append(booking)
    for block in blocks:
        blocks_by_court[block.court_id].append(block)

    times = []
    time = opening
    while time < closing:
        times.append(time)
        time += STEP

    can_link = viewer.is_admin or day <= last_bookable_date()
    current = now()
    # Members cannot do anything with the past: today's finished quarters become one row (F1).
    # The quarter under way stays, so that a booking ending in it is still seen (final review D5).
    hidden = 0 if viewer.is_admin else sum(1 for time in times if time + STEP <= current)
    folded = {"start": times[0], "end": times[hidden - 1] + STEP} if hidden else None

    rows = [{"time": time, "hour": time.minute == 0, "cells": []} for time in times[hidden:]]
    for court in courts:
        column = [
            _cell(court, time, closing, current, viewer, can_link, bookings_by_court[court.pk], blocks_by_court[court.pk])
            for time in times[hidden:]
        ]
        for index, cell in _merge(column):
            rows[index]["cells"].append(cell)
    return courts, rows, folded


def _merge(column):
    """Yield (row index, cell) for each block of the column, with `rows` and `end` of the whole block."""
    index = 0
    while index < len(column):
        cell = column[index]
        length = 1
        if cell.key() is not None:
            while index + length < len(column) and column[index + length].key() == cell.key():
                length += 1
        cell.rows = length
        if cell.state != "booked":
            cell.end = column[index + length - 1].end
        yield index, cell
        index += length


def _overlaps(items, start, end):
    return any(item.start < end and item.end > start for item in items)


def _cell(court, time, closing, current, viewer, can_link, bookings, blocks):
    for booking in bookings:
        if booking.start <= time < booking.end:
            own = booking.member_id == viewer.pk
            return Cell("booked", court, booking.start, booking.end, booking=booking, own=own)
    if _overlaps(blocks, time, time + STEP):
        return Cell("blocked", court, time, time + STEP)
    if time <= current:
        return Cell("past", court, time, time + STEP)
    end = time + court.court_type.slot_length
    fits = end <= closing and not _overlaps(bookings, time, end) and not _overlaps(blocks, time, end)
    if not (fits and can_link):
        return Cell("unavailable", court, time, time + STEP)
    query = urlencode({"court": court.code, "date": time.date().isoformat(), "time": time.strftime("%H:%M")})
    return Cell("free", court, time, end, url=f"{reverse('book')}?{query}")
