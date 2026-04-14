from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import AuthenticationForm
from django.contrib import messages
from django.db.models import Q, Count
import matplotlib.pyplot as plt
import io
import base64
from .models import Concert, Booking
from .forms import RegisterForm, BookingForm
from datetime import datetime


def index(request):
    return render(request, 'index.html')


def concerts(request):
    concert_list = Concert.objects.filter(delete_date__isnull=True)

    # Поиск
    search = request.GET.get('search', '').strip()
    if search:
        concert_list = concert_list.filter(
            Q(title__icontains=search) |
            Q(band__icontains=search) |
            Q(description__icontains=search)
        )

    # Сортировка
    sort = request.GET.get('sort', 'date')
    if sort == 'price':
        concert_list = concert_list.order_by('price')
    elif sort == '-price':
        concert_list = concert_list.order_by('-price')
    else:
        concert_list = concert_list.order_by('date')

    return render(request, 'concerts.html', {
        'concerts': concert_list,
        'search': search,
        'sort': sort
    })


@login_required
def booking(request, concert_id):
    concert = get_object_or_404(Concert, id=concert_id, delete_date__isnull=True)

    if request.method == 'POST':
        form = BookingForm(request.POST)
        if form.is_valid():
            booking_obj = form.save(commit=False)
            booking_obj.user = request.user
            booking_obj.concert = concert
            booking_obj.save()

            messages.success(request, 'Заявка на бронирование отправлена администратору на рассмотрение.')
            return redirect('my_bookings')
    else:
        form = BookingForm()

    return render(request, 'booking.html', {'concert': concert, 'form': form})


@login_required
def my_bookings(request):
    bookings = Booking.objects.filter(user=request.user).select_related('concert').order_by('-created_at')
    return render(request, 'my_bookings.html', {'bookings': bookings})


# ====================== АДМИН ======================

@user_passes_test(lambda u: u.is_staff)
def admin_bookings(request):
    bookings = Booking.objects.select_related('user', 'concert').order_by('-created_at')
    return render(request, 'admin_bookings.html', {'bookings': bookings})


@user_passes_test(lambda u: u.is_staff)
def approve_booking(request, booking_id):
    booking_obj = get_object_or_404(Booking, id=booking_id)
    if booking_obj.status == 'pending':
        if booking_obj.quantity <= booking_obj.concert.available_tickets():
            booking_obj.status = 'approved'
            booking_obj.save()
            messages.success(request, f'Бронирование для {booking_obj.user.username} подтверждено.')
        else:
            messages.error(request, 'Недостаточно свободных мест!')
    return redirect('admin_bookings')


@user_passes_test(lambda u: u.is_staff)
def reject_booking(request, booking_id):
    booking_obj = get_object_or_404(Booking, id=booking_id)
    booking_obj.status = 'rejected'
    booking_obj.save()
    messages.success(request, f'Бронирование для {booking_obj.user.username} отклонено.')
    return redirect('admin_bookings')


@user_passes_test(lambda u: u.is_staff)
def admin_concerts(request):
    concerts = Concert.objects.filter(delete_date__isnull=True).order_by('date')
    return render(request, 'admin_concerts.html', {'concerts': concerts})


@user_passes_test(lambda u: u.is_staff)
def statistics_view(request):
    total_concerts = Concert.objects.filter(delete_date__isnull=True).count()
    total_bookings = Booking.objects.count()
    approved_bookings = Booking.objects.filter(status='approved').count()

    # График
    chart = None
    top_concerts = Booking.objects.filter(status='approved') \
        .values('concert__title') \
        .annotate(count=Count('id')) \
        .order_by('-count')[:8]

    if top_concerts:
        labels = [item['concert__title'][:22] for item in top_concerts]
        values = [item['count'] for item in top_concerts]

        plt.figure(figsize=(10, 5.5))
        plt.barh(labels, values, color='#e63946')
        plt.xlabel('Количество бронирований')
        plt.title('Топ концертов по бронированиям')
        plt.tight_layout()

        buf = io.BytesIO()
        plt.savefig(buf, format='png')
        buf.seek(0)
        chart = base64.b64encode(buf.getvalue()).decode('utf-8')
        plt.close()

    return render(request, 'statistics.html', {
        'total_concerts': total_concerts,
        'total_bookings': total_bookings,
        'approved_bookings': approved_bookings,
        'chart': chart
    })


# ====================== Аутентификация ======================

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