from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User, EmployeeProfile, Attendance, Leave, Payroll, Company, LeaveAllocation

admin.site.site_header = "DAYFLOW HRMS Administration"
admin.site.site_title = "DAYFLOW Admin"
admin.site.index_title = "Welcome to DAYFLOW HRMS"


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ['name', 'code', 'created_at']
    search_fields = ['name', 'code']


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    list_display = ['employee_id', 'email', 'username', 'role', 'is_active', 'date_joined']
    list_filter = ['role', 'is_active', 'date_joined']
    fieldsets = BaseUserAdmin.fieldsets + (
        ('HRMS Information', {'fields': ('employee_id', 'role')}),
    )
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('HRMS Information', {'fields': ('employee_id', 'email', 'role')}),
    )


@admin.register(EmployeeProfile)
class EmployeeProfileAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'user', 'department', 'designation', 'date_of_joining']
    list_filter = ['department', 'designation']
    search_fields = ['first_name', 'last_name', 'user__employee_id', 'user__email']


@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display = ['employee', 'date', 'status', 'check_in', 'check_out']
    list_filter = ['status', 'date']
    search_fields = ['employee__employee_id', 'employee__email']
    date_hierarchy = 'date'


@admin.register(Leave)
class LeaveAdmin(admin.ModelAdmin):
    list_display = ['employee', 'leave_type', 'start_date', 'end_date', 'days', 'status']
    list_filter = ['status', 'leave_type', 'created_at']
    search_fields = ['employee__employee_id', 'employee__email']
    date_hierarchy = 'created_at'


@admin.register(Payroll)
class PayrollAdmin(admin.ModelAdmin):
    list_display = ['employee', 'month', 'year', 'basic_salary', 'gross_salary', 'net_salary', 'payment_date']
    list_filter = ['year', 'month']
    search_fields = ['employee__employee_id', 'employee__email']


@admin.register(LeaveAllocation)
class LeaveAllocationAdmin(admin.ModelAdmin):
    list_display = ['employee', 'leave_type', 'total_days', 'used_days', 'available_days', 'year']
    list_filter = ['leave_type', 'year']
    search_fields = ['employee__employee_id', 'employee__email']

