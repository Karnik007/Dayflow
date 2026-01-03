from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import MinValueValidator
from decimal import Decimal
import secrets
import string


class Company(models.Model):
    """Company Information"""
    name = models.CharField(max_length=200, unique=True)
    code = models.CharField(max_length=10, unique=True, help_text="Company code for Employee ID generation (e.g., 'OI' for Odoo India)")
    logo = models.ImageField(upload_to='company_logos/', null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class User(AbstractUser):
    """Custom User model with role field"""
    ROLE_CHOICES = [
        ('employee', 'Employee'),
        ('admin_hr', 'Admin-HR'),
    ]
    
    employee_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    email = models.EmailField(unique=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employee')
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True, related_name='employees')
    password_changed = models.BooleanField(default=False, help_text="True if user has changed auto-generated password")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']
    
    def __str__(self):
        return f"{self.employee_id} - {self.email}"
    
    def is_admin_hr(self):
        return self.role == 'admin_hr'
    
    def is_employee(self):
        return self.role == 'employee'
    
    @staticmethod
    def generate_password(length=12):
        """Generate a random password"""
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        return ''.join(secrets.choice(alphabet) for i in range(length))


class EmployeeProfile(models.Model):
    """Employee Profile Information"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    date_of_joining = models.DateField(null=True, blank=True)
    department = models.CharField(max_length=100, blank=True)
    designation = models.CharField(max_length=100, blank=True)
    job_title = models.CharField(max_length=100, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', null=True, blank=True)
    emergency_contact = models.CharField(max_length=100, blank=True)
    emergency_phone = models.CharField(max_length=20, blank=True)
    # Additional fields from design
    bank_account = models.CharField(max_length=50, blank=True, help_text="Bank Account Number")
    pan = models.CharField(max_length=20, blank=True, help_text="PAN Number")
    aadhar = models.CharField(max_length=20, blank=True, help_text="Aadhar Number")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.user.employee_id}"
    
    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"


class Attendance(models.Model):
    """Employee Attendance Records"""
    STATUS_CHOICES = [
        ('present', 'Present'),
        ('absent', 'Absent'),
        ('half_day', 'Half Day'),
        ('leave', 'Leave'),
    ]
    
    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField()
    check_in = models.TimeField(null=True, blank=True)
    check_out = models.TimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='absent')
    work_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Total work hours")
    extra_hours = models.DecimalField(max_digits=5, decimal_places=2, default=0, help_text="Extra hours worked")
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['employee', 'date']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.date} - {self.status}"
    
    def calculate_hours(self):
        """Calculate work hours and extra hours from check-in and check-out"""
        if self.check_in and self.check_out:
            from datetime import datetime, timedelta
            check_in_dt = datetime.combine(self.date, self.check_in)
            check_out_dt = datetime.combine(self.date, self.check_out)
            
            if check_out_dt < check_in_dt:
                check_out_dt += timedelta(days=1)
            
            total_seconds = (check_out_dt - check_in_dt).total_seconds()
            total_hours = total_seconds / 3600
            
            # Standard work hours (e.g., 8 hours)
            standard_hours = 8.0
            self.work_hours = min(total_hours, standard_hours)
            self.extra_hours = max(0, total_hours - standard_hours)
        return self


class Leave(models.Model):
    """Leave Requests"""
    LEAVE_TYPE_CHOICES = [
        ('paid_time_off', 'Paid Time Off'),
        ('sick', 'Sick Leave'),
        ('unpaid', 'Unpaid Leave'),
    ]
    
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]
    
    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='leaves')
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPE_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField()
    days = models.DecimalField(max_digits=5, decimal_places=2, default=1)
    remarks = models.TextField(blank=True)
    attachment = models.FileField(upload_to='leave_attachments/', null=True, blank=True, help_text="For sick leave certificate")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    admin_comment = models.TextField(blank=True)
    approved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='approved_leaves')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.leave_type} - {self.status}"


class Payroll(models.Model):
    """Employee Payroll Information with detailed breakdown"""
    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='payrolls')
    month = models.IntegerField()  # 1-12
    year = models.IntegerField()
    
    # Basic Salary Components
    basic_salary = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))], help_text="Basic Salary")
    
    # Allowances
    hra = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))], help_text="House Rent Allowance")
    medical_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))])
    conveyance_allowance = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))])
    bonus = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))])
    
    # Deductions
    pf = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))], help_text="Provident Fund (12% of Basic)")
    esi = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))], help_text="Employee State Insurance (0.75% of Gross)")
    gratuity = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))])
    other_deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))])
    
    # Calculated Fields
    gross_salary = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))])
    total_deductions = models.DecimalField(max_digits=10, decimal_places=2, default=0, validators=[MinValueValidator(Decimal('0'))])
    net_salary = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(Decimal('0'))])
    
    # Additional Info
    hourly_wage = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    monthly_wage = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    yearly_wage = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    payment_date = models.DateField(null=True, blank=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['employee', 'month', 'year']
        ordering = ['-year', '-month']
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.month}/{self.year} - ${self.net_salary}"
    
    def calculate_salary_components(self):
        """Calculate all salary components based on basic salary"""
        # PF is 12% of Basic
        self.pf = (self.basic_salary * Decimal('0.12'))
        
        # Calculate Gross Salary
        self.gross_salary = (self.basic_salary + self.hra + self.medical_allowance + 
                            self.conveyance_allowance + self.bonus)
        
        # ESI is 0.75% of Gross Salary
        self.esi = (self.gross_salary * Decimal('0.0075'))
        
        # Total Deductions
        self.total_deductions = (self.pf + self.esi + self.gratuity + self.other_deductions)
        
        # Net Salary
        self.net_salary = self.gross_salary - self.total_deductions
        
        # Calculate wages if not set
        if not self.monthly_wage:
            self.monthly_wage = self.net_salary
        if not self.yearly_wage:
            self.yearly_wage = self.monthly_wage * 12
        if not self.hourly_wage and self.monthly_wage:
            # Assuming 8 hours/day, 22 working days/month
            self.hourly_wage = self.monthly_wage / (8 * 22)
    
    def save(self, *args, **kwargs):
        self.calculate_salary_components()
        super().save(*args, **kwargs)


class LeaveAllocation(models.Model):
    """Leave Allocation/Balance for Employees"""
    employee = models.ForeignKey(User, on_delete=models.CASCADE, related_name='leave_allocations')
    leave_type = models.CharField(max_length=20, choices=Leave.LEAVE_TYPE_CHOICES)
    total_days = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    used_days = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    year = models.IntegerField()
    
    class Meta:
        unique_together = ['employee', 'leave_type', 'year']
    
    @property
    def available_days(self):
        return self.total_days - self.used_days
    
    def __str__(self):
        return f"{self.employee.employee_id} - {self.get_leave_type_display()} - {self.year}"

