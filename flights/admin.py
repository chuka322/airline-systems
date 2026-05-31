from django.contrib import admin

from .models import Airport, Flight, Passenger, Booking

class FlightAdmin(admin.ModelAdmin):
    list_display = ('id', 'origin', 'destination', 'duration', 'capacity')
    list_filter = ('origin', 'destination')

class BookingAdmin(admin.ModelAdmin):
    list_display = ('booking_code', 'passenger', 'flight', 'booking_date')
    search_fields = ('booking_code', 'passenger__name')

admin.site.register(Airport)
admin.site.register(Flight, FlightAdmin)
admin.site.register(Passenger)
admin.site.register(Booking, BookingAdmin)
