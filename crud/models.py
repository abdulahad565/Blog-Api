# models.py
from django.db import models
from ckeditor_uploader.fields import RichTextUploadingField
from django.urls import reverse
from django.utils.text import slugify
import random
from django.utils import timezone
from datetime import timedelta

class User(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=30)
    username = models.CharField(max_length=30, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=100)
    
    # Add role field
    ROLE_CHOICES = [
        ('viewer', 'Viewer'),
        ('editor', 'Editor'),
        ('admin', 'Admin'),
        ('none', 'Not Allowed'),
    ]
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='none')
    
    class Meta:
        db_table = 'users'

    def __str__(self):
        return f"{self.name} ({self.role})"
    
    # Permission methods
    def can_view(self):
        return self.role in ['viewer', 'editor', 'admin']
    
    def can_edit(self):
        return self.role in ['editor', 'admin']
    
    def can_delete(self):
        return self.role == 'admin'
    
    def can_create(self):
        return self.role in ['editor', 'admin']
    
    def is_admin(self):
        return self.role == 'admin'

class EmailOTP(models.Model):
    email = models.EmailField(unique=True)
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        return timezone.now() > self.created_at + timedelta(minutes=5)

class Blog(models.Model):
    title = models.CharField(max_length=100)
    author = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blogs')
    slug = models.SlugField(max_length=100, unique=True , blank=True)
    status = models.CharField(max_length=20, choices=[('draft', 'Draft'), ('published', 'Published')], default='draft')
    url= models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.title)
        self.url = reverse('render', kwargs={'slug': self.slug})
        super().save(*args, **kwargs)
        
    class Meta:
        ordering = ['-created_at']  
        db_table = 'blogs'

    def __str__(self):
        return self.title

class BlogContent(models.Model):
    blog = models.ForeignKey(Blog, on_delete=models.CASCADE, related_name='content')
    order = models.PositiveIntegerField(default=0)
    heading_text = models.CharField(max_length=200, blank=True, null=True)
    textarea_content = models.TextField(blank=True, null=True)
    editor_content = RichTextUploadingField(blank=True, null=True)
    image_url = models.URLField(blank=True, null=True)
    button_text = models.CharField(max_length=100, blank=True, null=True)
    button_link = models.URLField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'blog_contents'
        ordering = ['order']

    def __str__(self):
        return f"Block {self.order} - {self.blog.title}"