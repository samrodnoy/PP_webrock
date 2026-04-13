from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Booking


class RegisterForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta:
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class BookingForm(forms.ModelForm):
    class Meta:
        model = Booking
        fields = ['full_name', 'passport', 'phone', 'email', 'quantity']
        labels = {
            'full_name': 'ФИО',
            'passport': 'Паспортные данные',
            'phone': 'Номер телефона',
            'email': 'Электронная почта',
            'quantity': 'Количество билетов',
        }
        widgets = {
            'full_name': forms.TextInput(attrs={'placeholder': 'Иванов Иван Иванович'}),
            'passport': forms.TextInput(attrs={'placeholder': '1234 567890'}),
            'phone': forms.TextInput(attrs={'placeholder': '+7 (999) 123-45-67'}),
            'email': forms.EmailInput(attrs={'placeholder': 'example@mail.ru'}),
            'quantity': forms.NumberInput(attrs={'min': 1, 'max': 10}),
        }