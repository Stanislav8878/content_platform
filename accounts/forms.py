"""Формы регистрации, входа и администрирования пользователей."""
from django import forms
from django.contrib.auth import authenticate
from django.contrib.auth.forms import ReadOnlyPasswordHashField

from .models import User


class UserRegistrationForm(forms.ModelForm):
    """Форма регистрации нового пользователя по номеру телефона."""

    password1 = forms.CharField(widget=forms.PasswordInput, label='Пароль')
    password2 = forms.CharField(widget=forms.PasswordInput, label='Подтверждение пароля')

    class Meta:
        model = User
        fields = ('phone_number', 'first_name', 'last_name', 'email')
        labels = {
            'phone_number': 'Телефон',
            'first_name': 'Имя',
            'last_name': 'Фамилия',
            'email': 'Email',
        }

    def clean(self):
        """Проверяет совпадение введённых паролей."""
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        if password1 and password2 and password1 != password2:
            self.add_error('password2', 'Пароли не совпадают')
        return cleaned_data

    def save(self, commit=True):
        """Создаёт пользователя и сохраняет пароль в хэшированном виде."""
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


class PhoneAuthenticationForm(forms.Form):
    """Форма входа пользователя по номеру телефона и паролю."""

    phone_number = forms.CharField(label='Телефон')
    password = forms.CharField(widget=forms.PasswordInput, label='Пароль')

    def __init__(self, request=None, *args, **kwargs):
        """Сохраняет запрос для последующей аутентификации пользователя."""
        super().__init__(*args, **kwargs)
        self.request = request
        self.user_cache = None

    def clean(self):
        """Проверяет корректность номера телефона и пароля."""
        cleaned_data = super().clean()
        phone_number = cleaned_data.get('phone_number')
        password = cleaned_data.get('password')
        if phone_number and password:
            self.user_cache = authenticate(self.request, phone_number=phone_number, password=password)
            if self.user_cache is None:
                raise forms.ValidationError('Неверный телефон или пароль')
        return cleaned_data

    def get_user(self):
        """Возвращает аутентифицированного пользователя после успешной проверки формы."""
        return self.user_cache


class UserAdminCreationForm(forms.ModelForm):
    """Форма создания пользователя в административной панели."""

    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ('phone_number',)

    def clean(self):
        """Проверяет совпадение паролей при создании пользователя в админке."""
        cleaned_data = super().clean()
        if cleaned_data.get('password1') != cleaned_data.get('password2'):
            self.add_error('password2', 'Пароли не совпадают')
        return cleaned_data

    def save(self, commit=True):
        """Сохраняет пользователя из административной формы с хэшированным паролем."""
        user = super().save(commit=False)
        user.set_password(self.cleaned_data['password1'])
        if commit:
            user.save()
        return user


class UserAdminChangeForm(forms.ModelForm):
    """Форма редактирования пользователя в административной панели."""

    password = ReadOnlyPasswordHashField()

    class Meta:
        model = User
        fields = ('phone_number', 'password', 'is_active', 'is_staff', 'is_superuser')
