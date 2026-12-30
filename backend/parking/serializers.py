from rest_framework import serializers
from .models import ParkingSlot, ParkingTicket


class ParkingSlotSerializer(serializers.ModelSerializer):
    class Meta:
        model = ParkingSlot
        fields = [
            "id",
            "slot_number",
            "slot_type",
            "is_occupied"
        ]


class ParkingTicketSerializer(serializers.ModelSerializer):

    slot_number = serializers.CharField(
        source="slot.slot_number",
        read_only=True
    )

    vehicle_type_display = serializers.CharField(
        source="get_vehicle_type_display",
        read_only=True
    )

    class Meta:
        model = ParkingTicket

        fields = [
            "id",
            "ticket_number",
            "owner_name",
            "vehicle_number",
            "vehicle_type",
            "vehicle_type_display",
            "slot",
            "slot_number",
            "entry_time",
            "exit_time",
            "amount",
            "is_paid",
            "is_active"
        ]

        read_only_fields = [
            "ticket_number",
            "slot",
            "entry_time",
            "exit_time",
            "amount",
            "is_paid",
            "is_active"
        ]