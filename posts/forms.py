from django import forms

from .models import Post


class PostForm(forms.ModelForm):
    """Форма создания и редактирования поста."""

    class Meta:
        model = Post
        fields = ["title", "slug", "content", "is_paid", "is_published"]
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Введите заголовок",
                }
            ),
            "slug": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "unikalnyy-slug-posta",
                }
            ),
            "content": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 10,
                    "placeholder": "Введите содержимое публикации",
                }
            ),
            "is_paid": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                }
            ),
            "is_published": forms.CheckboxInput(
                attrs={
                    "class": "form-check-input",
                }
            ),
        }
