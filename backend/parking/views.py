
from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .models import ParkingSlot, ParkingTicket
from .serializers import ParkingSlotSerializer, ParkingTicketSerializer


HOURLY_RATES = {
    "2W": Decimal("10.00"),
    "4W": Decimal("20.00"),
    "HEAVY": Decimal("40.00"),
}

# Smallest suitable spot priority
PARKING_PRIORITY = {
    "2W": ["SMALL", "MEDIUM", "LARGE"],
    "4W": ["MEDIUM", "LARGE"],
    "HEAVY": ["LARGE"],
}


@api_view(["GET"])
def dashboard(request):
    return Response({
        "total_slots": ParkingSlot.objects.count(),
        "occupied_slots": ParkingSlot.objects.filter(
            is_occupied=True
        ).count(),
        "available_slots": ParkingSlot.objects.filter(
            is_occupied=False
        ).count(),
        "active_tickets": ParkingTicket.objects.filter(
            is_active=True
        ).count(),
        "total_revenue": ParkingTicket.objects.filter(
            is_paid=True
        ).aggregate(total=Sum("amount"))["total"] or 0,
    })


@api_view(["GET", "POST"])
def slots(request):

    if request.method == "GET":
        data = ParkingSlotSerializer(
            ParkingSlot.objects.all(), many=True
        ).data
        return Response(data)

    serializer = ParkingSlotSerializer(data=request.data)

    if serializer.is_valid():
        serializer.save()
        return Response(
            serializer.data,
            status=status.HTTP_201_CREATED
        )

    return Response(
        serializer.errors,
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(["GET", "POST"])
def tickets(request):

    # Show tickets
    if request.method == "GET":
        queryset = ParkingTicket.objects.select_related("slot").all()

        active = request.query_params.get("active")

        if active == "true":
            queryset = queryset.filter(is_active=True)

        return Response(
            ParkingTicketSerializer(queryset, many=True).data
        )

    # Validate incoming vehicle details
    serializer = ParkingTicketSerializer(data=request.data)

    if not serializer.is_valid():
        return Response(
            serializer.errors,
            status=status.HTTP_400_BAD_REQUEST
        )

    vehicle_type = serializer.validated_data["vehicle_type"]
    vehicle_number = (
        serializer.validated_data["vehicle_number"]
        .strip()
        .upper()
    )

    vehicle_number = vehicle_number.replace(" ", "").replace("-", "")

    # Find suitable parking spot safely
    with transaction.atomic():

        # Prevent duplicate active vehicle entry
        active_vehicles = ParkingTicket.objects.filter(
            is_active=True
        ).values_list("vehicle_number", flat=True)

        for existing_number in active_vehicles:
            normalized = (
                existing_number.strip()
                .upper()
                .replace(" ", "")
                .replace("-", "")
            )

            if normalized == vehicle_number:
                return Response(
                    {"error": "This vehicle is already parked."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        slot = None

        # Check spots according to vehicle priority
        for slot_type in PARKING_PRIORITY[vehicle_type]:

            slot = (
                ParkingSlot.objects
                .select_for_update()
                .filter(
                    slot_type=slot_type,
                    is_occupied=False
                )
                .order_by("slot_number")
                .first()
            )

            if slot:
                break

        # No suitable spot found
        if not slot:
            return Response(
                {"error": "No suitable parking spot available."},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Generate ticket
        ticket = serializer.save(
            slot=slot,
            vehicle_number=vehicle_number
        )

        # Mark spot occupied
        slot.is_occupied = True
        slot.save(update_fields=["is_occupied"])

    return Response(
        ParkingTicketSerializer(ticket).data,
        status=status.HTTP_201_CREATED
    )


@api_view(["POST"])
def checkout(request, ticket_id):

    with transaction.atomic():

        ticket = (
            ParkingTicket.objects
            .select_for_update()
            .select_related("slot")
            .filter(
                id=ticket_id,
                is_active=True
            )
            .first()
        )

        if not ticket:
            return Response(
                {"error": "Invalid or already used ticket."},
                status=status.HTTP_404_NOT_FOUND
            )

        now = timezone.now()

        elapsed_seconds = max(
            (now - ticket.entry_time).total_seconds(), 0
        )

        hours = max(
            1,
            int((elapsed_seconds + 3599) // 3600)
        )

        # Calculate parking charges
        ticket.amount = (
            HOURLY_RATES[ticket.vehicle_type] * hours
        )

        ticket.exit_time = now
        ticket.is_paid = True
        ticket.is_active = False
        ticket.save()

        # Make parking spot available again
        slot = ParkingSlot.objects.select_for_update().get(
            id=ticket.slot_id
        )

        slot.is_occupied = False
        slot.save(update_fields=["is_occupied"])

    return Response({
        "message": "Checkout completed.",
        "ticket": ParkingTicketSerializer(ticket).data,
        "duration_hours": hours,
        "hourly_rate": str(
            HOURLY_RATES[ticket.vehicle_type]
        ),
    })
