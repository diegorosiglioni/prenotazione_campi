import datetime
from decimal import Decimal
from functools import wraps
from urllib.parse import urlencode

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import views as auth_views
from django.contrib.auth.decorators import login_required
from django.contrib.messages.views import SuccessMessageMixin
from django.core.exceptions import PermissionDenied
from django.http import HttpResponseBadRequest
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.utils import translation
from django.utils.translation import gettext
from django.utils.translation import gettext_lazy as _

from accounts import privacy as retention
from accounts import services
from accounts.forms import (
    LanguageForm,
    LoginForm,
    MemberCreateForm,
    MemberForm,
    PasswordChangeForm,
    TemporaryPasswordForm,
)
from accounts.models import User
from bookings.models import Strike
from bookings.services.payments import open_debts, refunds_due
from bookings.services.sanctions import active_strikes, remove_strike, unblock_member


class LoginView(auth_views.LoginView):
    template_name = "accounts/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True


class PasswordChangeView(SuccessMessageMixin, auth_views.PasswordChangeView):
    template_name = "accounts/password_change.html"
    form_class = PasswordChangeForm
    success_url = reverse_lazy("home")
    success_message = _("Password cambiata.")


@login_required
def home(request):
    """The start page: one big button per sport, opening its calendar; for the admin also the
    calendar of all the courts. A day asked in ?date= (U10) is kept in every link."""
    from bookings.calendar import sports
    from bookings.services.booking import last_bookable_date

    try:
        day = datetime.date.fromisoformat(request.GET.get("date") or "")
    except ValueError:
        day = None
    context = {
        "sports": sports(),
        "query": f"?{urlencode({'date': day.isoformat()})}" if day else "",
        "last_day": None if request.user.is_admin else last_bookable_date(),
    }
    return render(request, "accounts/home.html", context)


@login_required
def account(request):
    """Own data and language; for members also debt, active strikes and block (RF-46, RF-55)."""
    form = LanguageForm(request.POST or None, instance=request.user)
    if request.method == "POST" and form.is_valid():
        form.save()
        # Confirm in the language just chosen.
        translation.activate(request.user.language)
        messages.success(request, gettext("Lingua aggiornata."))
        return redirect("account")
    context = {"form": form}
    if not request.user.is_admin:
        debts = open_debts(request.user)
        context |= {
            "debts": debts,
            "debt_total": sum((amount for _, amount in debts), Decimal("0")),
            "active_strikes": active_strikes(request.user).count(),
        }
    return render(request, "accounts/account.html", context)


def admin_required(view):
    """Admin pages: anonymous users go to the login page, members get 403 (RF-01)."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not request.user.is_admin:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return login_required(wrapper)


def member_required(view):
    """Member pages: anonymous users go to the login page, the admin gets 403 (RF-31)."""

    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if request.user.is_admin:
            raise PermissionDenied
        return view(request, *args, **kwargs)

    return login_required(wrapper)


@admin_required
def staff_user_list(request):
    members = User.objects.filter(role=User.Role.MEMBER).order_by("last_name", "first_name", "card_code")
    return render(request, "accounts/staff/user_list.html", {"members": members})


@admin_required
def staff_user_create(request):
    form = MemberCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        data = {field: form.cleaned_data[field] for field in MemberCreateForm.Meta.fields}
        member = services.create_member(request.user, data, form.cleaned_data["password1"])
        messages.success(request, gettext("Account creato."))
        return redirect("staff_user_detail", pk=member.pk)
    return render(request, "accounts/staff/user_create.html", {"form": form})


@admin_required
def staff_user_detail(request, pk):
    member = get_object_or_404(User, pk=pk, role=User.Role.MEMBER)
    # The form gets its own copy: an invalid form must not change the data shown on the page.
    member_form = MemberForm(instance=User.objects.get(pk=pk))
    password_form = TemporaryPasswordForm()

    if request.method == "POST":
        action = request.POST.get("action")
        if action == "update":
            member_form = MemberForm(request.POST, instance=User.objects.get(pk=pk))
            if member_form.is_valid():
                services.update_member(request.user, member, member_form.cleaned_data)
                messages.success(request, gettext("Dati aggiornati."))
                return redirect("staff_user_detail", pk=pk)
        elif action == "password":
            password_form = TemporaryPasswordForm(request.POST)
            if password_form.is_valid():
                services.set_temporary_password(request.user, member, password_form.cleaned_data["password1"])
                messages.success(request, gettext("Password temporanea assegnata."))
                return redirect("staff_user_detail", pk=pk)
        elif action == "deactivate":
            services.deactivate_member(request.user, member)
            messages.success(request, gettext("Account disattivato."))
            return redirect("staff_user_detail", pk=pk)
        elif action == "reactivate":
            services.reactivate_member(request.user, member)
            messages.success(request, gettext("Account riattivato."))
            return redirect("staff_user_detail", pk=pk)
        elif action == "remove_strike":
            strike_id = request.POST.get("strike", "")
            if not strike_id.isdigit():
                return HttpResponseBadRequest()
            strike = get_object_or_404(Strike, pk=strike_id, member=member)
            remove_strike(request.user, strike)
            messages.success(request, gettext("Strike rimosso."))
            return redirect("staff_user_detail", pk=pk)
        elif action == "unblock":
            unblock_member(request.user, member)
            messages.success(request, gettext("Account sbloccato."))
            return redirect("staff_user_detail", pk=pk)
        else:
            return HttpResponseBadRequest()

    debts = open_debts(member)
    context = {
        "member": member,
        "member_form": member_form,
        "password_form": password_form,
        # The member's history, cancelled bookings included (RF-20).
        "bookings": member.bookings.select_related("court").order_by("-start"),
        "debts": debts,
        "debt_total": sum((amount for _, amount in debts), Decimal("0")),
        "refunds": refunds_due(member),
        "strikes": member.strikes.select_related("booking__court").order_by("-created_at", "-pk"),
    }
    return render(request, "accounts/staff/user_detail.html", context)


def privacy(request):
    """The privacy notice, open to everyone (RNF-06). Periods come from the purge's own settings."""
    return render(
        request,
        "privacy.html",
        {
            "owner": settings.PRIVACY_OWNER,
            "contact": settings.PRIVACY_CONTACT,
            "notice_date": retention.PRIVACY_NOTICE_DATE,
            "login_hours": retention.LOGIN_ATTEMPT_HOURS,
            "notification_months": retention.NOTIFICATION_MONTHS,
            "history_months": retention.HISTORY_MONTHS,
            "card_months": retention.CARD_EXPIRED_MONTHS,
            "session_minutes": settings.SESSION_COOKIE_AGE // 60,
        },
    )
