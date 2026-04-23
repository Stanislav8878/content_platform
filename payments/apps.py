"""Конфигурация приложения платежей."""
from django.apps import AppConfig


class PaymentsConfig(AppConfig):
    """Подключает приложение payments к Django-проекту."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'payments'
