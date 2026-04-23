"""Менеджеры модели пользователя, зарегистрированного по номеру телефона."""

from django.contrib.auth.base_user import BaseUserManager


class UserManager(BaseUserManager):
    """Создаёт обычных пользователей и суперпользователей по номеру телефона."""

    def create_user(self, phone_number, password=None, **extra_fields):
        """Создаёт пользователя с обязательным номером телефона и паролем."""
        if not phone_number:
            raise ValueError("Phone number is required")

        user = self.model(phone_number=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number, password=None, **extra_fields):
        """Создаёт суперпользователя и валидирует обязательные флаги доступа."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")

        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(phone_number, password, **extra_fields)
