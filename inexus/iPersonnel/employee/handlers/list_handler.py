"""
List/Search employees handler
GET /ipersonnel/employees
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
@with_audit('employee_list', 'USER')
def handle_list_employees(event, context):
    """Handle employee list/search request"""
    try:
        # Extract data from event
        tenant_id = event['tenant_id']
        user_id = event['user_id']
        
        # Get query parameters
        query_params = event.get('queryStringParameters') or {}
        
        # Search parameters
        search_term = query_params.get('search')
        search_type = query_params.get('search_type', 'name')  # name, email, employee_number
        
        # Filters
        department = query_params.get('department')
        job_title = query_params.get('job_title')
        manager_id = query_params.get('manager_id')
        status = query_params.get('status', 'ACTIVE')
        
        # Pagination
        try:
            page = int(query_params.get('page', 1))
            limit = int(query_params.get('limit', 50))
            # Ensure reasonable limits
            page = max(1, page)
            limit = min(max(1, limit), 100)
        except (ValueError, TypeError):
            page = 1
            limit = 50
        
        # Sorting
        sort_by = query_params.get('sort_by', 'last_name')
        sort_order = query_params.get('sort_order', 'asc')
        
        logger.info(f"Listing employees for tenant {tenant_id} - search: {search_term}, type: {search_type}")
        
        # Get employees using service
        employee_service = EmployeeService()
        
        if search_term:
            # Search employees
            result = employee_service.search_employees(
                tenant_id=tenant_id,
                search_text=search_term,
                requesting_user_id=user_id,
                status=status,
                limit=limit
            )
        else:
            # List all employees with filters
            result = employee_service.list_employees(
                tenant_id=tenant_id,
                requesting_user_id=user_id,
                status=status,
                department_id=department,
                manager_id=manager_id,
                limit=limit
            )
        
        if result['success']:
            return APIResponse.success(
                data={
                    'employees': result['employees'],
                    'pagination': {
                        'page': page,
                        'limit': limit,
                        'total': result.get('total', len(result['employees'])),
                        'has_more': result.get('has_more', False)
                    },
                    'filters': {
                        'department': department,
                        'job_title': job_title,
                        'manager_id': manager_id,
                        'status': status,
                        'search_term': search_term,
                        'search_type': search_type
                    },
                    'sorting': {
                        'sort_by': sort_by,
                        'sort_order': sort_order
                    }
                },
                message='Employees retrieved successfully'
            )
        else:
            status_code = 404 if 'not found' in result['error'].lower() else 400
            if result.get('error_code') == 'ACCESS_DENIED':
                status_code = 403
            
            return APIResponse.error(
                result['error'],
                status_code,
                result.get('error_code', 'LIST_FAILED')
            )
    
    except Exception as e:
        logger.error(f"Unexpected error in list employees handler: {str(e)}")
        return APIResponse.error(
            'Internal server error',
            500,
            'INTERNAL_ERROR'
        )