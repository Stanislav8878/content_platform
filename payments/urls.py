from django.urls import path

from .views import (
    create_checkout_session,
    payment_cancel,
    payment_success,
    stripe_webhook,
)

urlpatterns = [
    path("checkout/", create_checkout_session, name="create_checkout_session"),
    path("buy/", create_checkout_session, name="buy_subscription"),
    path("success/", payment_success, name="payment_success"),
    path("cancel/", payment_cancel, name="payment_cancel"),
    path("webhook/", stripe_webhook, name="stripe_webhook"),
]