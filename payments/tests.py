"""Тесты приложения payments."""
from unittest.mock import MagicMock, patch

from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from .admin import PaymentAdmin
from .models import Payment
from .services import calculate_access_expiry, user_has_active_access

User = get_user_model()


class PaymentModelServiceTests(TestCase):
    """Проверяет модель оплаты и сервисные функции доступа."""

    def setUp(self):
        self.user = User.objects.create_user(phone_number='+79990000013', password='Secret12345')

    def test_mark_paid(self):
        payment = Payment.objects.create(user=self.user, amount=100, currency='rub', stripe_checkout_session_id='cs1')
        expiry = calculate_access_expiry()
        payment.mark_paid('pi_1', expiry)
        payment.refresh_from_db()
        self.assertEqual(payment.status, Payment.STATUS_PAID)
        self.assertEqual(payment.stripe_payment_intent_id, 'pi_1')
        self.assertIsNotNone(payment.paid_at)
        self.assertEqual(str(payment), f'{self.user} - paid')

    def test_user_has_active_access_false_for_guest(self):
        anon = type('Anon', (), {'is_authenticated': False})()
        self.assertFalse(user_has_active_access(anon))

    def test_user_has_active_access_false_for_expired(self):
        Payment.objects.create(
            user=self.user,
            amount=100,
            currency='rub',
            stripe_checkout_session_id='cs2',
            status=Payment.STATUS_PAID,
            access_expires_at=timezone.now() - timezone.timedelta(days=1),
        )
        self.assertFalse(user_has_active_access(self.user))

    def test_user_has_active_access_true(self):
        Payment.objects.create(
            user=self.user,
            amount=100,
            currency='rub',
            stripe_checkout_session_id='cs3',
            status=Payment.STATUS_PAID,
            access_expires_at=calculate_access_expiry(),
        )
        self.assertTrue(user_has_active_access(self.user))

    def test_payment_admin_registered(self):
        ma = admin.site._registry[Payment]
        self.assertIsInstance(ma, PaymentAdmin)


@override_settings(STRIPE_WEBHOOK_SECRET='whsec_test', STRIPE_PRICE_CENTS=49900, STRIPE_CURRENCY='rub')
class PaymentViewsTests(TestCase):
    """Проверяет представления покупки, возврата и webhook Stripe."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(phone_number='+79990000014', password='Secret12345', email='u@example.com')

    @patch('payments.views.stripe.checkout.Session.create')
    def test_buy_subscription_creates_payment_and_redirects(self, mock_create):
        session = MagicMock(id='cs_test_123', url='https://stripe.test/checkout')
        mock_create.return_value = session
        self.client.login(phone_number='+79990000014', password='Secret12345')
        response = self.client.post(reverse('buy_subscription'))
        self.assertRedirects(response, 'https://stripe.test/checkout', fetch_redirect_response=False)
        self.assertTrue(Payment.objects.filter(stripe_checkout_session_id='cs_test_123').exists())

    def test_buy_subscription_redirects_if_user_has_access(self):
        Payment.objects.create(
            user=self.user,
            amount=100,
            currency='rub',
            stripe_checkout_session_id='cs_has',
            status=Payment.STATUS_PAID,
            access_expires_at=calculate_access_expiry(),
        )
        self.client.login(phone_number='+79990000014', password='Secret12345')
        response = self.client.post(reverse('buy_subscription'))
        self.assertRedirects(response, reverse('home'))

    def test_success_page(self):
        payment = Payment.objects.create(user=self.user, amount=100, currency='rub', stripe_checkout_session_id='cs_success')
        self.client.login(phone_number='+79990000014', password='Secret12345')
        response = self.client.get(reverse('payment_success') + f'?session_id={payment.stripe_checkout_session_id}')
        self.assertContains(response, 'Оплата завершена')

    def test_cancel_page(self):
        self.client.login(phone_number='+79990000014', password='Secret12345')
        response = self.client.get(reverse('payment_cancel'))
        self.assertContains(response, 'Оплата отменена')

    @patch('payments.views.stripe.Webhook.construct_event')
    def test_webhook_completed_marks_payment_paid(self, mock_construct):
        payment = Payment.objects.create(user=self.user, amount=100, currency='rub', stripe_checkout_session_id='cs_webhook')
        mock_construct.return_value = {
            'type': 'checkout.session.completed',
            'data': {'object': {'id': 'cs_webhook', 'payment_intent': 'pi_done'}},
        }
        response = self.client.post(reverse('stripe_webhook'), data='{}', content_type='application/json', HTTP_STRIPE_SIGNATURE='sig')
        self.assertEqual(response.status_code, 200)
        payment.refresh_from_db()
        self.assertEqual(payment.status, Payment.STATUS_PAID)
        self.assertEqual(payment.stripe_payment_intent_id, 'pi_done')

    @patch('payments.views.stripe.Webhook.construct_event', side_effect=ValueError('bad'))
    def test_webhook_invalid_payload(self, mock_construct):
        response = self.client.post(reverse('stripe_webhook'), data='{}', content_type='application/json', HTTP_STRIPE_SIGNATURE='sig')
        self.assertEqual(response.status_code, 400)
