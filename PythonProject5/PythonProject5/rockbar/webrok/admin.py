from django.contrib import admin
from .models import Concert, Booking
from django.utils.html import format_html


@admin.register(Concert)
class ConcertAdmin(admin.ModelAdmin):
    list_display = ['title', 'band', 'date', 'price', 'total_tickets', 'available_tickets_display', 'image_tag']
    list_filter = ['date']
    search_fields = ['title', 'band', 'description']
    readonly_fields = ['available_tickets_display']

    def available_tickets_display(self, obj):
        return obj.available_tickets()
    available_tickets_display.short_description = 'Свободно билетов'

    def image_tag(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="80" />'.format(obj.image.url))
        return "-"
    image_tag.short_description = 'Обложка'

    # Мягкое удаление
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.filter(delete_date__isnull=True)


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['user', 'concert', 'full_name', 'quantity', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['full_name', 'email', 'passport']
    readonly_fields = ['created_at', 'updated_at']