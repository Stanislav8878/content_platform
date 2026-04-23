from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models


class UserManager(BaseUserManager):
    """Менеджер пользователя с авторизацией по номеру телефона."""

    def create_user(self, phone_number: str, password: str | None = None, **extra_fields):
        """Создаёт обычного пользователя."""
        if not phone_number:
            raise ValueError("Phone number is required")
        user = self.model(phone_number=phone_number, username=phone_number, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, phone_number: str, password: str, **extra_fields):
        """Создаёт суперпользователя."""
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_active", True)

        if extra_fields.get("is_staff") is not True:
            raise ValueError("Superuser must have is_staff=True.")
        if extra_fields.get("is_superuser") is not True:
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(phone_number, password, **extra_fields)

class User(AbstractUser):
    """Пользователь платформы."""

    username = models.CharField(max_length=150, unique=True, blank=True)
    phone_number = models.CharField(max_length=20, unique=True, verbose_name="Номер телефона")
    has_paid_access = models.BooleanField(default=False, verbose_name="Оплачен доступ")

    USERNAME_FIELD = "phone_number"
    REQUIRED_FIELDS: list[str] = []

    objects = UserManager()

    def __str__(self) -> str:
        """Возвращает строковое представление пользователя."""
        return self.phone_number