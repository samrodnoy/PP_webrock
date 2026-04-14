from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth.models import User
from webrok.models import Concert, Booking
from datetime import datetime, timedelta


class RockBarTests(TestCase):

    def setUp(self):
        """Создаём тестовые данные"""
        self.client = Client()

        # Обычный пользователь
        self.user = User.objects.create_user(
            username='testuser',
            password='password123',
            email='test@example.com'
        )

        # Администратор
        self.admin = User.objects.create_superuser(
            username='admin',
            password='admin123',
            email='admin@example.com'
        )

        # Тестовый концерт
        self.concert = Concert.objects.create(
            title='Тестовый концерт',
            band='Test Band',
            date=datetime.now() + timedelta(days=10),
            description='Тестовое описание концерта',
            price=1500,
            total_tickets=50
        )

    # ==================== TC-01 ====================
    def test_01_user_can_login(self):
        """TC-01: Авторизация"""
        response = self.client.post(reverse('login'), {
            'username': 'testuser',
            'password': 'password123'
        })
        self.assertRedirects(response, reverse('index'))

    # ==================== TC-02 ====================
    def test_02_user_can_create_booking(self):
        """TC-02: Бронирование билетов"""
        self.client.login(username='testuser', password='password123')

        response = self.client.post(reverse('booking', args=[self.concert.id]), {
            'full_name': 'Иванов Иван Иванович',
            'passport': '1234 567890',
            'phone': '+79001234567',
            'email': 'ivan@example.com',
            'quantity': 2
        })

        self.assertEqual(response.status_code, 302)
        self.assertEqual(Booking.objects.count(), 1)
        booking = Booking.objects.first()
        self.assertEqual(booking.status, 'pending')
        self.assertEqual(booking.quantity, 2)

    # ==================== TC-03 ====================
    def test_03_admin_only_access(self):
        """TC-03: Права доступа"""
        self.client.login(username='testuser', password='password123')
        response = self.client.get(reverse('admin_bookings'))
        self.assertEqual(response.status_code, 302)  # Доступ запрещён

    # ==================== TC-04 ====================
    def test_04_admin_can_reject_booking(self):
        """TC-04: Отмена брони"""
        self.client.login(username='testuser', password='password123')

        booking = Booking.objects.create(
            user=self.user,
            concert=self.concert,
            full_name='Тестовый Пользователь',
            passport='1111 222222',
            phone='+79001112233',
            email='test@test.ru',
            quantity=3,
            status='pending'
        )

        self.client.login(username='admin', password='admin123')
        response = self.client.get(reverse('reject_booking', args=[booking.id]))

        self.assertEqual(response.status_code, 302)
        booking.refresh_from_db()
        self.assertEqual(booking.status, 'rejected')

    # ==================== TC-05 ====================
    def test_05_available_tickets_method(self):
        """TC-05: Метод available_tickets()"""
        self.assertEqual(self.concert.available_tickets(), 50)

        # Создаём подтверждённое бронирование
        Booking.objects.create(
            user=self.user,
            concert=self.concert,
            full_name='Тест',
            passport='0000 000000',
            phone='+79000000000',
            email='test@test.ru',
            quantity=15,
            status='approved'
        )

        self.concert.refresh_from_db()
        self.assertEqual(self.concert.available_tickets(), 35)