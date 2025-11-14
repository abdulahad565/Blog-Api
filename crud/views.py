from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponse, HttpResponseForbidden
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_protect
from django.core.mail import send_mail
from django.core.paginator import Paginator
from django.db.models import Count, Q
import random
import csv
from datetime import timedelta
from django.utils import timezone
from django.contrib.auth.hashers import check_password

# Local imports
from .models import User, Blog, BlogContent, EmailOTP
from .form import (
    BlogForm, BlogContentForm, EmailForm, 
    UserRegistrationForm, AdminLoginForm, 
    LoginForm, OTPVerificationForm
)
from .decorators import login_required_custom
from .permissions import role_required, viewer_required, editor_required, admin_required


# -------------------------------
# Admin Login View
# -------------------------------
class AdminLoginView:
    @staticmethod
    def admin_login(request):
        if request.method == 'POST':
            form = AdminLoginForm(request.POST)
            if form.is_valid():
                username = form.cleaned_data['username']
                password = form.cleaned_data['password']

                user = authenticate(request, username=username, password=password)
                if user and user.is_superuser:
                    login(request, user)
                    request.session['user_id'] = user.id
                    request.session['username'] = user.username
                    return redirect('admin_dashboard')
                else:
                    messages.error(request, "Invalid username or password.")
        else:
            form = AdminLoginForm()

        return render(request, 'crud/login.html', {'form': form})
    
    def admin_dashboard(request):
      users = User.objects.all()
      return render(request, 'admin.html', {'users': users})

    def update_user(request):
     if request.method == 'POST':
        user_id = request.POST.get('user_id')
        user = get_object_or_404(User, id=user_id)
        user.name = request.POST.get('name')
        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.role = request.POST.get('role')
        user.save()
        return redirect('admin_dashboard')

    def delete_user(request, id):
       user = get_object_or_404(User, id=id)
       user.delete()
       return redirect('admin_dashboard')


# -------------------------------
# User Login / Signup View
# -------------------------------
class Login_SignupView:
    @staticmethod
    def user_login(request):
        if request.method == 'POST':
            form = LoginForm(request.POST)
            if form.is_valid():
                username = form.cleaned_data['username']
                password = form.cleaned_data['password']

                # Manual authentication (no built-in auth system)
                try:
                    user = User.objects.get(username=username)
                    if user.password == password:  # Only works if stored in plain text (not recommended)
                        request.session['user_id'] = user.id
                        request.session['username'] = user.username
                        messages.success(request, f"Welcome, {user.username}!")
                        if user.role == 'none':
                            return HttpResponseForbidden("You don't have permission to access this page")
                        else:
                            return redirect('list_blogs')
                    else:
                        messages.error(request, "Incorrect password.")
                except User.DoesNotExist:
                    messages.error(request, "Invalid username or password.")
        else:
            form = LoginForm()
        return render(request, 'crud/login.html', {'form': form})

    @staticmethod
    def user_logout(request):
      # Check if user is actually logged in
       if 'user_id' in request.session:
        # User is logged in, perform logout
          username = request.session.get('username', 'User')
          request.session.flush()
          messages.success(request, f"Goodbye, {username}! You have been successfully logged out.")
       else:
        # User was not logged in
        messages.info(request, "You were not logged in.")
    
       return redirect('user_login')


# -------------------------------
# User Management (Admin only)
# -------------------------------
class UserListView:
    @staticmethod
    @admin_required
    @login_required_custom
    def list_users(request):
        users = User.objects.all()
        return render(request, 'crud/user_list.html', {'users': users})

    @staticmethod
    @admin_required
    @login_required_custom
    def update_user(request, pk):
        user = get_object_or_404(User, pk=pk)
        if request.method == 'POST':
            form = LoginForm(request.POST, instance=user)
            if form.is_valid():
                form.save()
                return redirect('list_users')
        else:
            form = LoginForm(instance=user)
        return render(request, 'crud/user_form.html', {'form': form})

    @staticmethod
    @admin_required
    @login_required_custom
    def delete_user(request, pk):
        user = get_object_or_404(User, pk=pk)
        if request.method == 'POST':
            user.delete()
            return redirect('list_users')
        return render(request, 'crud/user_confirm_delete.html', {'user': user})


