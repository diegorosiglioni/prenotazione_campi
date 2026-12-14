"""The text of a notification, written in the active language when it is shown (RNF-02, RNF-10)."""

import datetime
from decimal import Decimal

from django.urls import reverse
from django.utils import formats, timezone
from django.utils.translation import gettext

from bookings.models import Strike, SystemReason
from courts.models import Court
from notifications.models import Notification

K = Notification.Kind


def _court(code):
    return str(Court.Code(code).label)


def _slot(params):
    """Court name, date and time of a booking, in Italian time (RNF-03)."""
    start = timezone.localtime(datetime.datetime.fromisoformat(params["start"]))
    return {
        "court": _court(params["court"]),
        "date": formats.date_format(start),
        "time": formats.time_format(start),
    }


def _date(value):
    return formats.date_format(datetime.date.fromisoformat(value))


def _amount(value):
    return formats.number_format(Decimal(value), 2)


def _booking_created(p):
    if p.get("offered"):
        return gettext("L'admin ti ha offerto %(court)s il %(date)s alle %(time)s: la prenotazione è gratuita.") % _slot(p)
    return gettext("L'admin ha prenotato per te %(court)s il %(date)s alle %(time)s.") % _slot(p)


def _booking_cancelled(p):
    if p.get("reason"):
        # The admin's reason is free text and is never translated (RF-18).
        return gettext(
            "L'admin ha cancellato la tua prenotazione di %(court)s del %(date)s alle %(time)s. Motivo: %(reason)s"
        ) % (_slot(p) | {"reason": p["reason"]})
    return gettext("L'admin ha cancellato la tua prenotazione di %(court)s del %(date)s alle %(time)s.") % _slot(p)


def _booking_system_cancelled(p):
    return gettext(
        "La tua prenotazione di %(court)s del %(date)s alle %(time)s è stata annullata dal sistema. Motivo: %(reason)s."
    ) % (_slot(p) | {"reason": SystemReason(p["reason"]).label})


def _first_strike(p):
    return gettext(
        "Hai ricevuto uno strike (%(kind)s, %(court)s del %(date)s alle %(time)s). "
        "Puoi continuare a prenotare, ma al secondo strike l'account viene bloccato."
    ) % (_slot(p) | {"kind": Strike.Kind(p["strike_kind"]).label})


def _account_blocked(p):
    return gettext(
        "Il tuo account è stato bloccato al secondo strike: puoi accedere ma non prenotare. "
        "Le prenotazioni non ancora iniziate sono state annullate. Contatta l'admin."
    )


def _member_blocked(p):
    return gettext("L'account di %(name)s (%(card_code)s) è stato bloccato al secondo strike.") % p


def _account_unblocked(p):
    return gettext("Il tuo account è stato sbloccato: puoi di nuovo prenotare. Gli strike sono azzerati, il debito resta.")


def _debt_opened(p):
    return gettext(
        "Hai un debito di € %(amount)s per %(court)s del %(date)s alle %(time)s. Si salda in contanti in sede."
    ) % (_slot(p) | {"amount": _amount(p["amount"])})


def _strike_removed(p):
    if p.get("still_blocked"):
        return gettext(
            "Hai saldato il debito di %(court)s del %(date)s alle %(time)s: lo strike collegato è stato rimosso. "
            "L'account resta bloccato finché non lo sblocca l'admin."
        ) % _slot(p)
    return gettext(
        "Hai saldato il debito di %(court)s del %(date)s alle %(time)s: lo strike collegato è stato rimosso."
    ) % _slot(p)


def _card_expiring(p):
    return gettext("La tua tessera scade il %(date)s. Rinnovala in sede per continuare a prenotare.") % {
        "date": _date(p["expiry"])
    }


def _card_expires_today(p):
    return gettext("La tua tessera scade oggi. Rinnovala in sede per continuare a prenotare.")


TEXTS = {
    K.BOOKING_CREATED: _booking_created,
    K.BOOKING_CANCELLED: _booking_cancelled,
    K.BOOKING_SYSTEM_CANCELLED: _booking_system_cancelled,
    K.FIRST_STRIKE: _first_strike,
    K.ACCOUNT_BLOCKED: _account_blocked,
    K.MEMBER_BLOCKED: _member_blocked,
    K.ACCOUNT_UNBLOCKED: _account_unblocked,
    K.DEBT_OPENED: _debt_opened,
    K.STRIKE_REMOVED: _strike_removed,
    K.CARD_EXPIRING: _card_expiring,
    K.CARD_EXPIRES_TODAY: _card_expires_today,
}


def render(notification):
    """The text in the active language; a generic text for a kind this version does not know."""
    text = TEXTS.get(notification.kind)
    if text is None:
        return gettext("Notifica non disponibile.")
    return text(notification.params)


def link(notification):
    """Where the notification leads, if anywhere: the admin's notice opens the blocked member's page."""
    if notification.kind == K.MEMBER_BLOCKED:
        return reverse("staff_user_detail", args=[notification.params["member_id"]])
    return None
