from django.urls import path
from .views import UserListView, BlogListView, BlogContentListView, Login_SignupView, AdminView, AdminLoginView
from django.views.generic import TemplateView

from . import views

urlpatterns = [
    # User URLs
    path("", TemplateView.as_view(template_name='crud/base.html'), name="base_page"),
    path("admin1/login" , AdminLoginView.admin_login , name = "admin_login"),
    path('update-user/', AdminLoginView.update_user, name='update_user'),
    path('delete-user/<int:id>/', AdminLoginView.delete_user, name='delete_user'),
    
    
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
    path("admin1/dashboard/", AdminView.admin_dashboard, name="admin_dashboard"),
    path("admin1/users/<int:user_id>/update-role/", AdminView.update_user_role, name="update_user_role"),
    path("admin1/clear-otps/", AdminView.clear_expired_otps, name="clear_expired_otps"),
    path("admin1/export/users/csv/", AdminView.export_users_csv, name="export_users_csv"),
    path("admin1/export/blogs/csv/", AdminView.export_blogs_csv, name="export_blogs_csv"),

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
