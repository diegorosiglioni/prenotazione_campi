import datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.translation import gettext

from accounts.views import admin_required, member_required
from bookings.calendar import day_grid, visible_day
from bookings.forms import AdminBookingForm, AdminCancelForm
from bookings.models import Booking
from bookings.services.booking import create_booking
from bookings.services.cancellation import (
    admin_can_cancel,
    cancel_booking,
    is_free_cancellation,
    member_can_cancel,
)
from common.clock import now
from common.errors import DomainError
from courts.models import Court


def _parse_date(value):
    try:
        return datetime.date.fromisoformat(value or "")
    except ValueError:
        return None


@login_required
def calendar(request):
    """Day calendar (RF-11). With HTMX only the grid is sent back."""
    day = visible_day(_parse_date(request.GET.get("date")), request.user)
    courts, rows = day_grid(day, request.user)
    context = {
        "day": day,
        "previous_day": visible_day(day - datetime.timedelta(days=1), request.user),
        "next_day": visible_day(day + datetime.timedelta(days=1), request.user),
        "courts": courts,
        "rows": rows,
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

    context = {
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


@admin_required
def staff_booking_detail(request, pk):
    """The admin's page of one booking: details, history and cancellation with an optional reason (RF-17 - RF-20)."""
    queryset = Booking.objects.select_related("member", "court", "created_by", "cancelled_by")
    booking = get_object_or_404(queryset, pk=pk)
    # An empty POST is still a request to cancel: the reason is optional (RF-18).
    form = AdminCancelForm(request.POST if request.method == "POST" else None)
    error = None
    if request.method == "POST" and form.is_valid():
        try:
            cancel_booking(request.user, booking, reason=form.cleaned_data["reason"])
        except DomainError as domain_error:
            error = domain_error.message
        else:
            messages.success(request, gettext("Prenotazione cancellata."))
            return redirect("staff_booking_detail", pk=pk)
    context = {
        "booking": booking,
        "form": form,
        "error": error,
        "can_cancel": admin_can_cancel(booking),
        # Before the last 2 hours the result is "Cancellata", afterwards "Cancellata dall'admin" (RF-17).
        "cancel_status": Booking.Status.CANCELLED if is_free_cancellation(booking) else Booking.Status.ADMIN_CANCELLED,
    }
    return render(request, "bookings/staff/booking_detail.html", context)
