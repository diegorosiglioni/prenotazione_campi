from bookings.services.outcomes import to_close_count


def to_close(request):
    """Number of bookings to close, in the admin menu of every page (Funzioni admin, punto 4)."""
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated or not user.is_admin:
        return {}
    return {"to_close_count": to_close_count()}
