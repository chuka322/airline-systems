from django.db import models
from django.contrib.auth.models import User
import uuid 

class Airport(models.Model):
    code = models.CharField(max_length=3)
    city = models.CharField(max_length=64)

    def __str__(self):
        return f"{self.city} ({self.code})"

    def departures(self):
        return Flight.objects.filter(origin = self)

    def arrivals(self):
        return Flight.objects.filter(destination = self)

class Flight(models.Model):
    origin = models.ForeignKey(Airport, on_delete=models.CASCADE,related_name="departing_flights")
    destination = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name="arriving_flights")
    duration = models.IntegerField()
    capacity = models.IntegerField()

    def __str__(self):
        return f"{self.origin} to {self.destination} - {self.duration} minutes"

    def remaining_seats(self):
        booked_count = self.bookings.count()
        return self.capacity - booked_count

    def is_available(self):
        return self.remaining_seats() > 0

class Passenger(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=64)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, null=True)

    def __str__(self):
        return f"{self.name} ({self.email})"

class Booking(models.Model):
    passenger = models.ForeignKey(Passenger,on_delete=models.CASCADE, related_name="bookings")
    flight = models.ForeignKey(Flight,on_delete=models.CASCADE, related_name="bookings")
    booking_code = models.CharField(max_length=36, unique=True, default=uuid.uuid4,editable=False)
    booking_date = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Booking {self.booking_code} - {self.passenger.name} on {self.flight}"
        
    

