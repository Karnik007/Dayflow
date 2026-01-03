from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from .models import User, EmployeeProfile, Attendance, Leave, Payroll, Company, LeaveAllocation
from .utils import generate_employee_id


class CreateEmployeeForm(forms.ModelForm):
    """Form for Admin/HR to create new employees"""
    company = forms.ModelChoiceField(
        queryset=Company.objects.all(),
        required=True,
        widget=forms.Select(attrs={'class': 'form-control'}),
        help_text="Select company for Employee ID generation"
    )
    first_name = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First Name'})
    )
    last_name = forms.CharField(
        max_length=100,
        required=True,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last Name'})
    )
    email = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'})
    )
    phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone'})
    )
    date_of_joining = forms.DateField(
        required=True,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        help_text="Used for Employee ID generation"
    )
    role = forms.ChoiceField(
        choices=User.ROLE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'}),
        initial='employee'
    )
    
    class Meta:
        model = User
        fields = ['email', 'role']
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already registered.")
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        company = self.cleaned_data.get('company')
        first_name = self.cleaned_data.get('first_name')
        last_name = self.cleaned_data.get('last_name')
        email = self.cleaned_data.get('email')
        date_of_joining = self.cleaned_data.get('date_of_joining')
        
        # Generate Employee ID
        employee_id = generate_employee_id(first_name, last_name, company, date_of_joining)
        user.employee_id = employee_id
        user.company = company
        user.username = email.split('@')[0]  # Use email prefix as username
        
        # Generate auto password
        auto_password = User.generate_password()
        user.set_password(auto_password)
        user.password_changed = False
        
        if commit:
            user.save()
            # Create profile
            EmployeeProfile.objects.create(
                user=user,
                first_name=first_name,
                last_name=last_name,
                phone=self.cleaned_data.get('phone', ''),
                date_of_joining=date_of_joining,
            )
        
        return user, auto_password


class PasswordChangeFormCustom(PasswordChangeForm):
    """Custom password change form"""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})


class EmployeeProfileForm(forms.ModelForm):
    """Employee Profile Form"""
    class Meta:
        model = EmployeeProfile
        fields = ['first_name', 'last_name', 'phone', 'address', 'date_of_birth', 
                  'date_of_joining', 'department', 'designation', 'job_title',
                  'profile_picture', 'emergency_contact', 'emergency_phone',
                  'bank_account', 'pan', 'aadhar']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_of_joining': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'department': forms.TextInput(attrs={'class': 'form-control'}),
            'designation': forms.TextInput(attrs={'class': 'form-control'}),
            'job_title': forms.TextInput(attrs={'class': 'form-control'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control'}),
            'emergency_contact': forms.TextInput(attrs={'class': 'form-control'}),
            'emergency_phone': forms.TextInput(attrs={'class': 'form-control'}),
            'bank_account': forms.TextInput(attrs={'class': 'form-control'}),
            'pan': forms.TextInput(attrs={'class': 'form-control'}),
            'aadhar': forms.TextInput(attrs={'class': 'form-control'}),
        }


class AttendanceForm(forms.ModelForm):
    """Attendance Form"""
    class Meta:
        model = Attendance
        fields = ['date', 'check_in', 'check_out', 'status', 'remarks']
        widgets = {
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'check_in': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'check_out': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class LeaveForm(forms.ModelForm):
    """Leave Request Form"""
    class Meta:
        model = Leave
        fields = ['leave_type', 'start_date', 'end_date', 'remarks', 'attachment']
        widgets = {
            'leave_type': forms.Select(attrs={'class': 'form-control'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'attachment': forms.FileInput(attrs={'class': 'form-control'}),
        }
        help_texts = {
            'attachment': 'For sick leave certificate (optional)',
        }
    
    def clean(self):
        cleaned_data = super().clean()
        start_date = cleaned_data.get('start_date')
        end_date = cleaned_data.get('end_date')
        leave_type = cleaned_data.get('leave_type')
        attachment = cleaned_data.get('attachment')
        
        if start_date and end_date:
            if end_date < start_date:
                raise forms.ValidationError("End date must be after start date.")
            
            # Calculate days
            from datetime import timedelta
            delta = end_date - start_date
            cleaned_data['days'] = (delta.days + 1)
        
        # Require attachment for sick leave
        if leave_type == 'sick' and not attachment:
            # Make it a warning, not an error
            pass
        
        return cleaned_data


class PayrollForm(forms.ModelForm):
    """Payroll Form with detailed breakdown"""
    class Meta:
        model = Payroll
        fields = ['month', 'year', 'basic_salary', 'hra', 'medical_allowance', 
                  'conveyance_allowance', 'bonus', 'gratuity', 'other_deductions',
                  'payment_date', 'remarks']
        widgets = {
            'month': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 12}),
            'year': forms.NumberInput(attrs={'class': 'form-control', 'min': 2000, 'max': 2100}),
            'basic_salary': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'hra': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'medical_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'conveyance_allowance': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'bonus': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'gratuity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'other_deductions': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'payment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'remarks': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
        help_texts = {
            'basic_salary': 'PF (12%) and other calculations will be based on this',
        }

