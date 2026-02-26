from django.urls import path

from . import views

urlpatterns = [
    path("", views.root, name="root"),
    path("health", views.health, name="health"),
    path("today", views.today, name="today"),
    path("convert/gregorian-to-shamsi", views.convert_gregorian_to_shamsi, name="g_to_s"),
    path("convert/shamsi-to-gregorian", views.convert_shamsi_to_gregorian, name="s_to_g"),
    path("convert/gregorian-to-jalali", views.convert_gregorian_to_jalali, name="g_to_j"),
    path("convert/jalali-to-gregorian", views.convert_jalali_to_gregorian, name="j_to_g"),
    path("holidays/", views.holiday_list, name="holiday-list"),
    path("day-info/", views.day_info, name="day-info"),
]
