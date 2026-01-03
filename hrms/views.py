from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count, Sum
from django.utils import timezone
from datetime import date, timedelta, datetime
from .models import User, EmployeeProfile, Attendance, Leave, Payroll, Company, LeaveAllocation
from .forms import CreateEmployeeForm, EmployeeProfileForm, AttendanceForm, LeaveForm, PayrollForm, PasswordChangeFormCustom
from .decorators import admin_hr_required, employee_required


def login_view(request):
    """User Login View - Accepts Login ID (Employee ID) or Email"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        login_id = request.POST.get('login_id', '').strip()
        password = request.POST.get('password')
        
        if login_id and password:
            # Try to find user by Employee ID or Email
            try:
                user = User.objects.get(Q(employee_id=login_id) | Q(email=login_id))
                user = authenticate(request, username=user.username, password=password)
                if user is not None:
                    login(request, user)
                    # Check if password needs to be changed
                    if not user.password_changed:
                        messages.warning(request, 'Please change your auto-generated password.')
                        return redirect('change_password')
                    messages.success(request, f'Welcome back, {user.email}!')
                    return redirect('dashboard')
                else:
                    messages.error(request, 'Invalid Login ID/Email or password.')
            except User.DoesNotExist:
                messages.error(request, 'Invalid Login ID/Email or password.')
        else:
            messages.error(request, 'Please provide Login ID/Email and password.')
    
    return render(request, 'hrms/login.html')


@login_required
def logout_view(request):
    """User Logout View"""
    from django.contrib.auth import logout
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')


@login_required
def change_password(request):
    """Change Password View - Required for first-time login"""
    if request.method == 'POST':
        form = PasswordChangeFormCustom(request.user, request.POST)
        if form.is_valid():
            user = form.save()
            user.password_changed = True
            user.save()
            update_session_auth_hash(request, user)
            messages.success(request, 'Your password has been changed successfully!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = PasswordChangeFormCustom(request.user)
    
    return render(request, 'hrms/change_password.html', {'form': form})


# @login_required
@admin_hr_required
def create_employee(request):
    """Create New Employee (Admin/HR only)"""
    if request.method == 'POST':
        form = CreateEmployeeForm(request.POST)
        if form.is_valid():
            user, auto_password = form.save()
            messages.success(
                request, 
                f'Employee created successfully! Employee ID: {user.employee_id}, Auto-generated Password: {auto_password}'
            )
            return redirect('employee_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = CreateEmployeeForm()
    
    return render(request, 'hrms/create_employee.html', {'form': form})


# @login_required
def dashboard(request):
    """Dashboard View - Redirects based on role"""
    user = request.user
    
    if user.is_admin_hr():
        return redirect('admin_dashboard')
    else:
        return redirect('employee_dashboard')


# @login_required
@employee_required
def employee_dashboard(request):
    """Employee Dashboard"""
    user = request.user
    profile = getattr(user, 'profile', None)
    
    # Get recent attendance (last 7 days)
    recent_attendances = Attendance.objects.filter(employee=user).order_by('-date')[:7]
    
    # Get pending leave requests
    pending_leaves = Leave.objects.filter(employee=user, status='pending').order_by('-created_at')[:5]
    
    # Get recent payroll
    recent_payroll = Payroll.objects.filter(employee=user).order_by('-year', '-month')[:1]
    
    # Today's attendance
    today_attendance = Attendance.objects.filter(employee=user, date=date.today()).first()
    
    # Statistics
    total_leaves = Leave.objects.filter(employee=user).count()
    approved_leaves = Leave.objects.filter(employee=user, status='approved').count()
    pending_leaves_count = Leave.objects.filter(employee=user, status='pending').count()
    
    context = {
        'user': user,
        'profile': profile,
        'recent_attendances': recent_attendances,
        'pending_leaves': pending_leaves,
        'recent_payroll': recent_payroll[0] if recent_payroll else None,
        'today_attendance': today_attendance,
        'total_leaves': total_leaves,
        'approved_leaves': approved_leaves,
        'pending_leaves_count': pending_leaves_count,
    }
    
    return render(request, 'hrms/employee_dashboard.html', context)


@login_required
@admin_hr_required
def admin_dashboard(request):
    """Admin/HR Dashboard"""
    # Total employees
    total_employees = User.objects.filter(role='employee').count()
    
    # Today's attendance stats
    today = date.today()
    today_present = Attendance.objects.filter(date=today, status='present').count()
    today_absent = Attendance.objects.filter(date=today, status='absent').count()
    today_on_leave = Attendance.objects.filter(date=today, status='leave').count()
    
    # Pending leave requests
    pending_leaves = Leave.objects.filter(status='pending').order_by('-created_at')[:10]
    
    # Recent employees
    recent_employees = User.objects.filter(role='employee').order_by('-date_joined')[:5]
    
    # Monthly payroll summary
    current_month = date.today().month
    current_year = date.today().year
    monthly_payroll = Payroll.objects.filter(month=current_month, year=current_year).aggregate(
        total=Sum('net_salary')
    )['total'] or 0
    
    context = {
        'total_employees': total_employees,
        'today_present': today_present,
        'today_absent': today_absent,
        'today_on_leave': today_on_leave,
        'pending_leaves': pending_leaves,
        'recent_employees': recent_employees,
        'monthly_payroll': monthly_payroll,
    }
    
    return render(request, 'hrms/admin_dashboard.html', context)


# @login_required
def profile_view(request, user_id=None):
    """Profile View - Employee can view own, Admin can view any"""
    if user_id and request.user.is_admin_hr():
        profile_user = get_object_or_404(User, id=user_id)
    else:
        profile_user = request.user
    
    profile = getattr(profile_user, 'profile', None)
    
    if request.method == 'POST':
        if profile:
            form = EmployeeProfileForm(request.POST, request.FILES, instance=profile)
        else:
            form = EmployeeProfileForm(request.POST, request.FILES)
        
        if form.is_valid():
            profile_obj = form.save(commit=False)
            profile_obj.user = profile_user
            profile_obj.save()
            messages.success(request, 'Profile updated successfully!')
            if request.user.is_admin_hr() and profile_user.id != request.user.id:
                return redirect('profile_view_with_id', user_id=profile_user.id)
            return redirect('profile_view')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        if profile:
            form = EmployeeProfileForm(instance=profile)
        else:
            form = EmployeeProfileForm()
    
    context = {
        'profile_user': profile_user,
        'profile': profile,
        'form': form,
        'can_edit': request.user.is_admin_hr() or request.user == profile_user,
    }
    
    return render(request, 'hrms/profile.html', context)


@login_required
def attendance_list(request, user_id=None):
    """Attendance List View"""
    if user_id and request.user.is_admin_hr():
        view_user = get_object_or_404(User, id=user_id)
    else:
        view_user = request.user
    
    # Get date range
    end_date = date.today()
    start_date = end_date - timedelta(days=30)
    
    attendances = Attendance.objects.filter(employee=view_user, date__gte=start_date, date__lte=end_date).order_by('-date')
    
    context = {
        'view_user': view_user,
        'attendances': attendances,
        'start_date': start_date,
        'end_date': end_date,
    }
    
    return render(request, 'hrms/attendance_list.html', context)


@login_required
def attendance_checkin(request):
    """Check-in View"""
    user = request.user
    today = date.today()
    
    # Check if already checked in
    attendance, created = Attendance.objects.get_or_create(
        employee=user,
        date=today,
        defaults={'status': 'present', 'check_in': timezone.now().time()}
    )
    
    if not created:
        if attendance.check_in:
            messages.warning(request, 'You have already checked in today.')
        else:
            attendance.check_in = timezone.now().time()
            attendance.status = 'present'
            attendance.calculate_hours()
            attendance.save()
            messages.success(request, 'Check-in recorded successfully!')
    else:
        messages.success(request, 'Check-in recorded successfully!')
    
    return redirect('employee_dashboard')


@login_required
def attendance_checkout(request):
    """Check-out View"""
    user = request.user
    today = date.today()
    
    try:
        attendance = Attendance.objects.get(employee=user, date=today)
        if attendance.check_out:
            messages.warning(request, 'You have already checked out today.')
        else:
            attendance.check_out = timezone.now().time()
            attendance.calculate_hours()
            attendance.save()
            messages.success(request, 'Check-out recorded successfully!')
    except Attendance.DoesNotExist:
        messages.error(request, 'Please check in first.')
    
    return redirect('employee_dashboard')


@login_required
@admin_hr_required
def attendance_create(request, user_id=None):
    """Create/Edit Attendance (Admin only)"""
    if user_id:
        view_user = get_object_or_404(User, id=user_id)
    else:
        view_user = request.user
    
    if request.method == 'POST':
        attendance_id = request.POST.get('attendance_id')
        if attendance_id:
            attendance = get_object_or_404(Attendance, id=attendance_id, employee=view_user)
            form = AttendanceForm(request.POST, instance=attendance)
        else:
            form = AttendanceForm(request.POST)
        
        if form.is_valid():
            attendance = form.save(commit=False)
            attendance.employee = view_user
            attendance.calculate_hours()
            attendance.save()
            messages.success(request, 'Attendance recorded successfully!')
            return redirect('attendance_list', user_id=user_id)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = AttendanceForm()
    
    context = {
        'form': form,
        'view_user': view_user,
    }
    
    return render(request, 'hrms/attendance_form.html', context)


@login_required
def leave_list(request, user_id=None):
    """Leave List View"""
    if user_id and request.user.is_admin_hr():
        view_user = get_object_or_404(User, id=user_id)
    else:
        view_user = request.user
    
    leaves = Leave.objects.filter(employee=view_user).order_by('-created_at')
    
    context = {
        'view_user': view_user,
        'leaves': leaves,
    }
    
    return render(request, 'hrms/leave_list.html', context)


@login_required
def leave_create(request):
    """Create Leave Request"""
    if request.method == 'POST':
        form = LeaveForm(request.POST, request.FILES)
        if form.is_valid():
            leave = form.save(commit=False)
            leave.employee = request.user
            leave.save()
            messages.success(request, 'Leave request submitted successfully!')
            return redirect('leave_list')
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = LeaveForm()
    
    return render(request, 'hrms/leave_form.html', {'form': form})


@login_required
@admin_hr_required
def leave_approve(request, leave_id):
    """Approve Leave Request (Admin only)"""
    leave = get_object_or_404(Leave, id=leave_id)
    
    if request.method == 'POST':
        leave.status = 'approved'
        leave.approved_by = request.user
        leave.admin_comment = request.POST.get('admin_comment', '')
        leave.save()
        messages.success(request, 'Leave request approved!')
        return redirect('admin_dashboard')
    
    return render(request, 'hrms/leave_approve.html', {'leave': leave})


@login_required
@admin_hr_required
def leave_reject(request, leave_id):
    """Reject Leave Request (Admin only)"""
    leave = get_object_or_404(Leave, id=leave_id)
    
    if request.method == 'POST':
        leave.status = 'rejected'
        leave.approved_by = request.user
        leave.admin_comment = request.POST.get('admin_comment', '')
        leave.save()
        messages.success(request, 'Leave request rejected!')
        return redirect('admin_dashboard')
    
    return render(request, 'hrms/leave_reject.html', {'leave': leave})


@login_required
def payroll_list(request, user_id=None):
    """Payroll List View"""
    if user_id and request.user.is_admin_hr():
        view_user = get_object_or_404(User, id=user_id)
    else:
        view_user = request.user
    
    payrolls = Payroll.objects.filter(employee=view_user).order_by('-year', '-month')
    
    context = {
        'view_user': view_user,
        'payrolls': payrolls,
    }
    
    return render(request, 'hrms/payroll_list.html', context)


@login_required
@admin_hr_required
def payroll_create(request, user_id):
    """Create/Edit Payroll (Admin only)"""
    view_user = get_object_or_404(User, id=user_id)
    
    payroll_id = request.GET.get('payroll_id') or request.POST.get('payroll_id')
    payroll = None
    
    if payroll_id:
        payroll = get_object_or_404(Payroll, id=payroll_id, employee=view_user)
    
    if request.method == 'POST':
        if payroll:
            form = PayrollForm(request.POST, instance=payroll)
        else:
            form = PayrollForm(request.POST)
        
        if form.is_valid():
            payroll_obj = form.save(commit=False)
            payroll_obj.employee = view_user
            payroll_obj.save()
            messages.success(request, 'Payroll updated successfully!')
            return redirect('payroll_list', user_id=user_id)
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        if payroll:
            form = PayrollForm(instance=payroll)
        else:
            form = PayrollForm()
    
    context = {
        'form': form,
        'view_user': view_user,
        'payroll': payroll,
    }
    
    return render(request, 'hrms/payroll_form.html', context)


@login_required
def payroll_detail(request, user_id, payroll_id):
    """Payroll Detail View - Shows detailed breakdown"""
    if user_id and request.user.is_admin_hr():
        view_user = get_object_or_404(User, id=user_id)
    else:
        view_user = request.user
    
    payroll = get_object_or_404(Payroll, id=payroll_id, employee=view_user)
    
    context = {
        'view_user': view_user,
        'payroll': payroll,
    }
    
    return render(request, 'hrms/payroll_detail.html', context)


@login_required
@admin_hr_required
def employee_list(request):
    """Employee List View (Admin only)"""
    employees = User.objects.filter(role='employee').order_by('-date_joined')
    search_query = request.GET.get('search', '')
    
    if search_query:
        employees = employees.filter(
            Q(employee_id__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(profile__first_name__icontains=search_query) |
            Q(profile__last_name__icontains=search_query)
        )
    
    context = {
        'employees': employees,
        'search_query': search_query,
    }
    
    return render(request, 'hrms/employee_list.html', context)
