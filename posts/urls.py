from django.urls import path

from .views import HomeView, PostCreateView, PostDetailView

urlpatterns = [
    path("", HomeView.as_view(), name="home"),
    path("create/", PostCreateView.as_view(), name="post_create"),
    path("posts/<slug:slug>/", PostDetailView.as_view(), name="post_detail"),
]
