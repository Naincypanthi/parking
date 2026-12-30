
from django.contrib import admin
from .models import ParkingSlot, ParkingTicket


@admin.register(ParkingSlot)
class ParkingSlotAdmin(admin.ModelAdmin):

    list_display = (
        "slot_number",
        "slot_type",
        "is_occupied"
    )

    list_filter = (
        "slot_type",
        "is_occupied"
    )

    search_fields = ("slot_number",)


@admin.register(ParkingTicket)
class ParkingTicketAdmin(admin.ModelAdmin):

    list_display = (
        "ticket_number",
        "owner_name",
        "vehicle_number",
        "vehicle_type",
        "slot",
        "entry_time",
        "is_active",
        "amount",
        "is_paid"
    )

    list_filter = (
        "vehicle_type",
        "is_active",
        "is_paid"
    )

    search_fields = (
        "ticket_number",
        "owner_name",
        "vehicle_number"
    )

    readonly_fields = (
        "ticket_number",
        "entry_time",
        "exit_time",
        "amount"
    )
