from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .forms import PostForm
from .models import Post

User = get_user_model()


class PostFormTest(TestCase):
    """Тесты формы публикации."""

    def test_form_is_valid(self):
        """Форма валидна с новыми полями."""
        form = PostForm(
            data={
                "title": "Test",
                "slug": "test",
                "content": "body",
                "is_paid": False,
                "is_published": True,
            }
        )
        self.assertTrue(form.is_valid())


class PostViewsTest(TestCase):
    """Тесты представлений публикаций."""

    def setUp(self):
        """Подготавливает данные для тестов."""
        self.user = User.objects.create_user(
            phone_number="+79990000001",
            password="testpass123",
        )
        self.paid_user = User.objects.create_user(
            phone_number="+79990000002",
            password="testpass123",
            has_paid_access=True,
        )

        self.free_post = Post.objects.create(
            author=self.user,
            title="Free",
            slug="free-post",
            content="free body",
            is_paid=False,
            is_published=True,
        )
        self.paid_post = Post.objects.create(
            author=self.user,
            title="Paid",
            slug="paid-post",
            content="paid body",
            is_paid=True,
            is_published=True,
        )

    def test_home_page_opens(self):
        """Главная страница открывается."""
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)

    def test_free_post_is_available_for_everyone(self):
        """Бесплатный пост доступен всем."""
        response = self.client.get(reverse("post_detail", kwargs={"slug": self.free_post.slug}))
        self.assertEqual(response.status_code, 200)

    def test_paid_post_redirects_anonymous_user(self):
        """Анонимный пользователь не может открыть платный пост."""
        response = self.client.get(reverse("post_detail", kwargs={"slug": self.paid_post.slug}))
        self.assertEqual(response.status_code, 302)

    def test_paid_post_is_available_for_paid_user(self):
        """Пользователь с оплаченным доступом может открыть платный пост."""
        self.client.login(phone_number="+79990000002", password="testpass123")
        response = self.client.get(reverse("post_detail", kwargs={"slug": self.paid_post.slug}))
        self.assertEqual(response.status_code, 200)

    def test_authenticated_user_can_create_post(self):
        """Авторизованный пользователь может создать пост."""
        self.client.login(phone_number="+79990000001", password="testpass123")
        response = self.client.post(
            reverse("post_create"),
            data={
                "title": "New post",
                "slug": "new-post",
                "content": "body",
                "is_paid": False,
                "is_published": True,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Post.objects.filter(slug="new-post").exists())