"""Модели для хранения информации об оплатах Stripe."""
from django.conf import settings
from django.db import models
from django.utils import timezone


class Payment(models.Model):
    """Хранит состояние оплаты и срок действия доступа к платному контенту."""

    STATUS_PENDING = 'pending'
    STATUS_PAID = 'paid'
    STATUS_FAILED = 'failed'
    STATUS_CHOICES = [
        (STATUS_PENDING, 'Ожидает оплаты'),
        (STATUS_PAID, 'Оплачено'),
        (STATUS_FAILED, 'Ошибка'),
    ]

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='payments')
    amount = models.PositiveIntegerField()
    currency = models.CharField(max_length=10, default='rub')
    stripe_checkout_session_id = models.CharField(max_length=255, unique=True)
    stripe_payment_intent_id = models.CharField(max_length=255, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_PENDING)
    paid_at = models.DateTimeField(blank=True, null=True)
    access_expires_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ('-created_at',)

    def __str__(self):
        """Возвращает краткое представление платежа для списка в админке и логах."""
        return f'{self.user} - {self.status}'

    def mark_paid(self, payment_intent_id=None, access_expires_at=None):
        """Отмечает платёж успешным и обновляет срок действия доступа."""
        self.status = self.STATUS_PAID
        self.paid_at = timezone.now()
        if payment_intent_id:
            self.stripe_payment_intent_id = payment_intent_id
        if access_expires_at:
            self.access_expires_at = access_expires_at
        self.save(update_fields=['status', 'paid_at', 'stripe_payment_intent_id', 'access_expires_at'])
