"""Конфигурация приложения публикаций."""
from django.apps import AppConfig


class PostsConfig(AppConfig):
    """Подключает приложение posts к Django-проекту."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'posts'
