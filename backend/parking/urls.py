from django.urls import path
from . import views

urlpatterns = [
    path("dashboard/", views.dashboard, name="dashboard"),
    path("slots/", views.slots, name="slots"),
    path("tickets/", views.tickets, name="tickets"),
    path("tickets/<int:ticket_id>/checkout/", views.checkout, name="checkout"),
]
