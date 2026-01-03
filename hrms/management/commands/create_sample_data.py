from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date, timedelta
from decimal import Decimal
from hrms.models import User, EmployeeProfile, Attendance, Leave, Payroll, Company
from hrms.utils import generate_employee_id


class Command(BaseCommand):
    help = 'Creates sample data for DAYFLOW HRMS'

    def handle(self, *args, **options):
        self.stdout.write(self.style.SUCCESS('Creating sample data...'))

        # Create Company first
        company, created = Company.objects.get_or_create(
            code='OI',
            defaults={
                'name': 'Odoo India',
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f'Created company: {company.name}'))
        else:
            self.stdout.write(self.style.SUCCESS(f'Using existing company: {company.name}'))

        # Create Admin users
        admin1, created = User.objects.get_or_create(
            email='admin@dayflow.com',
            defaults={
                'username': 'admin',
                'role': 'admin_hr',
                'company': company,
            }
        )
        if created:
            # Generate Employee ID for admin
            admin1.employee_id = generate_employee_id('Admin', 'User', company, date(2020, 1, 1))
            admin1.set_password('admin123')
            admin1.password_changed = True
            admin1.save()
            EmployeeProfile.objects.create(
                user=admin1,
                first_name='Admin',
                last_name='User',
                department='HR',
                designation='HR Manager',
                job_title='Human Resources Manager',
                date_of_joining=date(2020, 1, 1),
            )
            self.stdout.write(self.style.SUCCESS(f'Created admin user: {admin1.email} (ID: {admin1.employee_id})'))

        admin2, created = User.objects.get_or_create(
            email='hr@dayflow.com',
            defaults={
                'username': 'hr_officer',
                'role': 'admin_hr',
                'company': company,
            }
        )
        if created:
            admin2.employee_id = generate_employee_id('HR', 'Officer', company, date(2021, 3, 15))
            admin2.set_password('hr123')
            admin2.password_changed = True
            admin2.save()
            EmployeeProfile.objects.create(
                user=admin2,
                first_name='HR',
                last_name='Officer',
                department='HR',
                designation='HR Officer',
                job_title='Human Resources Officer',
                date_of_joining=date(2021, 3, 15),
            )
            self.stdout.write(self.style.SUCCESS(f'Created HR user: {admin2.email} (ID: {admin2.employee_id})'))

        # Create Employee users
        employees_data = [
            {
                'email': 'employee1@dayflow.com',
                'username': 'emp1',
                'first_name': 'John',
                'last_name': 'Doe',
                'department': 'Engineering',
                'designation': 'Software Engineer',
                'job_title': 'Senior Software Engineer',
                'basic_salary': Decimal('75000.00'),
            },
            {
                'email': 'employee2@dayflow.com',
                'username': 'emp2',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'department': 'Marketing',
                'designation': 'Marketing Manager',
                'job_title': 'Marketing Manager',
                'basic_salary': Decimal('65000.00'),
            },
            {
                'email': 'employee3@dayflow.com',
                'username': 'emp3',
                'first_name': 'Michael',
                'last_name': 'Johnson',
                'department': 'Sales',
                'designation': 'Sales Executive',
                'job_title': 'Sales Executive',
                'basic_salary': Decimal('55000.00'),
            },
            {
                'email': 'employee4@dayflow.com',
                'username': 'emp4',
                'first_name': 'Sarah',
                'last_name': 'Williams',
                'department': 'Finance',
                'designation': 'Accountant',
                'job_title': 'Senior Accountant',
                'basic_salary': Decimal('60000.00'),
            },
            {
                'email': 'employee5@dayflow.com',
                'username': 'emp5',
                'first_name': 'David',
                'last_name': 'Brown',
                'department': 'Engineering',
                'designation': 'Software Engineer',
                'job_title': 'Software Engineer',
                'basic_salary': Decimal('70000.00'),
            },
        ]

        created_employees = []
        for emp_data in employees_data:
            user, created = User.objects.get_or_create(
                email=emp_data['email'],
                defaults={
                    'username': emp_data['username'],
                    'role': 'employee',
                    'company': company,
                }
            )
            if created:
                # Generate Employee ID
                user.employee_id = generate_employee_id(
                    emp_data['first_name'], 
                    emp_data['last_name'], 
                    company, 
                    date(2022, 1, 1)
                )
                user.set_password('employee123')
                user.password_changed = True
                user.save()
                profile = EmployeeProfile.objects.create(
                    user=user,
                    first_name=emp_data['first_name'],
                    last_name=emp_data['last_name'],
                    department=emp_data['department'],
                    designation=emp_data['designation'],
                    job_title=emp_data['job_title'],
                    date_of_joining=date(2022, 1, 1),
                    phone='555-0100',
                    address='123 Main St, City, State',
                )
                created_employees.append((user, emp_data['basic_salary']))
                self.stdout.write(self.style.SUCCESS(f'Created employee: {user.email} (ID: {user.employee_id})'))

        # Create attendance records (last 30 days)
        today = date.today()
        for i in range(30):
            attendance_date = today - timedelta(days=i)
            for user, _ in created_employees:
                if attendance_date.weekday() < 5:  # Monday to Friday
                    status = 'present' if i % 7 != 0 else 'absent'  # Absent every 7th day
                    check_in = None
                    check_out = None
                    if status == 'present':
                        check_in = timezone.now().replace(hour=9, minute=0, second=0, microsecond=0).time()
                        check_out = timezone.now().replace(hour=17, minute=0, second=0, microsecond=0).time()
                    
                    attendance, _ = Attendance.objects.get_or_create(
                        employee=user,
                        date=attendance_date,
                        defaults={
                            'status': status,
                            'check_in': check_in,
                            'check_out': check_out,
                        }
                    )
                    if attendance.check_in and attendance.check_out:
                        attendance.calculate_hours()
                        attendance.save()

        self.stdout.write(self.style.SUCCESS('Created attendance records'))

        # Create leave requests
        for user, _ in created_employees[:3]:  # First 3 employees
            Leave.objects.get_or_create(
                employee=user,
                start_date=today + timedelta(days=5),
                end_date=today + timedelta(days=7),
                defaults={
                    'leave_type': 'paid_time_off',
                    'days': Decimal('3'),
                    'status': 'pending',
                    'remarks': 'Family event',
                }
            )

        # Create one approved leave
        if created_employees:
            user, _ = created_employees[0]
            Leave.objects.get_or_create(
                employee=user,
                start_date=today - timedelta(days=10),
                end_date=today - timedelta(days=8),
                defaults={
                    'leave_type': 'sick',
                    'days': Decimal('3'),
                    'status': 'approved',
                    'remarks': 'Medical leave',
                    'approved_by': admin1,
                    'admin_comment': 'Approved',
                }
            )

        self.stdout.write(self.style.SUCCESS('Created leave requests'))

        # Create payroll records (last 3 months)
        current_month = today.month
        current_year = today.year

        for i in range(3):
            month = current_month - i
            year = current_year
            if month <= 0:
                month += 12
                year -= 1

            for user, basic_salary in created_employees:
                payroll, _ = Payroll.objects.get_or_create(
                    employee=user,
                    month=month,
                    year=year,
                    defaults={
                        'basic_salary': basic_salary,
                        'hra': basic_salary * Decimal('0.4'),  # 40% of basic
                        'medical_allowance': Decimal('5000.00'),
                        'conveyance_allowance': Decimal('3000.00'),
                        'bonus': Decimal('10000.00') if i == 0 else Decimal('0.00'),
                        'gratuity': Decimal('2000.00'),
                        'other_deductions': Decimal('1000.00'),
                        'payment_date': date(year, month, 25),
                        'remarks': f'Salary for {month}/{year}',
                    }
                )
                # Save to trigger auto-calculation
                payroll.save()

        self.stdout.write(self.style.SUCCESS('Created payroll records'))

        self.stdout.write(self.style.SUCCESS('\nSample data created successfully!'))
        self.stdout.write(self.style.SUCCESS('\nLogin Credentials:'))
        self.stdout.write(self.style.SUCCESS('Admin: admin@dayflow.com / admin123'))
        self.stdout.write(self.style.SUCCESS('HR: hr@dayflow.com / hr123'))
        self.stdout.write(self.style.SUCCESS('Employee: employee1@dayflow.com / employee123'))
        self.stdout.write(self.style.SUCCESS('\nNote: Use Employee ID or Email to login'))
