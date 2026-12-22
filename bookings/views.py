import datetime
from decimal import Decimal

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404, HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext, gettext_lazy

from accounts.views import admin_required, member_required
from bookings.calendar import day_grid, sports, visible_day
from bookings.forms import AdminBookingForm, AdminCancelForm
from bookings.models import Booking
from bookings.services.booking import create_booking, last_bookable_date, today
from bookings.services.cancellation import (
    admin_can_cancel,
    cancel_booking,
    is_free_cancellation,
    member_can_cancel,
)
from bookings.services.outcomes import (
    OUTCOME_STATUSES,
    allowed_corrections,
    allowed_outcomes,
    bookings_to_close,
    correct_outcome,
    set_outcome,
)
from bookings.services.payments import (
    all_open_debts,
    all_refunds_due,
    booking_debt,
    daily_takings,
    member_debt,
    refund_amount,
    register_refund,
    register_settlement,
)
from common.clock import now
from common.errors import DomainError
from courts.models import Court


def _parse_date(value: str | None) -> datetime.date | None:
    """The date of a ?date= parameter, or None when it is missing or invalid.

    The first and last dates Python knows have no day before or after them, which the pages
    link to: they count as invalid, instead of ending in a server error.
    """
    try:
        day = datetime.date.fromisoformat(value or "")
    except ValueError:
        return None
    return day if datetime.date.min < day < datetime.date.max else None


# How many days the strip of days above the calendar shows (today and the next 14, RF-08).
STRIP_DAYS = 15


@admin_required
def calendar(request):
    """All the courts in one grid (RF-11): the admin's general calendar.

    Members never see it, also when they type its address: they book from the calendar of each
    sport. The check is here, on the server, for the full page and for the HTMX grid alike.
    """
    return _calendar_page(request, None)


@login_required
def sport_calendar(request, sport):
    """The calendar of one sport: its court, or both courts for tennis; booked from here (RF-11)."""
    chosen = next((item for item in sports() if item.code == sport), None)
    if chosen is None:
        raise Http404
    return _calendar_page(request, chosen)


def _calendar_page(request, sport):
    """Day calendar of every court or of one sport. With HTMX only the grid is sent back.

    A member asking for a day outside the window sees the nearest day it allows, with a notice
    saying so (RF-08, F3).
    """
    user = request.user
    asked = _parse_date(request.GET.get("date"))
    day = visible_day(asked, user)
    courts, rows, folded = day_grid(day, user, sport.code if sport else None)
    first_day = today()
    last_day = None if user.is_admin else last_bookable_date()
    corrected = None
    if asked is not None and asked != day:
        corrected = "too_far" if asked > day else "past"
    calendar_url = reverse("sport_calendar", args=[sport.code]) if sport else reverse("calendar")
    strip_end = last_day or first_day + datetime.timedelta(days=STRIP_DAYS - 1)
    strip = [first_day + datetime.timedelta(days=offset) for offset in range((strip_end - first_day).days + 1)]
    context = {
        "day": day,
        "today": first_day,
        "tomorrow": first_day + datetime.timedelta(days=1),
        "last_day": last_day,
        "corrected": corrected,
        "previous_day": visible_day(day - datetime.timedelta(days=1), user),
        "next_day": visible_day(day + datetime.timedelta(days=1), user),
        "courts": courts,
        "rows": rows,
        "folded": folded,
        "sport": sport,
        "sports": sports(),
        "calendar_url": calendar_url,
        "strip": strip,
    }
    template = "bookings/_calendar.html" if request.headers.get("HX-Request") else "bookings/calendar.html"
    return render(request, template, context)


def _requested_slot(request):
    """Court and start from the query string, in Italian time; 404 if they make no sense."""
    court = get_object_or_404(Court.objects.select_related("court_type"), code=request.GET.get("court"), is_active=True)
    day = _parse_date(request.GET.get("date"))
    try:
        time = datetime.time.fromisoformat(request.GET.get("time") or "")
    except ValueError:
        time = None
    if day is None or time is None:
        raise Http404
    return court, timezone.make_aware(datetime.datetime.combine(day, time))


