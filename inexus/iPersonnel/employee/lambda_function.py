"""
Main Lambda function entry point for employee CRUD operations 
This is the AWS Lambda entry point that routes requests to apropriate handlers
"""
import json
import sys
import os

# Add the current directory to Python path for imports
current_dir = os.path.dirname(__file__)
sys.path.insert(0, current_dir)
sys.path.insert(0, os.path.join(current_dir, 'shared'))

# Import handlers
from handlers.create_handler import handle_create_employee
from handlers.get_handler import handle_get_employee
from handlers.update_handler import handle_update_employee
from handlers.delete_handler import handle_delete_employee
from handlers.list_handler import handle_list_employees
from handlers.password_handler import (
    handle_reset_password, handle_resend_invitation, 
    handle_disable_account, handle_enable_account, handle_get_account_status
)

# Import middleware
from shared.middleware import APIResponse
import logging

# Configure logging
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)


def router(event, context):
    """Route requests based on HTTP method and path"""
    try:
        # Log the incoming event for debugging
        logger.info(f"Routing request: {event.get('httpMethod')} {event.get('path')}")
        logger.info(f"Event: {json.dumps(event, default=str)}")
        
        # Extract HTTP method and path
        http_method = event.get('httpMethod', '').upper()
        path = event.get('path', '')
        
        # Handle CORS preflight requests
        if http_method == 'OPTIONS':
            return APIResponse.success(data={}, message='CORS preflight')
        
        # Route based on method and path
        if http_method == 'GET':
            if path == '/employees' or path.endswith('/employees'):
                return handle_list_employees(event, context)
            elif '/employees/' in path:
                if path.endswith('/account/status'):
                    return handle_get_account_status(event, context)
                else:
                    return handle_get_employee(event, context)
        
        elif http_method == 'POST':
            if path == '/employees' or path.endswith('/employees'):
                return handle_create_employee(event, context)
            elif '/password/reset' in path:
                return handle_reset_password(event, context)
            elif '/invitation/resend' in path:
                return handle_resend_invitation(event, context)
            elif '/account/disable' in path:
                return handle_disable_account(event, context)
            elif '/account/enable' in path:
                return handle_enable_account(event, context)
        
        elif http_method == 'PUT' and '/employees/' in path:
            return handle_update_employee(event, context)
        
        elif http_method == 'DELETE' and '/employees/' in path:
            return handle_delete_employee(event, context)
        
        # If we get here, the route is not supported
        return APIResponse.error(
            f'Method {http_method} not allowed for path {path}',
            405,
            'METHOD_NOT_ALLOWED'
        )
    
    except ImportError as e:
        logger.error(f"Import error in router: {str(e)}")
        return APIResponse.error(
            'Configuration error',
            500,
            'IMPORT_ERROR'
        )
    except Exception as e:
        logger.error(f"Error in router: {str(e)}")
        return APIResponse.error(
            'Internal server error',
            500,
            'INTERNAL_ERROR'
        )


def lambda_handler(event, context):
    """Main AWS Lambda handler function"""
    return router(event, context)


# For backward compatibility - some AWS configurations might call this directly
def handler(event, context):
    """Alternative handler name for backward comptibility"""
    return lambda_handler(event, context)