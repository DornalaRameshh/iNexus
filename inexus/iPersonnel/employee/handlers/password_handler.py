"""
Password management handler
POST /ipersonnel/employees/{employee_id}/password/reset
POST /ipersonnel/employees/{employee_id}/invitation/resend
POST /ipersonnel/employees/{employee_id}/account/disable
POST /ipersonnel/employees/{employee_id}/account/enable
GET /ipersonnel/employees/{employee_id}/account/status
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
@with_policy('Users', 'reset_password', 'USER')
@with_audit('employee_password_reset', 'USER')
def handle_reset_password(event, context):
    """Handle password reset request"""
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
        
        logger.info(f"Resetting password for employee {employee_id} by user {user_id}")
        
        # Reset password using service
        employee_service = EmployeeService()
        result = employee_service.reset_employee_password(tenant_id, employee_id, user_id)
        
        if result['success']:
            return APIResponse.success(
                data={
                    'employee_id': employee_id,
                    'reset_initiated': result['reset_initiated']
                },
                message=result['message']
            )
        else:
            status_code = 404 if 'not found' in result['error'].lower() else 400
            if result.get('error_code') == 'ACCESS_DENIED':
                status_code = 403
            
            return APIResponse.error(
                result['error'],
                status_code,
                result.get('error_code', 'PASSWORD_RESET_FAILED')
            )
    
    except Exception as e:
        logger.error(f"Unexpected error in password reset handler: {str(e)}")
        return APIResponse.error(
            'Internal server error',
            500,
            'INTERNAL_ERROR'
        )


@handle_cors
@with_auth
@with_policy('Users', 'manage', 'USER')
@with_audit('employee_invitation_resend', 'USER')
def handle_resend_invitation(event, context):
    """Handle resend invitation request"""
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
        
        logger.info(f"Resending invitation for employee {employee_id} by user {user_id}")
        
        # Resend invitation using service
        employee_service = EmployeeService()
        result = employee_service.resend_invitation(tenant_id, employee_id, user_id)
        
        if result['success']:
            return APIResponse.success(
                data={
                    'employee_id': employee_id,
                    'email_sent': result['email_sent']
                },
                message=result['message']
            )
        else:
            status_code = 404 if 'not found' in result['error'].lower() else 400
            if result.get('error_code') == 'ACCESS_DENIED':
                status_code = 403
            
            return APIResponse.error(
                result['error'],
                status_code,
                result.get('error_code', 'INVITATION_RESEND_FAILED')
            )
    
    except Exception as e:
        logger.error(f"Unexpected error in resend invitation handler: {str(e)}")
        return APIResponse.error(
            'Internal server error',
            500,
            'INTERNAL_ERROR'
        )


@handle_cors
@with_auth
@with_policy('Users', 'manage', 'USER')
@with_audit('employee_account_disable', 'USER')
def handle_disable_account(event, context):
    """Handle account disable request"""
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
        
        # Parse request body for reason
        reason = None
        if event.get('body'):
            try:
                if isinstance(event['body'], str):
                    body = json.loads(event['body'])
                else:
                    body = event['body']
                reason = body.get('reason')
            except json.JSONDecodeError:
                pass
        
        logger.info(f"Disabling account for employee {employee_id} by user {user_id}")
        
        # Disable account using service
        employee_service = EmployeeService()
        result = employee_service.disable_employee_account(tenant_id, employee_id, user_id, reason)
        
        if result['success']:
            return APIResponse.success(
                data={
                    'employee_id': employee_id,
                    'account_disabled': result['account_disabled'],
                    'reason': reason
                },
                message=result['message']
            )
        else:
            status_code = 404 if 'not found' in result['error'].lower() else 400
            if result.get('error_code') == 'ACCESS_DENIED':
                status_code = 403
            
            return APIResponse.error(
                result['error'],
                status_code,
                result.get('error_code', 'ACCOUNT_DISABLE_FAILED')
            )
    
    except Exception as e:
        logger.error(f"Unexpected error in disable account handler: {str(e)}")
        return APIResponse.error(
            'Internal server error',
            500,
            'INTERNAL_ERROR'
        )


@handle_cors
@with_auth
@with_policy('Users', 'manage', 'USER')
@with_audit('employee_account_enable', 'USER')
def handle_enable_account(event, context):
    """Handle account enable request"""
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
        
        logger.info(f"Enabling account for employee {employee_id} by user {user_id}")
        
        # Enable account using service
        employee_service = EmployeeService()
        result = employee_service.enable_employee_account(tenant_id, employee_id, user_id)
        
        if result['success']:
            return APIResponse.success(
                data={
                    'employee_id': employee_id,
                    'account_enabled': result['account_enabled']
                },
                message=result['message']
            )
        else:
            status_code = 404 if 'not found' in result['error'].lower() else 400
            if result.get('error_code') == 'ACCESS_DENIED':
                status_code = 403
            
            return APIResponse.error(
                result['error'],
                status_code,
                result.get('error_code', 'ACCOUNT_ENABLE_FAILED')
            )
    
    except Exception as e:
        logger.error(f"Unexpected error in enable account handler: {str(e)}")
        return APIResponse.error(
            'Internal server error',
            500,
            'INTERNAL_ERROR'
        )


@handle_cors
@with_auth
@with_policy('Users', 'view', 'USER')
@with_audit('employee_account_status', 'USER')
def handle_get_account_status(event, context):
    """Handle get account status request"""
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
        
        logger.info(f"Getting account status for employee {employee_id} by user {user_id}")
        
        # Get account status using service
        employee_service = EmployeeService()
        result = employee_service.get_employee_account_status(tenant_id, employee_id, user_id)
        
        if result['success']:
            return APIResponse.success(
                data={
                    'employee_id': result['employee_id'],
                    'account_status': result['account_status']
                },
                message='Account status retrieved successfully'
            )
        else:
            status_code = 404 if 'not found' in result['error'].lower() else 400
            if result.get('error_code') == 'ACCESS_DENIED':
                status_code = 403
            
            return APIResponse.error(
                result['error'],
                status_code,
                result.get('error_code', 'ACCOUNT_STATUS_FAILED')
            )
    
    except Exception as e:
        logger.error(f"Unexpected error in get account status handler: {str(e)}")
        return APIResponse.error(
            'Internal server error',
            500,
            'INTERNAL_ERROR'
        )