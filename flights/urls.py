from django.urls import path
from . import views
from django.contrib.auth.views import LogoutView

urlpatterns = [
    path('', views.index, name='index'),
    path('flight/<int:flight_id>/', views.flight_detail, name='flight_detail'),
    path('flight/<int:flight_id>/book/', views.book_flight, name='book_flight'),
    path('airport/<int:airport_id>/', views.airport_detail, name='airport_detail'),
    path('booking/<str:booking_code>/', views.booking_confirmation, name='booking_confirmation'),
    path('manage/', views.manage_booking, name='manage_booking'),
    path('register/', views.register, name='register'),
    path('logout/', LogoutView.as_view(next_page='index'), name='logout'),
    path('api/flights/', views.api_flights_list, name='api_flights_list'),
    path('api/flights/<int:flight_id>/', views.api_flight_detail, name='api_flight_detail'),
    path('profile/', views.profile, name='profile'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/edit-user/<int:user_id>/', views.admin_edit_user, name='admin_edit_user'),
    path('dashboard/delete-user/<int:user_id>/', views.admin_delete_user, name='admin_delete_user'),
]