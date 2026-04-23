"""Сервисные функции для расчёта и проверки платного доступа."""
from datetime import timedelta

from django.conf import settings
from django.utils import timezone

from .models import Payment


def user_has_active_access(user):
    """Проверяет, есть ли у пользователя активная оплаченная подписка."""
    if not getattr(user, 'is_authenticated', False):
        return False
    now = timezone.now()
    return Payment.objects.filter(
        user=user,
        status=Payment.STATUS_PAID,
        access_expires_at__gt=now,
    ).exists()


def calculate_access_expiry():
    """Возвращает дату окончания доступа после успешной оплаты."""
    return timezone.now() + timedelta(days=settings.PAYMENT_LIFETIME_DAYS)
