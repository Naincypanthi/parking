from django.db import models
from django.utils import timezone
import uuid


class ParkingSlot(models.Model):

    SLOT_TYPES = [
        ("SMALL", "Small"),
        ("MEDIUM", "Medium"),
        ("LARGE", "Large"),
    ]

    slot_number = models.CharField(
        max_length=20, unique=True
    )

    slot_type = models.CharField(
        max_length=10,
        choices=SLOT_TYPES,
        default="SMALL"
    )

    is_occupied = models.BooleanField(default=False)

    class Meta:
        ordering = ["slot_number"]

    def __str__(self):
        return self.slot_number


class ParkingTicket(models.Model):

    VEHICLE_TYPES = [
        ("2W", "Two Wheeler"),
        ("4W", "Four Wheeler"),
        ("HEAVY", "Heavy Vehicle"),
    ]

    ticket_number = models.CharField(
        max_length=20, unique=True, editable=False
    )

    owner_name = models.CharField(max_length=100)

    vehicle_number = models.CharField(max_length=20)

    vehicle_type = models.CharField(
        max_length=10, choices=VEHICLE_TYPES
    )

    slot = models.ForeignKey(
        ParkingSlot,
        on_delete=models.PROTECT,
        related_name="tickets"
    )

    entry_time = models.DateTimeField(default=timezone.now)

    exit_time = models.DateTimeField(null=True, blank=True)

    amount = models.DecimalField(
        max_digits=10, decimal_places=2, default=0
    )

    is_paid = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-entry_time"]

    def save(self, *args, **kwargs):
        if not self.ticket_number:
            self.ticket_number = "PK-" + uuid.uuid4().hex[:8].upper()
        super().save(*args, **kwargs)

    def __str__(self):
        return self.ticket_number