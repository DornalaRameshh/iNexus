"""
Create employee handler
POST /ipersonnel/employees
"""
import json
import sys
import os

# Add modules to path
current_dir = os.path.dirname(__file__)
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, os.path.join(parent_dir, 'shared'))
sys.path.insert(0, parent_dir)

from shared.middleware import with_auth, with_policy, with_audit, validate_json_body, handle_cors, APIResponse
from services.employee_service import EmployeeService
from models.employee_models import EmployeeCreateRequest
from utils.validators import EmployeeValidator

import logging
logger = logging.getLogger(__name__)


@handle_cors
@with_auth
@with_policy('Employee', 'create', 'USER')
@with_audit('employee_create', 'USER')
@validate_json_body(['first_name', 'last_name', 'email', 'job_title', 'department_id', 'location_id'])
def handle_create_employee(event, context):
    """Handle employee creation request"""
    try:
        # Extract data from event
        tenant_id = event['tenant_id']
        user_id = event['user_id']
        employee_data = event['json_body']
        
        # Extract password options from request
        password_option = employee_data.get('password_option', 'send_email')  # send_email, set_password, temporary_password
        temporary_password = employee_data.get('temporary_password')
        
        # Validate password option
        valid_password_options = ['send_email', 'set_password', 'temporary_password']
        if password_option not in valid_password_options:
            return APIResponse.error(
                f'Invalid password option. Must be one of: {", ".join(valid_password_options)}',
                400,
                'INVALID_PASSWORD_OPTION'
            )
        
        # If set_password option, temporary_password is required
        if password_option == 'set_password' and not temporary_password:
            return APIResponse.error(
                'temporary_password is required when password_option is set_password',
                400,
                'MISSING_TEMPORARY_PASSWORD'
            )
        
        # Remove password options from employee data before validation
        employee_data_clean = {k: v for k, v in employee_data.items() 
                              if k not in ['password_option', 'temporary_password']}
        
        logger.info(f"Creating employee for tenant {tenant_id} by user {user_id} with password option: {password_option}")
        
        # Sanitize input data
        sanitized_data = EmployeeValidator.sanitize_employee_data(employee_data_clean)
        
        # Validate request data
        validation_result = EmployeeValidator.validate_create_request(sanitized_data)
        if not validation_result['valid']:
            return APIResponse.error(
                validation_result['error'],
                400,
                'VALIDATION_ERROR'
            )
        
        # Create EmployeeCreateRequest object
        try:
            create_request = EmployeeCreateRequest(
                first_name=sanitized_data['first_name'],
                last_name=sanitized_data['last_name'],
                email=sanitized_data['email'],
                job_title=sanitized_data['job_title'],
                department_id=sanitized_data['department_id'],
                location_id=sanitized_data['location_id'],
                middle_name=sanitized_data.get('middle_name'),
                personal_email=sanitized_data.get('personal_email'),
                phone=sanitized_data.get('phone'),
                manager_id=sanitized_data.get('manager_id'),
                hire_date=sanitized_data.get('hire_date'),
                cost_center=sanitized_data.get('cost_center'),
                salary_grade=sanitized_data.get('salary_grade'),
                employment_type=sanitized_data.get('employment_type', 'FULL_TIME'),
                work_location_type=sanitized_data.get('work_location_type', 'OFFICE'),
                date_of_birth=sanitized_data.get('date_of_birth'),
                gender=sanitized_data.get('gender'),
                marital_status=sanitized_data.get('marital_status'),
                nationality=sanitized_data.get('nationality')
            )
        except Exception as e:
            logger.error(f"Failed to create request object: {str(e)}")
            return APIResponse.error(
                'Invalid request data format',
                400,
                'INVALID_REQUEST'
            )
        
        # Create employee using service
        employee_service = EmployeeService()
        result = employee_service.create_employee(tenant_id, create_request, user_id, password_option, temporary_password)
        
        if result['success']:
            # Convert employee to dict for response
            employee = result['employee']
            if hasattr(employee, 'to_dict'):
                employee_dict = employee.to_dict()
            else:
                # If it's already a dict (e.g., from tests or other sources)
                employee_dict = employee if isinstance(employee, dict) else {}
            
            response_data = {
                'employee': employee_dict,
                'employee_id': result.get('employee_id', employee_dict.get('employee_id')),
                'cognito_account': result.get('cognito_account', {})
            }
            
            # Add warnings if any
            if result.get('warnings'):
                response_data['warnings'] = result['warnings']
            
            return APIResponse.success(
                data=response_data,
                message=result.get('message', 'Employee created successfully'),
                status_code=201
            )
        else:
            status_code = 409 if result.get('error_code') == 'DUPLICATE_EMAIL' else 400
            return APIResponse.error(
                result['error'],
                status_code,
                result.get('error_code', 'CREATE_FAILED')
            )
    
    except Exception as e:
        logger.error(f"Unexpected error in create employee handler: {str(e)}")
        return APIResponse.error(
            'Internal server error',
            500,
            'INTERNAL_ERROR'
        )