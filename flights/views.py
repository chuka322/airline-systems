from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponse
from .models import Airport, Flight, Passenger, Booking
from django.db import IntegrityError
import uuid
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.core import serializers
import json
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User


# Registration view - allows users to create an account
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from .models import Passenger
import random
import string

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Passenger.objects.create(
                user=user,
                name=user.username,
                email=f"{user.username}@temp.com"
            )
            
            # Generate promo code for new user
            promo_code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
            
            # Store in session to show after login
            request.session['show_promo'] = True
            request.session['promo_code'] = promo_code
            
            login(request, user)
            return redirect('index')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})
# Index page - displays all flights (PUBLIC - anyone can see)
def index(request):
    flights = Flight.objects.all().order_by('origin__city')
    airports = Airport.objects.all().order_by('city')
    
    # Check if we need to show promo to new user
    show_promo = request.session.pop('show_promo', False)
    promo_code = request.session.pop('promo_code', '')
    
    context = {
        'flights': flights,
        'airports': airports,
        'show_promo': show_promo,
        'promo_code': promo_code,
    }
    return render(request, 'flights/index.html', context)

# Flight detail page - shows flight info and booked passengers (PUBLIC - anyone can see)
def flight_detail(request, flight_id):
    flight = get_object_or_404(Flight, id=flight_id)
    booked_passengers = [booking.passenger for booking in flight.bookings.all()]
    context = {
        'flight': flight,
        'booked_passengers': booked_passengers,
        'remaining_seats': flight.remaining_seats(),
    }
    return render(request, 'flights/flight_detail.html', context)

# Airport detail page - shows arriving and departing flights (PUBLIC - anyone can see)
def airport_detail(request, airport_id):
    airport = get_object_or_404(Airport, id=airport_id)
    departures = airport.departing_flights.all()
    arrivals = airport.arriving_flights.all()
    context = {
        'airport': airport,
        'departures': departures,
        'arrivals': arrivals,
    }
    return render(request, 'flights/airport_detail.html', context)

# Booking form page (ONLY LOGGED IN USERS)
@login_required
def book_flight(request, flight_id):
    flight = get_object_or_404(Flight, id=flight_id)
    
    if request.method == 'POST':
        # Check if flight has available seats
        if flight.remaining_seats() <= 0:
            return render(request, 'flights/booking_error.html', {
                'error': 'No seats available on this flight.'
            })
        
        # Get passenger directly from logged-in user (NO name/email from form!)
        passenger = request.user.passenger
        
        try:
            booking = Booking.objects.create(
                passenger=passenger,
                flight=flight
            )
            return redirect('booking_confirmation', booking_code=booking.booking_code)
        except IntegrityError:
            return render(request, 'flights/booking_error.html', {
                'error': 'There was an error creating your booking. Please try again.'
            })
    
    # GET request - show confirmation page
    context = {
        'flight': flight,
        'remaining_seats': flight.remaining_seats(),
    }
    return render(request, 'flights/book_flight.html', context)
@login_required
def booking_confirmation(request, booking_code):
    booking = get_object_or_404(Booking, booking_code=booking_code)
    context = {
        'booking': booking,
        'passenger': booking.passenger,
        'flight': booking.flight,
    }
    return render(request, 'flights/booking_confirmation.html', context)

# Manage booking - search by code (ONLY LOGGED IN USERS)
@login_required
def manage_booking(request):
    if request.method == 'POST':
        booking_code = request.POST.get('booking_code', '').strip()
        
        # Clean the code: remove spaces and convert to lowercase
        cleaned_code = booking_code.replace(' ', '').lower()
        
        # Try to find the booking
        found_booking = None
        
        # Try exact match first
        try:
            found_booking = Booking.objects.get(booking_code=cleaned_code)
        except Booking.DoesNotExist:
            # Try matching without case sensitivity
            for booking in Booking.objects.all():
                if booking.booking_code.lower() == cleaned_code.lower():
                    found_booking = booking
                    break
                
                # Also try without hyphens
                if booking.booking_code.replace('-', '').lower() == cleaned_code.replace('-', ''):
                    found_booking = booking
                    break
        
        if found_booking:
            return redirect('booking_confirmation', booking_code=found_booking.booking_code)
        else:
            return render(request, 'flights/manage_booking.html', {
                'error': 'Invalid booking code. Please check and try again.'
            })
    
    return render(request, 'flights/manage_booking.html')
def api_flights_list(request):
    flights = Flight.objects.all()
    
    flights_data = []
    for flight in flights:
        flights_data.append({
            'id': flight.id,
            'origin': str(flight.origin),  
            'destination': str(flight.destination),
            'duration': flight.duration,
            'capacity': flight.capacity,
            'remaining_seats': flight.remaining_seats(),
        })
    
    return JsonResponse(flights_data, safe=False)

def api_flight_detail(request, flight_id):
    try:
        flight = Flight.objects.get(id=flight_id)
        
        flight_data = {
            'id': flight.id,
            'origin': str(flight.origin),
            'destination': str(flight.destination),
            'duration': flight.duration,
            'capacity': flight.capacity,
            'remaining_seats': flight.remaining_seats(),
            'booked_passengers': flight.bookings.count(),
        }
        
        return JsonResponse(flight_data)
    
    except Flight.DoesNotExist:
        return JsonResponse({'error': 'Flight not found'}, status=404)
    
@login_required
def profile(request):
    passenger = request.user.passenger  
    
    if request.method == 'POST':
        passenger.name = request.POST.get('name')
        passenger.email = request.POST.get('email')
        passenger.phone = request.POST.get('phone')
        passenger.save()
        
        # Update User model
        request.user.email = request.POST.get('email')
        request.user.save()
        
        return redirect('profile')
    
    context = {
        'passenger': passenger,
        'bookings': passenger.bookings.all()
    }
    return render(request, 'flights/profile.html', context)

@login_required
def my_bookings(request):
    passenger = request.user.passenger
    bookings = passenger.bookings.all().order_by('-booking_date')
    context = {'bookings': bookings}
    return render(request, 'flights/my_bookings.html', context)

from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.models import User

@staff_member_required
def admin_dashboard(request):
    users = User.objects.all()
    bookings = Booking.objects.all().order_by('-booking_date')
    passengers = Passenger.objects.all()
    
    context = {
        'users': users,
        'bookings': bookings,
        'passengers': passengers,
    }
    return render(request, 'flights/admin_dashboard.html', context)

@staff_member_required
def admin_edit_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.save()
        
        # Update passenger info
        if hasattr(user, 'passenger'):
            user.passenger.name = request.POST.get('name')
            user.passenger.email = request.POST.get('email')
            user.passenger.save()
        
        return redirect('admin_dashboard')
    
    context = {'edit_user': user}
    return render(request, 'flights/admin_edit_user.html', context)

@staff_member_required
def admin_delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        user.delete()
        return redirect('admin_dashboard')
    context = {'delete_user': user}
    return render(request, 'flights/admin_delete_user.html', context)