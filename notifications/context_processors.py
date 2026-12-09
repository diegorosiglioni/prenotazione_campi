from notifications.services import unread_count


def unread_notifications(request):
    """Number of unread notifications, shown in the menu of every page (RF-38)."""
    user = getattr(request, "user", None)
    if user is None or not user.is_authenticated:
        return {}
    return {"unread_notifications": unread_count(user)}
