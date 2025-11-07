# crud/decorators.py
from django.shortcuts import redirect
from django.http import HttpResponseForbidden

def login_required_custom(view_func):
    def wrapper(request, *args, **kwargs):
        if 'user_id' not in request.session:
            return HttpResponseForbidden("403 Forbidden - You must log in first.")
        return view_func(request, *args, **kwargs)
    return wrapper
