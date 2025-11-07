from django.shortcuts import render, redirect, get_object_or_404
from .models import User, Blog, BlogContent
from .form import  BlogForm, BlogContentForm, EmailForm
from django.core.mail import send_mail
from django.shortcuts import render, redirect
from django.core.mail import send_mail
from django.contrib import messages
from .models import EmailOTP, User
from .form import UserRegistrationForm
import random
from django.views.decorators.csrf import csrf_protect
from .decorators import login_required_custom
from django.http import HttpResponseForbidden

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from .form import LoginForm
from django.views.decorators.http import require_http_methods
# -------------------------------
# USER CRUD (Keep as is)
# -------------------------------


class Login_SignupView:
    
    def user_login(request):
        if request.method == 'POST':
            form = LoginForm(request.POST)
            if form.is_valid():
                username = form.cleaned_data['username']
                password = form.cleaned_data['password']

                try:
                    
                    user = User.objects.get(username=username, password=password)
                    
                    request.session['user_id'] = user.id
                    request.session['username'] = user.username
                    messages.success(request, f"Welcome, {user.name}!")
                    return redirect('list_users')  
                except User.DoesNotExist:
                    # Invalid credentials
                    messages.error(request, "Invalid username or password.")
        else:
            form = LoginForm()

        return render(request, 'crud/login.html', {'form': form})
    
    @require_http_methods(["POST"])
    def user_logout(request):
      request.session.flush()  # clears all session data
      messages.success(request, "You have been logged out.")
      return render(request, 'crud/base.html')
    
    
    
    

class UserListView:
    @login_required_custom
    def list_users(request):
        users = User.objects.all()
        return render(request, 'crud/user_list.html', {'users': users})
    



    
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
    @login_required_custom
    def delete_user(request, pk):
        user = get_object_or_404(User, pk=pk)
        if request.method == 'POST':
            user.delete()
            return redirect('list_users')
        return render(request, 'crud/user_confirm_delete.html', {'user': user})


# -------------------------------
# BLOG CRUD (Keep as is)
# -------------------------------




class BlogListView:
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
    @login_required_custom
    def list_blogs(request):
        blogs = Blog.objects.select_related('author').all()
        return render(request, 'crud/blog_list.html', {'blogs': blogs})
    
    @login_required_custom
    def preview(request, slug):
        blog = get_object_or_404(Blog, slug=slug)
        contents = BlogContent.objects.filter(blog__slug=slug).order_by('order')
        return render(request, 'crud/preview.html', {'blog': blog, 'contents': contents})
    
    
    
    
    @login_required_custom
    def render(request, slug):
        blog = get_object_or_404(Blog, slug=slug)
        contents = BlogContent.objects.filter(blog__slug=slug).order_by('order')
        if blog.status != 'published':
            return  HttpResponseForbidden("<h1>Access Denied</h1>")
        return render(request, 'crud/render.html', {'blog': blog, 'contents': contents})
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
    @login_required_custom
    def delete_blog(request, pk):
        blog = get_object_or_404(Blog, pk=pk)
        if request.method == 'POST':
            blog.delete()
            return redirect('list_blogs')
        return render(request, 'crud/blog_confirm_delete.html', {'blog': blog})


# -------------------------------
# BLOG CONTENT CRUD (Updated)
# -------------------------------
class BlogContentListView:
    @login_required_custom
    def list_blog_contents(request):
        contents = BlogContent.objects.select_related('blog').all()
        return render(request, 'crud/blog_content_list.html', {'contents': contents})
    @login_required_custom
    def list_blog_contents_id(request, blog_id):
        blog = get_object_or_404(Blog, id=blog_id)
        contents = BlogContent.objects.filter(blog=blog).order_by('order')
        return render(request, "crud/blog_content_list.html", {"contents": contents, "blog": blog})
    @login_required_custom
    def create_blog_content(request):
        if request.method == 'POST':
            form = BlogContentForm(request.POST)
            if form.is_valid():
                content = form.save(commit=False)
                
                # Clear fields that user didn't select
                if not form.cleaned_data.get('use_heading'):
                    content.heading_text = None
                if not form.cleaned_data.get('use_textarea'):
                    content.textarea_content = None
                if not form.cleaned_data.get('use_editor'):
                    content.editor_content = None
                if not form.cleaned_data.get('use_image'):
                    content.image_url = None
                if not form.cleaned_data.get('use_button'):
                    content.button_text = None
                    content.button_link = None
                
                content.save()
                return redirect('list_blog_contents_id', blog_id=content.blog.id)
        else:
            blog_id = request.GET.get('blog_id')
            if blog_id:
                form = BlogContentForm(initial={'blog': blog_id})
            else:
                form = BlogContentForm()
        
        return render(request, 'crud/blog_content_form.html', {'form': form})
    @login_required_custom
    def update_blog_content(request, pk):
        content = get_object_or_404(BlogContent, pk=pk)
        if request.method == 'POST':
            form = BlogContentForm(request.POST, instance=content)
            if form.is_valid():
                content = form.save(commit=False)
                
                # Clear fields that user didn't select
                if not form.cleaned_data.get('use_heading'):
                    content.heading_text = None
                if not form.cleaned_data.get('use_textarea'):
                    content.textarea_content = None
                if not form.cleaned_data.get('use_editor'):
                    content.editor_content = None
                if not form.cleaned_data.get('use_image'):
                    content.image_url = None
                if not form.cleaned_data.get('use_button'):
                    content.button_text = None
                    content.button_link = None
                
                content.save()
                return redirect('list_blog_contents_id', blog_id=content.blog.id)
        else:
            # Pre-check checkboxes based on existing data
            initial_data = {
                'use_heading': bool(content.heading_text),
                'use_textarea': bool(content.textarea_content),
                'use_editor': bool(content.editor_content),
                'use_image': bool(content.image_url),
                'use_button': bool(content.button_text and content.button_link),
            }
            form = BlogContentForm(instance=content, initial=initial_data)
        
        return render(request, 'crud/blog_content_form.html', {
            'form': form,
            'editing': True
        })
    @login_required_custom
    def delete_blog_content(request, pk):
        content = get_object_or_404(BlogContent, pk=pk)
        blog_id = content.blog.id
        if request.method == 'POST':
            content.delete()
            return redirect('list_blog_contents_id', blog_id=blog_id)
        return render(request, 'crud/blog_content_confirm_delete.html', {'content': content})



# views.py


def send_otp(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            username = form.cleaned_data['username']

            # Check if email or username already exists
            if User.objects.filter(email=email).exists():
                messages.error(request, "Email already registered!")
                return redirect('send_otp')
            if User.objects.filter(username=username).exists():
                messages.error(request, "Username already taken!")
                return redirect('send_otp')

            # Generate OTP
            otp = str(random.randint(100000, 999999))

            # Save OTP to DB
            EmailOTP.objects.update_or_create(email=email, defaults={'otp': otp})

            # Send OTP email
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


from .form import OTPVerificationForm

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

            
            user = User.objects.create(
                name=user_data['name'],
                username=user_data['username'],
                email=user_data['email'],
                password=user_data['password']  # You can hash later
            )

            # Clean up
            record.delete()
            del request.session['temp_user_data']

            messages.success(request, f"User {user.username} created successfully!")
            return redirect('user_login')  # or any success page
    else:
        form = OTPVerificationForm()
    return render(request, 'crud/verify_otp.html', {'form': form})

