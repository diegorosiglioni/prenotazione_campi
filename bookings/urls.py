from django.urls import path

from bookings import views

urlpatterns = [
    path("calendar/", views.calendar, name="calendar"),
    path("calendar/<slug:sport>/", views.sport_calendar, name="sport_calendar"),
    path("book/", views.book, name="book"),
    path("bookings/", views.my_bookings, name="my_bookings"),
    path("bookings/<int:pk>/cancel/", views.cancel, name="cancel_booking"),
    path("staff/bookings/<int:pk>/", views.staff_booking_detail, name="staff_booking_detail"),
    path("staff/to-close/", views.staff_to_close, name="staff_to_close"),
    path("staff/money/", views.staff_money, name="staff_money"),
    path("staff/takings/", views.staff_takings, name="staff_takings"),
]