# -------------------------------
# Blog Views
# -------------------------------
class BlogListView:
    @staticmethod
    def send_email(request):
        if request.method == 'POST':
            form = EmailForm(request.POST)
            if form.is_valid():
                email = form.cleaned_data['email']
                send_mail(
                    'Subject Here',
                    'Here is the message.',
                    'from-email@example.com',
                    [email],
                    fail_silently=False,
                )
                return render(request, 'crud/success.html')
        else:
            form = EmailForm()
        return render(request, 'crud/send_email.html', {'form': form})

    @staticmethod
    @viewer_required
    @login_required_custom
    def list_blogs(request):
        blogs = Blog.objects.select_related('author').all()
        return render(request, 'crud/blog_list.html', {'blogs': blogs})

    @staticmethod
    @viewer_required
    @login_required_custom
    def preview(request, slug):
        blog = get_object_or_404(Blog, slug=slug)
        contents = BlogContent.objects.filter(blog=blog).order_by('order')
        return render(request, 'crud/preview.html', {'blog': blog, 'contents': contents})

    @staticmethod
    @editor_required
    @login_required_custom
    def render(request, slug):
        blog = get_object_or_404(Blog, slug=slug)
        contents = BlogContent.objects.filter(blog=blog).order_by('order')
        if blog.status != 'published':
            return HttpResponseForbidden("<h1>Access Denied</h1>")
        return render(request, 'crud/render.html', {'blog': blog, 'contents': contents})

    @staticmethod
    @editor_required
    @login_required_custom
    def create_blog(request):
        if request.method == 'POST':
            form = BlogForm(request.POST)
            if form.is_valid():
                form.save()
                return redirect('list_blogs')
        else:
            form = BlogForm()
        return render(request, 'crud/blog_form.html', {'form': form})

    @staticmethod
    @editor_required
    @login_required_custom
    def update_blog(request, pk):
        blog = get_object_or_404(Blog, pk=pk)
        if request.method == 'POST':
            form = BlogForm(request.POST, instance=blog)
            if form.is_valid():
                form.save()
                return redirect('list_blogs')
        else:
            form = BlogForm(instance=blog)
        return render(request, 'crud/blog_form.html', {'form': form})

    @staticmethod
    @editor_required
    @login_required_custom
    def delete_blog(request, pk):
        blog = get_object_or_404(Blog, pk=pk)
        if request.method == 'POST':
            blog.delete()
            return redirect('list_blogs')
        return render(request, 'crud/blog_confirm_delete.html', {'blog': blog})


# -------------------------------
# Blog Content Views
# -------------------------------
class BlogContentListView:
    @staticmethod
    @viewer_required
    @login_required_custom
    def list_blog_contents(request):
        contents = BlogContent.objects.select_related('blog').all()
        return render(request, 'crud/blog_content_list.html', {'contents': contents})

    @staticmethod
    @viewer_required
    @login_required_custom
    def list_blog_contents_id(request, blog_id):
        blog = get_object_or_404(Blog, id=blog_id)
        contents = BlogContent.objects.filter(blog=blog).order_by('order')
        return render(request, "crud/blog_content_list.html", {"contents": contents, "blog": blog})

    @staticmethod
    @editor_required
    @login_required_custom
    def create_blog_content(request):
        if request.method == 'POST':
            form = BlogContentForm(request.POST)
            if form.is_valid():
                content = form.save(commit=False)
                content.save()
                return redirect('list_blog_contents_id', blog_id=content.blog.id)
        else:
            blog_id = request.GET.get('blog_id')
            form = BlogContentForm(initial={'blog': blog_id}) if blog_id else BlogContentForm()
        return render(request, 'crud/blog_content_form.html', {'form': form})

    @staticmethod
    @editor_required
    @login_required_custom
    def update_blog_content(request, pk):
        content = get_object_or_404(BlogContent, pk=pk)
        if request.method == 'POST':
            form = BlogContentForm(request.POST, instance=content)
            if form.is_valid():
                form.save()
                return redirect('list_blog_contents_id', blog_id=content.blog.id)
        else:
            form = BlogContentForm(instance=content)
        return render(request, 'crud/blog_content_form.html', {'form': form, 'editing': True})

    @staticmethod
    @editor_required
    @login_required_custom
    def delete_blog_content(request, pk):
        content = get_object_or_404(BlogContent, pk=pk)
        blog_id = content.blog.id
        if request.method == 'POST':
            content.delete()
            return redirect('list_blog_contents_id', blog_id=blog_id)
        return render(request, 'crud/blog_content_confirm_delete.html', {'content': content})