@login_required
def book(request):
    """Summary before confirming (RF-42); on confirmation, create the booking or show the broken rule (RF-43)."""
    court, start = _requested_slot(request)
    user = request.user
    form = AdminBookingForm(request.POST or None) if user.is_admin else None
    error = None

    if request.method == "POST" and (form is None or form.is_valid()):
        member = form.cleaned_data["member"] if form else user
        offered = form.cleaned_data["offered"] if form else False
        try:
            create_booking(user, member, court, start, offered=offered)
        except DomainError as domain_error:
            error = domain_error.message
        else:
            messages.success(request, gettext("Prenotazione confermata."))
            if user.is_admin:
                return redirect(f"{reverse('calendar')}?date={timezone.localtime(start).date().isoformat()}")
            return redirect("my_bookings")

    # Back to the calendar it came from: the general one for the admin, the sport's for a member.
    back = reverse("calendar") if user.is_admin else reverse("sport_calendar", args=[court.court_type.code])
    context = {
        "back_url": f"{back}?date={timezone.localtime(start).date().isoformat()}",
        "court": court,
        "start": start,
        "end": start + court.court_type.slot_length,
        "price": court.court_type.price,
        "form": form,
        "error": error,
    }
    return render(request, "bookings/confirm.html", context)


@member_required
def my_bookings(request):
    """The member's own bookings, upcoming and past, with status and price (RF-12, RF-20)."""
    bookings = Booking.objects.filter(member=request.user).select_related("court")
    current = now()
    upcoming = list(bookings.filter(end__gt=current).order_by("start"))
    for booking in upcoming:
        # "Cancella" while allowed; a disabled button with the reason in the last 2 hours (RF-15, RF-16).
        booking.can_cancel = member_can_cancel(booking)
        booking.too_late = booking.status in Booking.ACTIVE_STATUSES and not booking.can_cancel
    context = {
        "upcoming": upcoming,
        "past": bookings.filter(end__lte=current).order_by("-start"),
    }
    return render(request, "bookings/my_bookings.html", context)


@member_required
def cancel(request, pk):
    """The member confirms the cancellation of an own booking (RF-15); the rule shows if it is too late (RF-16)."""
    booking = get_object_or_404(Booking.objects.select_related("court"), pk=pk, member=request.user)
    error = None
    if request.method == "POST":
        try:
            cancel_booking(request.user, booking)
        except DomainError as domain_error:
            error = domain_error.message
        else:
            messages.success(request, gettext("Prenotazione cancellata."))
            return redirect("my_bookings")
    elif not member_can_cancel(booking):
        error = gettext("Questa prenotazione non si può cancellare dal sito.")
    context = {"booking": booking, "can_cancel": member_can_cancel(booking), "error": error}
    return render(request, "bookings/cancel.html", context)


def _cancel_choices(booking):
    """Which of charge and strike the admin may choose now (RF-17): only in the last 2 hours, no charge on offered."""
    late = admin_can_cancel(booking) and not is_free_cancellation(booking)
    return {"charge": late and booking.status != Booking.Status.OFFERED, "strike": late}


class SuspiciousRequest(Exception):
    """A request the pages never send: answered with 400."""


def _requested_outcome(request):
    status = request.POST.get("status")
    if status not in OUTCOME_STATUSES:
        raise SuspiciousRequest
    return status


