"""Представления для регистрации, входа и выхода пользователей."""
from django.contrib import messages
from django.contrib.auth import login, logout
from django.shortcuts import redirect, render
from django.views import View

from .forms import PhoneAuthenticationForm, UserRegistrationForm


class RegisterView(View):
    """Обрабатывает регистрацию пользователя по номеру телефона."""

    template_name = 'accounts/register.html'

    def get(self, request):
        """Показывает форму регистрации."""
        return render(request, self.template_name, {'form': UserRegistrationForm()})

    def post(self, request):
        """Создаёт пользователя и автоматически выполняет вход после регистрации."""
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Регистрация выполнена успешно.')
            return redirect('home')
        return render(request, self.template_name, {'form': form})


class LoginView(View):
    """Обрабатывает вход пользователя по номеру телефона и паролю."""

    template_name = 'accounts/login.html'

    def get(self, request):
        """Показывает форму входа."""
        return render(request, self.template_name, {'form': PhoneAuthenticationForm(request=request)})

    def post(self, request):
        """Аутентифицирует пользователя и создаёт сессию входа."""
        form = PhoneAuthenticationForm(request=request, data=request.POST)
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, 'Вход выполнен.')
            return redirect('home')
        return render(request, self.template_name, {'form': form})


class LogoutView(View):
    """Завершает пользовательскую сессию и перенаправляет на главную страницу."""

    def post(self, request):
        """Выполняет выход пользователя из системы."""
        logout(request)
        messages.info(request, 'Вы вышли из системы.')
        return redirect('home')
