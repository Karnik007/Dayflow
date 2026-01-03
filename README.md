# DAYFLOW - Human Resource Management System

**Tagline:** "Every workday, perfectly aligned."

A complete, professional HRMS built with Django and MySQL, featuring employee management, attendance tracking, leave management, and payroll processing.

## Features

### Authentication & Security
- Simple sign up with Employee ID, Email, Password, and Role
- Session-based authentication (no JWT/OAuth)
- Role-based access control (Employee / Admin-HR)
- Secure password hashing

### Employee Dashboard
- Quick check-in/check-out
- View attendance records
- Apply for leave
- View payroll (read-only)
- Profile management

### Admin/HR Dashboard
- Employee management
- Attendance overview and management
- Leave approval/rejection
- Payroll management
- Employee search and filtering

### Core Modules
1. **Employee Profile Management**
   - Personal information
   - Job details and salary
   - Document management
   - Profile picture upload

2. **Attendance Management**
   - Daily check-in/check-out
   - Attendance status tracking (Present, Absent, Half-day, Leave)
   - Weekly and monthly views
   - Admin can manage all employee attendance

3. **Leave & Time-off Management**
   - Multiple leave types (Sick, Casual, Annual, Emergency, Other)
   - Leave request submission
   - Approval/rejection workflow
   - Status tracking (Pending, Approved, Rejected)

4. **Payroll Management**
   - Salary calculation (Base + Allowances + Bonus - Deductions)
   - Monthly payroll records
   - Payment date tracking
   - Employee can view own payroll (read-only)

## Technology Stack

### Backend
- Django 4.2.7
- Django REST Framework (optional)
- MySQL database
- Django session-based authentication

### Frontend
- HTML5
- CSS3 (Custom DAYFLOW theme)
- Vanilla JavaScript
- Responsive design

## Color Theme

- **Primary Brand Color:** Royal Blue (#1906F2)
- **Base Colors:** White (#FFFFFF), Soft off-white background
- **Status Colors:**
  - Green → Approved / Present
  - Yellow → Pending
  - Red → Rejected / Absent
  - Light Blue → Informational

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- MySQL Server 5.7 or higher
- pip (Python package manager)

### Step 1: Clone or Download the Project
```bash
cd dayflow
```

### Step 2: Create Virtual Environment (Recommended)
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

**Note:** If `mysqlclient` installation fails on Windows, you may need to:
1. Install MySQL Connector/C from MySQL website
2. Or use `pip install mysqlclient` with pre-built wheels
3. Alternative: Use `pip install pymysql` and configure it in `settings.py`

### Step 4: Configure MySQL Database

1. Create a MySQL database:
```sql
CREATE DATABASE dayflow_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. Update database settings in `dayflow/settings.py` if needed:
```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'dayflow_db',
        'USER': 'root',          # Change if needed
        'PASSWORD': '',           # Add your MySQL password
        'HOST': 'localhost',
        'PORT': '3306',
    }
}
```

### Step 5: Run Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### Step 6: Create Superuser (Optional, for Django Admin)
```bash
python manage.py createsuperuser
```

### Step 7: Create Sample Data (Optional)
```bash
python manage.py create_sample_data
```

This will create:
- 2 Admin-HR users
- 5 Employee users with profiles
- Sample attendance records
- Sample leave requests
- Sample payroll records

### Step 8: Run Development Server
```bash
python manage.py runserver
```

The application will be available at: `http://127.0.0.1:8000/`

## Default Sample Accounts

After running `create_sample_data`, you can login with:

### Admin Account
- **Email:** admin@dayflow.com
- **Password:** admin123
- **Role:** Admin-HR

### Employee Account
- **Email:** employee1@dayflow.com
- **Password:** employee123
- **Role:** Employee

## Project Structure

```
dayflow/
├── dayflow/              # Main project directory
│   ├── settings.py       # Django settings
│   ├── urls.py          # Main URL configuration
│   └── wsgi.py          # WSGI configuration
├── hrms/                # HRMS application
│   ├── models.py        # Database models
│   ├── views.py         # View functions
│   ├── urls.py          # App URL patterns
│   ├── forms.py         # Django forms
│   ├── admin.py         # Admin configuration
│   ├── decorators.py    # Custom decorators
│   └── templates/       # HTML templates
│       └── hrms/
├── static/              # Static files
│   ├── css/
│   │   └── style.css    # Main stylesheet
│   └── js/
│       └── main.js      # JavaScript file
├── media/               # User uploaded files (created automatically)
├── manage.py            # Django management script
├── requirements.txt     # Python dependencies
└── README.md           # This file
```

## Usage Guide

### For Employees
1. **Sign Up / Login:** Create an account or login with credentials
2. **Check In/Out:** Use the quick action button on dashboard
3. **Apply Leave:** Click "Apply Leave" and fill the form
4. **View Attendance:** Check your attendance records
5. **View Payroll:** Access your salary information (read-only)
6. **Update Profile:** Edit personal information

### For Admin/HR
1. **Login:** Use admin credentials
2. **Employee Management:** View and manage all employees
3. **Leave Approvals:** Approve or reject leave requests
4. **Attendance Management:** View and manage attendance for all employees
5. **Payroll Management:** Create and update payroll records
6. **Reports:** View statistics and reports on dashboard

## Database Models

### User (Custom)
- Employee ID (unique)
- Email (unique)
- Username
- Role (Employee / Admin-HR)
- Password (hashed)

### EmployeeProfile
- Personal information
- Job details (Department, Designation, Job Title)
- Contact information
- Profile picture

### Attendance
- Date
- Check-in / Check-out times
- Status (Present, Absent, Half-day, Leave)
- Remarks

### Leave
- Leave type
- Start/End dates
- Days count
- Status (Pending, Approved, Rejected)
- Admin comments

### Payroll
- Month/Year
- Base salary
- Allowances
- Deductions
- Bonus
- Net salary (auto-calculated)

## Security Features

- Password hashing using Django's PBKDF2
- CSRF protection enabled
- SQL injection protection (Django ORM)
- XSS protection (Django template escaping)
- Session-based authentication
- Role-based access control

## Development Notes

- The project uses Django's built-in authentication system
- All views are protected with login_required decorator
- Admin views use custom decorators for role checking
- Media files are stored in `media/` directory
- Static files are served from `static/` directory

## Troubleshooting

### MySQL Connection Issues
- Ensure MySQL server is running
- Check database credentials in `settings.py`
- Verify database exists: `SHOW DATABASES;`

### Migration Issues
- Delete migration files (except `__init__.py`) and run `makemigrations` again
- Or reset database and run migrations fresh

### Static Files Not Loading
- Run `python manage.py collectstatic` (for production)
- Ensure `STATIC_URL` and `STATICFILES_DIRS` are configured correctly

### Media Files Not Uploading
- Ensure `MEDIA_ROOT` and `MEDIA_URL` are configured
- Check folder permissions
- Create `media/` directory if it doesn't exist

## Production Deployment

For production deployment:

1. Set `DEBUG = False` in `settings.py`
2. Update `SECRET_KEY` with a secure random key
3. Configure `ALLOWED_HOSTS`
4. Set up proper database (use environment variables for credentials)
5. Configure static file serving (nginx, Apache, or cloud storage)
6. Set up SSL certificate
7. Use environment variables for sensitive data
8. Enable proper logging
9. Set up backup strategy for database

## License

This project is created for educational and demonstration purposes.

## Support

For issues or questions, please refer to Django documentation or create an issue in the project repository.

---

**DAYFLOW** - Every workday, perfectly aligned. ✨