@admin_required
def staff_booking_detail(request, pk):
    """The admin's page of one booking: outcome, money, strike, history and cancellation (RF-17 - RF-25, RF-48 - RF-54)."""
    queryset = Booking.objects.select_related("member", "court", "created_by", "cancelled_by", "outcome_by")
    booking = get_object_or_404(queryset, pk=pk)
    user = request.user
    cancel_form = AdminCancelForm()
    error = None

    if request.method == "POST":
        action = request.POST.get("action")
        try:
            if action == "cancel":
                cancel_form = AdminCancelForm(request.POST)
                if cancel_form.is_valid():
                    # Choices that do not apply (an old page, a hand-made request) are ignored.
                    choices = _cancel_choices(booking)
                    data = cancel_form.cleaned_data
                    cancel_booking(
                        user,
                        booking,
                        reason=data["reason"],
                        charge=data["charge"] and choices["charge"],
                        strike=data["strike"] and choices["strike"],
                    )
                    messages.success(request, gettext("Prenotazione cancellata."))
                    return redirect("staff_booking_detail", pk=pk)
            elif action == "outcome":
                set_outcome(user, booking, _requested_outcome(request))
                messages.success(request, gettext("Esito registrato."))
                return redirect("staff_booking_detail", pk=pk)
            elif action == "correct":
                correct_outcome(user, booking, _requested_outcome(request))
                messages.success(request, gettext("Esito corretto."))
                return redirect("staff_booking_detail", pk=pk)
            elif action == "settle":
                register_settlement(user, booking)
                messages.success(request, gettext("Saldo registrato."))
                return redirect("staff_booking_detail", pk=pk)
            elif action == "refund":
                register_refund(user, booking)
                messages.success(request, gettext("Rimborso registrato."))
                return redirect("staff_booking_detail", pk=pk)
            else:
                return HttpResponseBadRequest()
        except SuspiciousRequest:
            return HttpResponseBadRequest()
        except DomainError as domain_error:
            error = domain_error.message
        booking = get_object_or_404(queryset, pk=pk)

    booked = booking.status == Booking.Status.BOOKED
    allowed = allowed_outcomes(booking)
    context = {
        "booking": booking,
        "form": cancel_form,
        "error": error,
        # Debt of the member in evidence, to collect it before entering (RF-53).
        "member_debt": member_debt(booking.member),
        "outcome_buttons": (
            [(status, Booking.Status(status).label, status in allowed) for status in OUTCOME_STATUSES] if booked else []
        ),
        "outcome_too_early": booked and len(allowed) < len(OUTCOME_STATUSES),
        "corrections": [(status, Booking.Status(status).label) for status in allowed_corrections(booking)],
        "movements": booking.movements.all(),
        "strikes": booking.strikes.all(),
        "debt": booking_debt(booking),
        "refund": refund_amount(booking),
        "can_cancel": admin_can_cancel(booking),
        "cancel_choices": _cancel_choices(booking),
        # Before the last 2 hours the result is "Cancellata", afterwards "Cancellata dall'admin" (RF-17).
        "cancel_status": Booking.Status.CANCELLED if is_free_cancellation(booking) else Booking.Status.ADMIN_CANCELLED,
    }
    return render(request, "bookings/staff/booking_detail.html", context)


@admin_required
def staff_to_close(request):
    """Ended bookings without an outcome; the outcome is set from the booking page (Funzioni admin, punto 4)."""
    return render(request, "bookings/staff/to_close.html", {"bookings": bookings_to_close()})


# Money actions of the "Debiti e rimborsi" page: service and message.
MONEY_ACTIONS = {
    "settle": (register_settlement, gettext_lazy("Saldo registrato.")),
    "refund": (register_refund, gettext_lazy("Rimborso registrato.")),
}


@admin_required
def staff_money(request):
    """Open debts and refunds of every member, settled or refunded from here (Funzioni admin, punto 8; RF-54, RF-48)."""
    error = None
    if request.method == "POST":
        action = MONEY_ACTIONS.get(request.POST.get("action"))
        try:
            booking_id = int(request.POST.get("booking", ""))
        except ValueError:
            booking_id = None
        if action is None or booking_id is None:
            return HttpResponseBadRequest()
        service, message = action
        booking = get_object_or_404(Booking, pk=booking_id)
        try:
            service(request.user, booking)
        except DomainError as domain_error:
            error = domain_error.message
        else:
            messages.success(request, message)
            return redirect("staff_money")

    debts = all_open_debts()
    refunds = all_refunds_due()
    context = {
        "error": error,
        "debts": debts,
        "debt_total": sum((amount for _, amount in debts), Decimal("0")),
        "refunds": refunds,
        "refund_total": sum((amount for _, amount in refunds), Decimal("0")),
    }
    return render(request, "bookings/staff/money.html", context)


@admin_required
def staff_takings(request):
    """Cash of one Italian day, today unless ?date= names another (Funzioni admin, punto 11; RF-56)."""
    day = _parse_date(request.GET.get("date")) or today()
    context = {
        "day": day,
        "previous_day": day - datetime.timedelta(days=1),
        "next_day": day + datetime.timedelta(days=1),
        "takings": daily_takings(day),
    }
    return render(request, "bookings/staff/takings.html", context)
