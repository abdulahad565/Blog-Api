from django.urls import path
from .views import UserListView, BlogListView, BlogContentListView, Login_SignupView
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    # User URLs
    path("", TemplateView.as_view(template_name='crud/base.html'), name="base_page"),
    
    path("users/", UserListView.list_users, name="list_users"),
    path("logout/", Login_SignupView.user_logout, name="user_logout"),
    path("login/", Login_SignupView.user_login, name="user_login"),
    path("users/<int:pk>/update/", UserListView.update_user, name="update_user"),
    path("users/<int:pk>/delete/", UserListView.delete_user, name="delete_user"),
    path('users/register/', views.send_otp, name='send_otp'),
    path('user/verify-otp/', views.verify_otp, name='verify_otp'),
    # Blog URLs
    path("blogs/", BlogListView.list_blogs, name="list_blogs"),
    path("blogs/create/", BlogListView.create_blog, name="create_blog"),
    path("blogs/<int:pk>/update/", BlogListView.update_blog, name="update_blog"),
    path("blogs/<int:pk>/delete/", BlogListView.delete_blog, name="delete_blog"),
    path("blogs/<slug:slug>/", BlogListView.render, name="render"),
    path("blogs/preview/<slug:slug>/", BlogListView.preview, name="preview"),
    path("blogs/send_email/", BlogListView.send_email, name="send_email"),

    # Blog Content URLs
    path(
        "blog_contents/",
        BlogContentListView.list_blog_contents,
        name="list_blog_contents",
    ),
    path(
        "blog_contents/<int:blog_id>/",
        BlogContentListView.list_blog_contents_id,
        name="list_blog_contents_id",
    ),
    path(
        "blog-contents/create/",
        BlogContentListView.create_blog_content,
        name="create_blog_content",
    ),
    path(
        "blog-contents/<int:pk>/update/",
        BlogContentListView.update_blog_content,
        name="update_blog_content",
    ),
    path(
        "blog-contents/<int:pk>/delete/",
        BlogContentListView.delete_blog_content,
        name="delete_blog_content",
    ),
]
