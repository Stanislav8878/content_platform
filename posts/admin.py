from django.contrib import admin

from .models import Post


@admin.register(Post)
class PostAdmin(admin.ModelAdmin):
    """Настройки отображения постов в административной панели."""

    list_display = ("id", "title", "is_paid", "is_published", "created_at")
    list_filter = ("is_paid", "is_published", "created_at")
    search_fields = ("title", "content", "slug", "author__phone_number")
    prepopulated_fields = {"slug": ("title",)}
    readonly_fields = ("created_at", "updated_at")
    ordering = ("-created_at",)