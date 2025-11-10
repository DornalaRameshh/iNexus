"""
Validation utilities for employee module
"""
import re
from typing import Dict, Any, List, Optional
from datetime import datetime, date
import logging

logger = logging.getLogger(__name__)


class EmployeeValidator:
    """Validator class for employee data"""
    
    # Email regex pattern
    EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    
    # Phone regex pattern (international format)
    PHONE_PATTERN = re.compile(r'^\+?[1-9]\d{1,14}$')
    
    @classmethod
    def validate_email(cls, email: str) -> Dict[str, Any]:
        """Validate email format"""
        if not email:
            return {'valid': False, 'error': 'Email is required'}
        
        if not cls.EMAIL_PATTERN.match(email):
            return {'valid': False, 'error': 'Invalid email format'}
        
        return {'valid': True}
    
    @classmethod
    def validate_phone(cls, phone: str) -> Dict[str, Any]:
        """Validate phone number format"""
        if not phone:
            return {'valid': True}  # Phone is optional
        
        # Remove spaces and dashes for validation
        clean_phone = re.sub(r'[\s-]', '', phone)
        
        if not cls.PHONE_PATTERN.match(clean_phone):
            return {'valid': False, 'error': 'Invalid phone number format'}
        
        return {'valid': True}
    
    @classmethod
    def validate_name(cls, name: str, field_name: str, min_length: int = 2) -> Dict[str, Any]:
        """Validate name fields"""
        if not name:
            return {'valid': False, 'error': f'{field_name} is required'}
        
        name = name.strip()
        if len(name) < min_length:
            return {'valid': False, 'error': f'{field_name} must be at least {min_length} characters'}
        
        if len(name) > 50:
            return {'valid': False, 'error': f'{field_name} must be less than 50 characters'}
        
        # Check for valid characters (letters, spaces, hyphens, apostrophes)
        if not re.match(r"^[a-zA-Z\s\-']+$", name):
            return {'valid': False, 'error': f'{field_name} contains invalid characters'}
        
        return {'valid': True}
    
    @classmethod
    def validate_date(cls, date_str: str, field_name: str, allow_future: bool = False) -> Dict[str, Any]:
        """Validate date format and constraints"""
        if not date_str:
            return {'valid': True}  # Most dates are optional
        
        try:
            parsed_date = datetime.fromisoformat(date_str).date()
        except ValueError:
            return {'valid': False, 'error': f'Invalid {field_name} format (use YYYY-MM-DD)'}
        
        if not allow_future and parsed_date > datetime.utcnow().date():
            return {'valid': False, 'error': f'{field_name} cannot be in the future'}
        
        # Check reasonable date ranges
        if parsed_date.year < 1900:
            return {'valid': False, 'error': f'{field_name} year must be after 1900'}
        
        if parsed_date.year > 2100:
            return {'valid': False, 'error': f'{field_name} year must be before 2100'}
        
        return {'valid': True}
    
    @classmethod
    def validate_employee_id(cls, employee_id: str) -> Dict[str, Any]:
        """Validate employee ID format"""
        if not employee_id:
            return {'valid': False, 'error': 'Employee ID is required'}
        
        # Employee ID should be alphanumeric, 3-20 characters
        if not re.match(r'^[a-zA-Z0-9]{3,20}$', employee_id):
            return {'valid': False, 'error': 'Employee ID must be 3-20 alphanumeric characters'}
        
        return {'valid': True}
    
    @classmethod
    def validate_employment_type(cls, employment_type: str) -> Dict[str, Any]:
        """Validate employment type"""
        valid_types = ['FULL_TIME', 'PART_TIME', 'CONTRACT', 'INTERN', 'CONSULTANT']
        
        if employment_type not in valid_types:
            return {
                'valid': False, 
                'error': f'Employment type must be one of: {", ".join(valid_types)}'
            }
        
        return {'valid': True}
    
    @classmethod
    def validate_status(cls, status: str) -> Dict[str, Any]:
        """Validate employee status"""
        valid_statuses = ['ACTIVE', 'INACTIVE', 'TERMINATED', 'ON_LEAVE', 'PROBATION']
        
        if status not in valid_statuses:
            return {
                'valid': False, 
                'error': f'Status must be one of: {", ".join(valid_statuses)}'
            }
        
        return {'valid': True}
    
    @classmethod
    def validate_work_location_type(cls, work_location_type: str) -> Dict[str, Any]:
        """Validate work location type"""
        valid_types = ['OFFICE', 'WFH', 'REMOTE', 'HYBRID', 'FIELD']
        
        if work_location_type not in valid_types:
            return {
                'valid': False, 
                'error': f'Work location type must be one of: {", ".join(valid_types)}'
            }
        
        return {'valid': True}
    
    @classmethod
    def validate_create_request(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """Comprehensive validation for employee creation"""
        errors = []
        
        # Required field validations
        name_validation = cls.validate_name(data.get('first_name', ''), 'First name')
        if not name_validation['valid']:
            errors.append(name_validation['error'])
        
        name_validation = cls.validate_name(data.get('last_name', ''), 'Last name')
        if not name_validation['valid']:
            errors.append(name_validation['error'])
        
        email_validation = cls.validate_email(data.get('email', ''))
        if not email_validation['valid']:
            errors.append(email_validation['error'])
        
        # Optional field validations
        if data.get('middle_name'):
            name_validation = cls.validate_name(data.get('middle_name'), 'Middle name')
            if not name_validation['valid']:
                errors.append(name_validation['error'])
        
        if data.get('personal_email'):
            email_validation = cls.validate_email(data.get('personal_email'))
            if not email_validation['valid']:
                errors.append(f"Personal {email_validation['error']}")
        
        if data.get('phone'):
            phone_validation = cls.validate_phone(data.get('phone'))
            if not phone_validation['valid']:
                errors.append(phone_validation['error'])
        
        # Job-related validations
        if not data.get('job_title') or len(data.get('job_title', '').strip()) < 2:
            errors.append('Job title is required and must be at least 2 characters')
        
        if not data.get('department_id'):
            errors.append('Department ID is required')
        
        if not data.get('location_id'):
            errors.append('Location ID is required')
        
        # Employment type validation
        if data.get('employment_type'):
            employment_validation = cls.validate_employment_type(data.get('employment_type'))
            if not employment_validation['valid']:
                errors.append(employment_validation['error'])
        
        # Work location type validation
        if data.get('work_location_type'):
            location_validation = cls.validate_work_location_type(data.get('work_location_type'))
            if not location_validation['valid']:
                errors.append(location_validation['error'])
        
        # Date validations
        if data.get('hire_date'):
            date_validation = cls.validate_date(data.get('hire_date'), 'Hire date', allow_future=True)
            if not date_validation['valid']:
                errors.append(date_validation['error'])
        
        if data.get('date_of_birth'):
            date_validation = cls.validate_date(data.get('date_of_birth'), 'Date of birth')
            if not date_validation['valid']:
                errors.append(date_validation['error'])
            else:
                # Additional age validation
                birth_date = datetime.fromisoformat(data.get('date_of_birth')).date()
                age = (datetime.utcnow().date() - birth_date).days // 365
                if age < 16:
                    errors.append('Employee must be at least 16 years old')
                if age > 100:
                    errors.append('Invalid date of birth - age cannot exceed 100 years')
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'error': '; '.join(errors) if errors else None
        }
    
    @classmethod
    def validate_update_request(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """Comprehensive validation for employee updates"""
        errors = []
        
        # Only validate fields that are being updated
        if 'first_name' in data:
            name_validation = cls.validate_name(data['first_name'], 'First name')
            if not name_validation['valid']:
                errors.append(name_validation['error'])
        
        if 'last_name' in data:
            name_validation = cls.validate_name(data['last_name'], 'Last name')
            if not name_validation['valid']:
                errors.append(name_validation['error'])
        
        if 'middle_name' in data and data['middle_name']:
            name_validation = cls.validate_name(data['middle_name'], 'Middle name')
            if not name_validation['valid']:
                errors.append(name_validation['error'])
        
        if 'personal_email' in data and data['personal_email']:
            email_validation = cls.validate_email(data['personal_email'])
            if not email_validation['valid']:
                errors.append(f"Personal {email_validation['error']}")
        
        if 'phone' in data and data['phone']:
            phone_validation = cls.validate_phone(data['phone'])
            if not phone_validation['valid']:
                errors.append(phone_validation['error'])
        
        if 'job_title' in data:
            if not data['job_title'] or len(data['job_title'].strip()) < 2:
                errors.append('Job title must be at least 2 characters')
        
        if 'status' in data:
            status_validation = cls.validate_status(data['status'])
            if not status_validation['valid']:
                errors.append(status_validation['error'])
        
        if 'work_location_type' in data:
            location_validation = cls.validate_work_location_type(data['work_location_type'])
            if not location_validation['valid']:
                errors.append(location_validation['error'])
        
        # Date validations for updates
        if 'date_of_birth' in data and data['date_of_birth']:
            date_validation = cls.validate_date(data['date_of_birth'], 'Date of birth')
            if not date_validation['valid']:
                errors.append(date_validation['error'])
        
        return {
            'valid': len(errors) == 0,
            'errors': errors,
            'error': '; '.join(errors) if errors else None
        }
    
    @classmethod
    def sanitize_string(cls, value: str) -> str:
        """Sanitize string input"""
        if not value:
            return ''
        
        # Strip whitespace and limit length
        sanitized = value.strip()[:255]
        
        # Remove potentially harmful characters
        sanitized = re.sub(r'[<>\"\'%;()&+]', '', sanitized)
        
        return sanitized
    
    @classmethod
    def sanitize_employee_data(cls, data: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize all string fields in employee data"""
        sanitized = {}
        
        string_fields = [
            'first_name', 'last_name', 'middle_name', 'email', 'personal_email',
            'job_title', 'department_id', 'location_id', 'manager_id', 'cost_center',
            'salary_grade', 'nationality', 'gender'
        ]
        
        for field, value in data.items():
            if field in string_fields and isinstance(value, str):
                sanitized[field] = cls.sanitize_string(value)
            else:
                sanitized[field] = value
        
        return sanitized