# permissions.py
from django.http import HttpResponseForbidden
from django.shortcuts import redirect
from functools import wraps

def role_required(allowed_roles):
    """
    Decorator to check if user has required role
    Usage: @role_required(['admin', 'editor'])
    """
    def decorator(view_func):
        @wraps(view_func)
        def wrapper(request, *args, **kwargs):
            if not request.session.get('user_id'):
                return redirect('user_login')
            
            try:
                from .models import User
                user = User.objects.get(id=request.session['user_id'])
                
                if user.role in allowed_roles or user.role == 'admin':
                    return view_func(request, *args, **kwargs)
                else:
                    return HttpResponseForbidden("You don't have permission to access this page")
                    
            except User.DoesNotExist:
                return redirect('user_login')
        return wrapper
    return decorator

# Specific role decorators
def viewer_required(view_func):
    return role_required(['viewer', 'editor', 'admin'])(view_func)

def editor_required(view_func):
    return role_required(['editor', 'admin'])(view_func)

def admin_required(view_func):
    return role_required(['admin'])(view_func)