# -------------------------------
# OTP and Registration
# -------------------------------
def send_otp(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            username = form.cleaned_data['username']
            if User.objects.filter(email=email).exists():
                messages.error(request, "Email already registered!")
                return redirect('send_otp')
            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already taken!")
                return redirect('send_otp')

            otp = str(random.randint(100000, 999999))
            EmailOTP.objects.update_or_create(email=email, defaults={'otp': otp})
            send_mail(
                'Your OTP Code',
                f'Your OTP code is {otp}. It will expire in 5 minutes.',
                'your_email@gmail.com',
                [email],
                fail_silently=False,
            )
            request.session['temp_user_data'] = form.cleaned_data
            messages.success(request, f"OTP sent to {email}. Please verify it.")
            return redirect('verify_otp')
    else:
        form = UserRegistrationForm()
    return render(request, 'crud/send_otp.html', {'form': form})


def verify_otp(request):
    if request.method == 'POST':
        form = OTPVerificationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            otp = form.cleaned_data['otp']
            try:
                record = EmailOTP.objects.get(email=email)
            except EmailOTP.DoesNotExist:
                messages.error(request, "Invalid email or OTP.")
                return redirect('verify_otp')

            if record.is_expired():
                messages.error(request, "OTP expired. Please register again.")
                record.delete()
                return redirect('send_otp')

            if record.otp != otp:
                messages.error(request, "Incorrect OTP.")
                return redirect('verify_otp')

            user_data = request.session.get('temp_user_data')
            if not user_data:
                messages.error(request, "Session expired. Please register again.")
                return redirect('send_otp')

            User.objects.create(
                username=user_data['username'],
                email=user_data['email'],
                password=user_data['password'],
                name=user_data.get('name', '')
            )
            record.delete()
            del request.session['temp_user_data']
            messages.success(request, f"User {user_data['username']} created successfully!")
            return redirect('user_login')
    else:
        form = OTPVerificationForm()
    return render(request, 'crud/verify_otp.html', {'form': form})


# -------------------------------
# Admin Dashboard and Exports
# -------------------------------
class AdminView:
    @staticmethod
    
    def admin_dashboard(request):
        total_users = User.objects.count()
        total_blogs = Blog.objects.count()
        published_blogs = Blog.objects.filter(status='published').count()
        draft_blogs = Blog.objects.filter(status='draft').count()

        role_counts = User.objects.values('role').annotate(count=Count('id'))
        role_distribution = {
            item['role']: (item['count'] / total_users) * 100 if total_users > 0 else 0
            for item in role_counts
        }

        recent_blogs = Blog.objects.select_related('author').order_by('-created_at')[:5]

        users = User.objects.all().order_by('-id')
        search_query = request.GET.get('search', '')
        if search_query:
            users = users.filter(
                Q(name__icontains=search_query) |
                Q(username__icontains=search_query) |
                Q(email__icontains=search_query)
            )

        role_filter = request.GET.get('role_filter', '')
        if role_filter:
            users = users.filter(role=role_filter)

        paginator = Paginator(users, 10)
        users_page = paginator.get_page(request.GET.get('page'))

        context = {
            'total_users': total_users,
            'total_blogs': total_blogs,
            'published_blogs': published_blogs,
            'draft_blogs': draft_blogs,
            'role_distribution': role_distribution,
            'recent_blogs': recent_blogs,
            'users': users_page,
            'search_query': search_query,
            'role_filter': role_filter,
        }

        return render(request, 'crud/admin.html', context)

    @staticmethod
    @admin_required
    def update_user_role(request, user_id):
        if request.method == 'POST':
            try:
                user = User.objects.get(id=user_id)
                new_role = request.POST.get('role')
                if new_role in ['none', 'viewer', 'editor', 'admin']:
                    user.role = new_role
                    user.save()
                    messages.success(request, f'Updated {user.username}\'s role to {new_role}')
                else:
                    messages.error(request, 'Invalid role selected')
            except User.DoesNotExist:
                messages.error(request, 'User not found')

        return redirect('admin_dashboard')

    @staticmethod
    @admin_required
    def clear_expired_otps(request):
        if request.method == 'POST':
            expired_otps = EmailOTP.objects.filter(
                created_at__lt=timezone.now() - timedelta(minutes=5)
            )
            count = expired_otps.count()
            expired_otps.delete()
            messages.success(request, f'Cleared {count} expired OTPs')
        return redirect('admin_dashboard')

    @staticmethod
    @admin_required
    def export_users_csv(request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="users.csv"'

        writer = csv.writer(response)
        writer.writerow(['ID', 'Name', 'Username', 'Email', 'Role', 'Joined Date'])

        users = User.objects.all()
        for user in users:
            writer.writerow([
                user.id,
                user.name,
                user.username,
                user.email,
                user.role,
                getattr(user, 'created_at', 'N/A'),
            ])
        return response

    @staticmethod
    @admin_required
    def export_blogs_csv(request):
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="blogs.csv"'

        writer = csv.writer(response)
        writer.writerow(['ID', 'Title', 'Author', 'Status', 'Slug', 'Created Date'])

        blogs = Blog.objects.select_related('author').all()
        for blog in blogs:
            writer.writerow([
                blog.id,
                blog.title,
                blog.author.username,
                blog.status,
                blog.slug,
                blog.created_at.strftime('%Y-%m-%d'),
            ])
        return response
