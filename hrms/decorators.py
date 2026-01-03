from functools import wraps
from django.shortcuts import redirect
from django.contrib import messages


def admin_hr_required(view_func):
    """Decorator to check if user is Admin-HR"""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('login')
        if not request.user.is_admin_hr():
            messages.error(request, 'Access denied. Admin-HR privileges required.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def employee_required(view_func):
    """Decorator to check if user is Employee"""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('login')
        if not request.user.is_employee():
            messages.error(request, 'Access denied. Employee privileges required.')
            return redirect('dashboard')
        return view_func(request, *args, **kwargs)
    return _wrapped_view


def login_required_custom(view_func):
    """Custom login required decorator"""
    @wraps(view_func)
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            messages.error(request, 'Please login to access this page.')
            return redirect('login')
        return view_func(request, *args, **kwargs)
    return _wrapped_view

