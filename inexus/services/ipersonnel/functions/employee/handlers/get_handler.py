"""
Get employee handler
GET /ipersonnel/employees/{employee_id}
"""
import json
import sys
import os

# Add modules to path
current_dir = os.path.dirname(__file__)
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, os.path.join(parent_dir, 'shared'))
sys.path.insert(0, parent_dir)

from shared.middleware import with_auth, with_policy, with_audit, handle_cors, APIResponse
from services.employee_service import EmployeeService

import logging
logger = logging.getLogger(__name__)


@handle_cors
@with_auth
@with_policy('Employee', 'view', 'USER')
@with_audit('employee_read', 'USER')
def handle_get_employee(event, context):
    """Handle get employee request"""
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
        
        logger.info(f"Getting employee {employee_id} for tenant {tenant_id} by user {user_id}")
        
        # Get employee using service
        employee_service = EmployeeService()
        result = employee_service.get_employee(tenant_id, employee_id, user_id)
        
        if result['success']:
            # Convert employee to dict for response
            employee = result['employee']
            if hasattr(employee, 'to_dict'):
                employee_dict = employee.to_dict()
            else:
                employee_dict = employee
            
            return APIResponse.success(
                data={'employee': employee_dict},
                message='Employee retrieved successfully'
            )
        else:
            status_code = 404 if 'not found' in result['error'].lower() else 403
            if result.get('error_code') == 'ACCESS_DENIED':
                status_code = 403
            
            return APIResponse.error(
                result['error'],
                status_code,
                result.get('error_code', 'GET_FAILED')
            )
    
    except Exception as e:
        logger.error(f"Unexpected error in get employee handler: {str(e)}")
        return APIResponse.error(
            'Internal server error',
            500,
            'INTERNAL_ERROR'
        )