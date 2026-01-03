from django.db import models
from datetime import date
from .models import User, Company


def generate_employee_id(first_name, last_name, company, date_of_joining=None):
    """
    Generate Employee ID in format: (Company Code)(First 2 letters of first name + last name)(Year)(Serial number)
    Example: OIJODO20220001
    - OI -> Company Code (Odoo India)
    - JODO -> First 2 letters of first name (JO) + last name (DO)
    - 2022 -> Year of Joining
    - 0001 -> Serial Number for that year
    """
    if not company or not company.code:
        raise ValueError("Company and company code are required")
    
    # Get first 2 letters of first name and last name
    first_part = (first_name[:2] + last_name[:2]).upper()
    
    # Get year of joining (use current year if not provided)
    if date_of_joining:
        year = date_of_joining.year
    else:
        year = date.today().year
    
    # Get serial number for this year
    # Find the highest serial number for this company code and year
    existing_ids = User.objects.filter(
        employee_id__startswith=f"{company.code}{first_part}{year}"
    ).exclude(employee_id__isnull=True)
    
    serial = 1
    if existing_ids.exists():
        # Extract serial numbers and find the max
        serials = []
        prefix = f"{company.code}{first_part}{year}"
        for user in existing_ids:
            if user.employee_id and user.employee_id.startswith(prefix):
                try:
                    serial_part = user.employee_id[len(prefix):]
                    serials.append(int(serial_part))
                except ValueError:
                    pass
        if serials:
            serial = max(serials) + 1
    
    # Format serial number with leading zeros (4 digits)
    serial_str = str(serial).zfill(4)
    
    # Generate final employee ID
    employee_id = f"{company.code}{first_part}{year}{serial_str}"
    
    return employee_id

