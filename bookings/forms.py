from django import forms
from django.utils.translation import gettext_lazy as _

from accounts.models import User
from bookings.models import ADMIN_REASON_MAX_LENGTH


class MemberChoiceField(forms.ModelChoiceField):
    def label_from_instance(self, obj):
        return f"{obj.last_name} {obj.first_name} ({obj.card_code})"


class AdminBookingForm(forms.Form):
    """The admin books on behalf of an active member, possibly as an offered booking (RF-23, RF-40, RF-41)."""

    member = MemberChoiceField(
        label=_("Tesserato"),
        queryset=User.objects.filter(role=User.Role.MEMBER, is_active=True).order_by(
            "last_name", "first_name", "card_code"
        ),
    )
    offered = forms.BooleanField(label=_("Offerta (gratuita)"), required=False)


class AdminCancelForm(forms.Form):
    """Optional free-text reason of the admin, never translated (RF-18)."""

    reason = forms.CharField(
        label=_("Motivo (facoltativo)"),
        max_length=ADMIN_REASON_MAX_LENGTH,
        required=False,
        help_text=_("Il tesserato lo vede così come è scritto, senza traduzione."),
    )
    # Only in the last 2 hours; both start unchecked (RF-17, decision of 2026-12-09).
    charge = forms.BooleanField(
        label=_("Addebita l'importo"),
        required=False,
        help_text=_("Su una prenotazione già pagata il pagamento copre l'addebito; senza addebito va restituito."),
    )
    strike = forms.BooleanField(label=_("Assegna uno strike"), required=False)
