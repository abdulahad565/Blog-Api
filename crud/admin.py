from django.contrib import admin

# Register your models here.
# admin.py
from django.contrib import admin
from .models import User, Blog, BlogContent, EmailOTP

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ['name', 'username', 'email', 'role']
    list_editable = ['role'] 
    list_filter = ['role']
    search_fields = ['name', 'username', 'email']

admin.site.register(Blog)
admin.site.register(BlogContent)
admin.site.register(EmailOTP)