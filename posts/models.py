from django.conf import settings
from django.db import models
from django.urls import reverse


class Post(models.Model):
    """Модель публикации на платформе."""

    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="posts",
        verbose_name="Автор",
    )
    title = models.CharField(
        max_length=255,
        verbose_name="Заголовок",
    )
    slug = models.SlugField(
        unique=True,
        verbose_name="Слаг",
    )
    content = models.TextField(
        verbose_name="Содержимое",
    )
    is_paid = models.BooleanField(
        default=False,
        verbose_name="Платный пост",
        help_text="Если включено, пост доступен только после оплаты.",
    )
    is_published = models.BooleanField(
        default=True,
        verbose_name="Опубликован",
    )
    created_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="Дата создания",
    )
    updated_at = models.DateTimeField(
        auto_now=True,
        verbose_name="Дата обновления",
    )

    class Meta:
        verbose_name = "Пост"
        verbose_name_plural = "Посты"
        ordering = ("-created_at",)

    def __str__(self) -> str:
        """Возвращает заголовок поста."""
        return self.title

    def get_absolute_url(self):
        """Возвращает URL детальной страницы поста."""
        return reverse("post_detail", kwargs={"slug": self.slug})
