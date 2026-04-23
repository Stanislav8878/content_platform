"""Тесты приложения accounts."""
from django.contrib import admin
from django.contrib.auth import get_user_model
from django.test import Client, TestCase
from django.urls import reverse

from .admin import UserAdmin
from .forms import PhoneAuthenticationForm, UserAdminChangeForm, UserAdminCreationForm, UserRegistrationForm

User = get_user_model()


class UserManagerTests(TestCase):
    """Проверяет менеджер пользователя и создание суперпользователя."""

    def test_create_user(self):
        user = User.objects.create_user(phone_number='+79990000001', password='Secret12345')
        self.assertEqual(user.phone_number, '+79990000001')
        self.assertTrue(user.check_password('Secret12345'))

    def test_create_user_without_phone_raises(self):
        with self.assertRaisesMessage(ValueError, 'Phone number is required'):
            User.objects.create_user(phone_number='', password='Secret12345')

    def test_create_superuser(self):
        user = User.objects.create_superuser(phone_number='+79990000002', password='Secret12345')
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)

    def test_create_superuser_requires_staff(self):
        with self.assertRaisesMessage(ValueError, 'Superuser must have is_staff=True.'):
            User.objects.create_superuser(phone_number='+79990000003', password='Secret12345', is_staff=False)

    def test_create_superuser_requires_superuser(self):
        with self.assertRaisesMessage(ValueError, 'Superuser must have is_superuser=True.'):
            User.objects.create_superuser(phone_number='+79990000004', password='Secret12345', is_superuser=False)


class FormsTests(TestCase):
    """Проверяет формы регистрации, входа и админские формы пользователя."""

    def setUp(self):
        self.user = User.objects.create_user(phone_number='+79990000005', password='Secret12345')

    def test_registration_form_valid(self):
        form = UserRegistrationForm(data={
            'phone_number': '+79990000006',
            'first_name': 'Ivan',
            'last_name': 'Petrov',
            'email': 'ivan@example.com',
            'password1': 'Secret12345',
            'password2': 'Secret12345',
        })
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertTrue(user.check_password('Secret12345'))

    def test_registration_form_password_mismatch(self):
        form = UserRegistrationForm(data={
            'phone_number': '+79990000007',
            'password1': 'Secret12345',
            'password2': 'SecretXXXXX',
        })
        self.assertFalse(form.is_valid())

    def test_phone_authentication_form_valid(self):
        form = PhoneAuthenticationForm(data={'phone_number': '+79990000005', 'password': 'Secret12345'})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.get_user(), self.user)

    def test_phone_authentication_form_invalid(self):
        form = PhoneAuthenticationForm(data={'phone_number': '+79990000005', 'password': 'bad'})
        self.assertFalse(form.is_valid())

    def test_admin_creation_form(self):
        form = UserAdminCreationForm(data={'phone_number': '+79990000008', 'password1': 'Secret12345', 'password2': 'Secret12345'})
        self.assertTrue(form.is_valid(), form.errors)
        user = form.save()
        self.assertTrue(user.check_password('Secret12345'))

    def test_admin_creation_form_password_mismatch(self):
        form = UserAdminCreationForm(data={'phone_number': '+79990000008', 'password1': 'Secret12345', 'password2': '123'})
        self.assertFalse(form.is_valid())

    def test_admin_change_form(self):
        form = UserAdminChangeForm(instance=self.user)
        self.assertIn('password', form.fields)


class ViewsAndAdminTests(TestCase):
    """Проверяет представления аккаунтов и регистрацию модели в админке."""

    def setUp(self):
        self.client = Client()
        self.user = User.objects.create_user(phone_number='+79990000009', password='Secret12345')

    def test_register_view(self):
        response = self.client.post(reverse('register'), data={
            'phone_number': '+79990000010',
            'password1': 'Secret12345',
            'password2': 'Secret12345',
        })
        self.assertRedirects(response, reverse('home'))
        self.assertTrue(User.objects.filter(phone_number='+79990000010').exists())

    def test_login_view(self):
        response = self.client.post(reverse('login'), data={'phone_number': '+79990000009', 'password': 'Secret12345'})
        self.assertRedirects(response, reverse('home'))

    def test_logout_view(self):
        self.client.login(phone_number='+79990000009', password='Secret12345')
        response = self.client.post(reverse('logout'))
        self.assertRedirects(response, reverse('home'))

    def test_user_str(self):
        self.assertEqual(str(self.user), '+79990000009')

    def test_user_admin_registered(self):
        ma = admin.site._registry[User]
        self.assertIsInstance(ma, UserAdmin)
