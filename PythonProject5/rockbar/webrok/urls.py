from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('concerts/', views.concerts, name='concerts'),
    path('booking/<int:concert_id>/', views.booking, name='booking'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),

    # Админские страницы
    path('admin-panel/bookings/', views.admin_bookings, name='admin_bookings'),
    path('admin-panel/booking/<int:booking_id>/approve/', views.approve_booking, name='approve_booking'),
    path('admin-panel/booking/<int:booking_id>/reject/', views.reject_booking, name='reject_booking'),
    path('admin-panel/concerts/', views.admin_concerts, name='admin_concerts'),

    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
]