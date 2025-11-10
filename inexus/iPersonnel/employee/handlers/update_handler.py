"""
Update employee handler
PUT /ipersonnel/employees/{employee_id}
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
from models.employee_models import EmployeeUpdateRequest
from utils.validators import EmployeeValidator

import logging
logger = logging.getLogger(__name__)


@handle_cors
@with_auth
@with_policy('Employee', 'update', 'USER')
@with_audit('employee_update', 'USER')
@validate_json_body()
def handle_update_employee(event, context):
    """Handle employee update request"""
    try:
        # Extract data from event
        tenant_id = event['tenant_id']
        user_id = event['user_id']
        
        # Get employee ID from path parameters
        path_params = event.get('pathParameters', {})
        employee_id = path_params.get('employeeId') or path_params.get('employee_id') or path_params.get('id')
        
        if not employee_id:
            return APIResponse.error(
                'Employee ID is required',
                400,
                'MISSING_EMPLOYEE_ID'
            )
        
        update_data = event['json_body']
        
        logger.info(f"Updating employee {employee_id} for tenant {tenant_id} by user {user_id}")
        
        # Sanitize input data
        sanitized_data = EmployeeValidator.sanitize_employee_data(update_data)
        
        # Validate request data
        validation_result = EmployeeValidator.validate_update_request(sanitized_data)
        if not validation_result['valid']:
            return APIResponse.error(
                validation_result['error'],
                400,
                'VALIDATION_ERROR'
            )
        
        # Create EmployeeUpdateRequest object
        try:
            update_request = EmployeeUpdateRequest(
                first_name=sanitized_data.get('first_name'),
                last_name=sanitized_data.get('last_name'),
                middle_name=sanitized_data.get('middle_name'),
                personal_email=sanitized_data.get('personal_email'),
                phone=sanitized_data.get('phone'),
                job_title=sanitized_data.get('job_title'),
                department_id=sanitized_data.get('department_id'),
                location_id=sanitized_data.get('location_id'),
                manager_id=sanitized_data.get('manager_id'),
                cost_center=sanitized_data.get('cost_center'),
                salary_grade=sanitized_data.get('salary_grade'),
                work_location_type=sanitized_data.get('work_location_type'),
                status=sanitized_data.get('status'),
                date_of_birth=sanitized_data.get('date_of_birth'),
                gender=sanitized_data.get('gender'),
                marital_status=sanitized_data.get('marital_status'),
                nationality=sanitized_data.get('nationality')
            )
        except Exception as e:
            logger.error(f"Failed to create update request object: {str(e)}")
            return APIResponse.error(
                'Invalid request data format',
                400,
                'INVALID_REQUEST'
            )
        
        # Get version for optimistic locking
        version = update_data.get('version')
        
        # Update employee using service
        employee_service = EmployeeService()
        result = employee_service.update_employee(tenant_id, employee_id, update_request, user_id, version)
        
        if result['success']:
            # Convert employee to dict for response
            employee = result['employee']
            if hasattr(employee, 'to_dict'):
                employee_dict = employee.to_dict()
            else:
                employee_dict = employee
            
            return APIResponse.success(
                data={'employee': employee_dict},
                message='Employee updated successfully'
            )
        else:
            status_code = 404 if 'not found' in result['error'].lower() else 400
            if result.get('error_code') == 'ACCESS_DENIED':
                status_code = 403
            elif result.get('error_code') == 'VERSION_CONFLICT':
                status_code = 409
            
            return APIResponse.error(
                result['error'],
                status_code,
                result.get('error_code', 'UPDATE_FAILED')
            )
    
    except Exception as e:
        logger.error(f"Unexpected error in update employee handler: {str(e)}")
        return APIResponse.error(
            'Internal server error',
            500,
            'INTERNAL_ERROR'
        )