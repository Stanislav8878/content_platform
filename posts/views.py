from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import redirect
from django.views.generic import CreateView, DetailView, ListView

from .forms import PostForm
from .models import Post


class PaidPostAccessMixin:
    """Проверяет доступ пользователя к платному посту."""

    def dispatch(self, request, *args, **kwargs):
        """Ограничивает доступ к платным постам."""
        self.object = self.get_object()

        if self.object.is_paid:
            if not request.user.is_authenticated:
                messages.warning(
                    request,
                    "Для просмотра платной публикации нужно войти в аккаунт.",
                )
                return redirect("login")

            if not getattr(request.user, "has_paid_access", False):
                messages.warning(
                    request,
                    "Для просмотра платной публикации нужно оплатить доступ.",
                )
                return redirect("create_checkout_session")

        return super().dispatch(request, *args, **kwargs)


class HomeView(ListView):
    """Главная страница со списком опубликованных постов."""

    model = Post
    template_name = "posts/post_list.html"
    context_object_name = "posts"

    def get_queryset(self):
        """Возвращает только опубликованные посты."""
        return Post.objects.filter(is_published=True).select_related("author")


class PostDetailView(PaidPostAccessMixin, DetailView):
    """Детальная страница публикации."""

    model = Post
    template_name = "posts/post_detail.html"
    context_object_name = "post"

    def get_queryset(self):
        """Возвращает только опубликованные посты."""
        return Post.objects.filter(is_published=True).select_related("author")


class PostCreateView(LoginRequiredMixin, CreateView):
    """Создание новой публикации."""

    model = Post
    form_class = PostForm
    template_name = "posts/post_form.html"

    def form_valid(self, form):
        """Подставляет автора публикации."""
        form.instance.author = self.request.user
        messages.success(self.request, "Публикация успешно создана.")
        return super().form_valid(form)
