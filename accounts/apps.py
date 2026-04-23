"""Конфигурация приложения для работы с пользователями и аутентификацией."""
from django.apps import AppConfig


class AccountsConfig(AppConfig):
    """Описывает параметры подключения приложения accounts к Django."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'accounts'
