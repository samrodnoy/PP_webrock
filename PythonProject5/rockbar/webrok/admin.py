from django.contrib import admin
from .models import Concert, Booking


@admin.register(Concert)
class ConcertAdmin(admin.ModelAdmin):
    list_display = ['title', 'band', 'date', 'price', 'total_tickets']


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['user', 'concert', 'quantity', 'created_at']