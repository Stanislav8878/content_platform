"""Настройки административной панели для оплаты подписок."""
from django.contrib import admin

from .models import Payment


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Описывает отображение оплат и их статусов в административной панели."""

    list_display = ('user', 'amount', 'currency', 'status', 'paid_at', 'access_expires_at', 'created_at')
    list_filter = ('status', 'currency')
    search_fields = ('user__phone_number', 'stripe_checkout_session_id', 'stripe_payment_intent_id')
