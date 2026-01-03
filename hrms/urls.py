from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('change-password/', views.change_password, name='change_password'),
    
    # Dashboards
    path('dashboard/', views.dashboard, name='dashboard'),
    path('employee-dashboard/', views.employee_dashboard, name='employee_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # Profile
    path('profile/<int:user_id>/', views.profile_view, name='profile_view_with_id'),
    path('profile/', views.profile_view, name='profile_view'),
    
    # Attendance
    path('attendance/', views.attendance_list, name='attendance_list'),
    path('attendance/<int:user_id>/', views.attendance_list, name='attendance_list'),
    path('attendance/checkin/', views.attendance_checkin, name='attendance_checkin'),
    path('attendance/checkout/', views.attendance_checkout, name='attendance_checkout'),
    path('attendance/create/', views.attendance_create, name='attendance_create'),
    path('attendance/create/<int:user_id>/', views.attendance_create, name='attendance_create'),
    
    # Leave
    path('leave/', views.leave_list, name='leave_list'),
    path('leave/<int:user_id>/', views.leave_list, name='leave_list'),
    path('leave/create/', views.leave_create, name='leave_create'),
    path('leave/approve/<int:leave_id>/', views.leave_approve, name='leave_approve'),
    path('leave/reject/<int:leave_id>/', views.leave_reject, name='leave_reject'),
    
    # Payroll
    path('payroll/', views.payroll_list, name='payroll_list'),
    path('payroll/<int:user_id>/', views.payroll_list, name='payroll_list'),
    path('payroll/create/<int:user_id>/', views.payroll_create, name='payroll_create'),
    path('payroll/<int:user_id>/<int:payroll_id>/', views.payroll_detail, name='payroll_detail'),
    
    # Employee Management (Admin)
    path('employees/', views.employee_list, name='employee_list'),
    path('employees/create/', views.create_employee, name='create_employee'),
]

