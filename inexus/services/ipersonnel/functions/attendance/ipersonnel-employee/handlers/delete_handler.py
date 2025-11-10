"""
Delete employee handler
DELETE /ipersonnel/employees/{employee_id}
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
@with_policy('Employee', 'delete', 'USER')
@with_audit('employee_delete', 'USER')
def handle_delete_employee(event, context):
    """Handle employee deletion request"""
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
        
        # Get optional reason from query parameters
        query_params = event.get('queryStringParameters') or {}
        reason = query_params.get('reason')
        
        logger.info(f"Deleting employee {employee_id} for tenant {tenant_id} by user {user_id}")
        
        # Delete employee using service
        employee_service = EmployeeService()
        result = employee_service.delete_employee(tenant_id, employee_id, user_id, reason)
        
        if result['success']:
            return APIResponse.success(
                data={'employee_id': employee_id},
                message='Employee deleted successfully'
            )
        else:
            status_code = 404 if 'not found' in result['error'].lower() else 400
            if result.get('error_code') == 'ACCESS_DENIED':
                status_code = 403
            elif result.get('error_code') == 'HAS_DIRECT_REPORTS':
                status_code = 409
            
            return APIResponse.error(
                result['error'],
                status_code,
                result.get('error_code', 'DELETE_FAILED')
            )
    
    except Exception as e:
        logger.error(f"Unexpected error in delete employee handler: {str(e)}")
        return APIResponse.error(
            'Internal server error',
            500,
            'INTERNAL_ERROR'
        )