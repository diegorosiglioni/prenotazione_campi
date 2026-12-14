from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from notifications import services, texts
from notifications.models import Notification


@login_required
def notification_list(request):
    """Own notifications, newest first; read ones stay in the history (RF-38)."""
    items = [
        {
            "pk": notification.pk,
            "created_at": notification.created_at,
            "text": texts.render(notification),
            "link": texts.link(notification),
            "is_read": notification.is_read,
        }
        for notification in Notification.objects.filter(user=request.user)
    ]
    return render(request, "notifications/notifications.html", {"items": items})


@login_required
@require_POST
def mark_read(request, pk):
    # Only own notifications: any other one is "not found".
    services.mark_read(get_object_or_404(Notification, pk=pk, user=request.user))
    return redirect("notifications")


@login_required
@require_POST
def mark_all_read(request):
    services.mark_all_read(request.user)
    return redirect("notifications")
