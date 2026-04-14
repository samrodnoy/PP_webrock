from django.db import models
from django.utils import timezone
from PIL import Image
import os
import matplotlib.pyplot as plt


class Concert(models.Model):
    title = models.CharField('Название', max_length=200)
    band = models.CharField('Группа', max_length=200)
    date = models.DateTimeField('Дата и время')
    description = models.TextField('Описание', blank=True)
    price = models.DecimalField('Цена билета', max_digits=8, decimal_places=2)
    total_tickets = models.IntegerField('Всего билетов')
    image = models.ImageField('Обложка', upload_to='concerts/', blank=True, null=True)
    delete_date = models.DateTimeField('Дата мягкого удаления', null=True, blank=True)

    class Meta:
        verbose_name = 'Концерт'
        verbose_name_plural = 'Концерты'
        ordering = ['date']

    def __str__(self):
        return f'{self.title} — {self.band}'

    def available_tickets(self):
        booked = self.booking_set.filter(status='approved').aggregate(
            total=models.Sum('quantity')
        )['total'] or 0
        return self.total_tickets - booked

    def save(self, *args, **kwargs):
        if self.image:
            super().save(*args, **kwargs)
            img = Image.open(self.image.path)
            if img.height > 200 or img.width > 300:
                output_size = (300, 200)
                img.thumbnail(output_size)
                img.save(self.image.path, quality=85)
        else:
            super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        if self.image and os.path.isfile(self.image.path):
            os.remove(self.image.path)
        super().delete(*args, **kwargs)


class Booking(models.Model):
    STATUS_CHOICES = [
        ('pending', 'В ожидании'),
        ('approved', 'Подтверждено'),
        ('rejected', 'Отклонено'),
    ]

    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, verbose_name='Пользователь')
    concert = models.ForeignKey(Concert, on_delete=models.CASCADE, verbose_name='Концерт')

    full_name = models.CharField('ФИО', max_length=255)
    passport = models.CharField('Паспортные данные', max_length=255)
    phone = models.CharField('Номер телефона', max_length=20)
    email = models.EmailField('Электронная почта')
    quantity = models.IntegerField('Количество билетов', default=1)

    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField('Дата запроса', auto_now_add=True)
    updated_at = models.DateTimeField('Дата обработки', auto_now=True)

    class Meta:
        verbose_name = 'Бронирование'
        verbose_name_plural = 'Бронирования'
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.full_name} — {self.concert.title}'

    def total_price(self):
        return self.concert.price * self.quantity