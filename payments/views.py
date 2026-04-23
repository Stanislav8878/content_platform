"""Представления для оплаты доступа через Stripe."""

import stripe
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.csrf import csrf_exempt

from .models import Payment

stripe.api_key = settings.STRIPE_SECRET_KEY


@login_required
def create_checkout_session(request):
    """Создаёт Stripe Checkout Session и запись платежа."""
    if request.user.has_paid_access or Payment.objects.filter(
        user=request.user,
        status=Payment.STATUS_PAID,
    ).exists():
        messages.info(request, "У вас уже есть оплаченный доступ.")
        return redirect("home")

    session = stripe.checkout.Session.create(
        payment_method_types=["card"],
        mode="payment",
        line_items=[
            {
                "price_data": {
                    "currency": "usd",
                    "product_data": {
                        "name": "Разовый доступ к платному контенту",
                    },
                    "unit_amount": 500,
                },
                "quantity": 1,
            }
        ],
        metadata={"user_id": str(request.user.id)},
        success_url=request.build_absolute_uri("/payments/success/"),
        cancel_url=request.build_absolute_uri("/payments/cancel/"),
    )

    Payment.objects.create(
        user=request.user,
        stripe_checkout_session_id=session.id,
        status=Payment.STATUS_PENDING,
        amount=500,
    )

    return redirect(session.url, code=303)


def payment_success(request):
    """Показывает страницу успешной оплаты."""
    messages.success(request, "Оплата завершена.")
    return render(request, "payments/success.html")


def payment_cancel(request):
    """Показывает страницу отменённой оплаты."""
    messages.warning(request, "Оплата была отменена.")
    return render(request, "payments/cancel.html")


@csrf_exempt
def stripe_webhook(request):
    """Обрабатывает webhook Stripe и помечает платёж как оплаченный."""
    payload = request.body
    sig_header = request.META.get("HTTP_STRIPE_SIGNATURE")

    try:
        event = stripe.Webhook.construct_event(
            payload=payload,
            sig_header=sig_header,
            secret=settings.STRIPE_WEBHOOK_SECRET,
        )
    except ValueError:
        return HttpResponse(status=400)
    except stripe.error.SignatureVerificationError:
        return HttpResponse(status=400)

    if event["type"] == "checkout.session.completed":
        session = event["data"]["object"]
        session_id = session.get("id")

        try:
            payment = Payment.objects.select_related("user").get(
                stripe_checkout_session_id=session_id
            )
            payment.status = Payment.STATUS_PAID
            payment.stripe_payment_intent_id = session.get("payment_intent", "")
            payment.save(update_fields=["status", "stripe_payment_intent_id"])

            payment.user.has_paid_access = True
            payment.user.save(update_fields=["has_paid_access"])
        except Payment.DoesNotExist:
            pass

    return HttpResponse(status=200)
