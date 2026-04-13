from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from .models import Concert, Booking
from .forms import RegisterForm, BookingForm


def index(request):
    return render(request, 'index.html')


def concerts(request):
    concert_list = Concert.objects.all()
    return render(request, 'concerts.html', {'concerts': concert_list})


@login_required
def booking(request, concert_id):
    concert = get_object_or_404(Concert, id=concert_id)

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking_obj = form.save(commit=False)
            booking_obj.user = request.user
            booking_obj.concert = concert
            booking_obj.save()

            messages.success(request, 'Ваш запрос на бронирование отправлен администратору на рассмотрение.')
            return redirect('my_bookings')
    else:
        form = BookingForm()

    return render(request, 'booking.html', {'concert': concert, 'form': form})


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).select_related('concert').order_by('-created_at')
    return render(request, 'my_bookings.html', {'bookings': bookings})


# АДМИНИСТРАТОР

@user_passes_test(lambda u: u.is_staff)
def admin_bookings(request):
    bookings = Booking.objects.select_related('user', 'concert').order_by('-created_at')
    return render(request, 'admin_bookings.html', {'bookings': bookings})


@user_passes_test(lambda u: u.is_staff)
def approve_booking(request, booking_id):
    booking_obj = get_object_or_404(Booking, id=booking_id)
    if booking_obj.status != 'pending':
        messages.warning(request, 'Этот запрос уже обработан.')
    else:
        if booking_obj.quantity > booking_obj.concert.available_tickets():
            messages.error(request, 'Недостаточно свободных мест!')
        else:
            booking_obj.status = 'approved'
            booking_obj.save()
            messages.success(request, f'Бронирование пользователя {booking_obj.user.username} подтверждено.')
    return redirect('admin_bookings')


@user_passes_test(lambda u: u.is_staff)
def reject_booking(request, booking_id):
    booking_obj = get_object_or_404(Booking, id=booking_id)
    booking_obj.status = 'rejected'
    booking_obj.save()
    messages.success(request, f'Бронирование пользователя {booking_obj.user.username} отклонено.')
    return redirect('admin_bookings')


@user_passes_test(lambda u: u.is_staff)
def admin_concerts(request):
    concerts = Concert.objects.all().order_by('date')
    return render(request, 'admin_concerts.html', {'concerts': concerts})


# Аутентификация

def register_view(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация прошла успешно!')
            return redirect('index')
    else:
        form = RegisterForm()
    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Добро пожаловать, {user.username}!')
            return redirect('index')
    else:
        form = AuthenticationForm()
    return render(request, 'login.html', {'form': form})


def logout_view(request):
    logout(request)
    messages.info(request, 'Вы вышли из аккаунта.')
    return redirect('index')