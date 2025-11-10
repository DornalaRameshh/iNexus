"""
Employee service layer
Implements business logic for employee CRUD operations with Cognito integration
"""
import uuid
import sys
import os
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

# Add modules to path
current_dir = os.path.dirname(__file__)
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, os.path.join(parent_dir, 'shared'))
sys.path.insert(0, parent_dir)

from repositories.employee_repo import EmployeeRepository
from models.employee_models import (
    Employee, EmployeeCreateRequest, EmployeeUpdateRequest,
    EmployeeStatus, EmploymentType
)
from shared.cognito_service import CognitoUserService

logger = logging.getLogger(__name__)


class EmployeeService:
    """Service layer for employee business logic with Cognito integration"""
    
    def __init__(self):
        self.employee_repo = EmployeeRepository()
        self.cognito_service = CognitoUserService()
    
    def create_employee(
        self,
        tenant_id: str,
        request: EmployeeCreateRequest,
        created_by: str,
        password_option: str = 'send_email',
        temporary_password: Optional[str] = None
    ) -> Dict[str, Any]:
        """Create a new employee with validation and Cognito user account"""
        try:
            # Validate request
            validation_result = self._validate_create_request(request)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': validation_result['error'],
                    'error_code': 'VALIDATION_ERROR'
                }
            
            # Generate employee ID and user ID
            employee_id = self._generate_employee_id()
            user_id = str(uuid.uuid4())
            
            # Convert request to Employee model
            employee = request.to_employee(tenant_id, employee_id, user_id)
            employee.created_by = created_by
            employee.updated_by = created_by
            
            # Check for duplicate email
            email_check = self.employee_repo.get_employee_by_email(tenant_id, request.email)
            if email_check['success'] and email_check['employee']:
                return {
                    'success': False,
                    'error': f'Employee with email {request.email} already exists',
                    'error_code': 'DUPLICATE_EMAIL'
                }
            
            # Validate manager exists (if provided)
            if request.manager_id:
                manager_result = self.employee_repo.get_employee_by_id(tenant_id, request.manager_id)
                if not manager_result['success']:
                    return {
                        'success': False,
                        'error': f'Manager with ID {request.manager_id} not found',
                        'error_code': 'INVALID_MANAGER'
                    }
            
            # Create employee in repository first
            result = self.employee_repo.create_employee(employee, created_by)
            if not result['success']:
                return result
            
            # Create Cognito user account
            cognito_data = {
                'employee_id': employee_id,
                'employee_number': employee.job_info.employee_number,
                'email': employee.system_info.email,
                'first_name': employee.personal_info.first_name,
                'last_name': employee.personal_info.last_name,
                'tenant_id': tenant_id,
                'department': employee.job_info.department_id,
                'job_title': employee.job_info.job_title
            }
            
            cognito_result = self.cognito_service.create_user_account(
                cognito_data, password_option, temporary_password
            )
            
            # Update employee with Cognito user details
            if cognito_result['success']:
                # Update employee record with Cognito user sub
                update_data = {
                    'cognito_user_sub': cognito_result.get('user_sub'),
                    'cognito_status': cognito_result.get('user_status', 'PENDING_ACTIVATION'),
                    'account_status': 'ACTIVE' if cognito_result.get('user_status') == 'CONFIRMED' else 'PENDING_ACTIVATION'
                }
                
                self.employee_repo.update_employee_system_fields(tenant_id, employee_id, update_data, created_by)
                
                return {
                    'success': True,
                    'employee': result['employee'],
                    'cognito_account': {
                        'user_sub': cognito_result.get('user_sub'),
                        'user_status': cognito_result.get('user_status'),
                        'password_option': cognito_result.get('password_option'),
                        'email_sent': cognito_result.get('email_sent', False),
                        'credentials_sent': cognito_result.get('credentials_sent', False),
                        'temporary_password': cognito_result.get('temporary_password') if password_option in ['set_password', 'temporary_password'] else None,
                        'force_password_change': cognito_result.get('force_password_change', False)
                    },
                    'message': f'Employee created successfully. {cognito_result.get("message", "")}'
                }
            else:
                # Cognito account creation failed - log error but don't fail employee creation
                logger.error(f"Failed to create Cognito account for employee {employee_id}: {cognito_result.get('error')}")
                
                # Update employee status to indicate account creation issue
                update_data = {
                    'account_status': 'ACCOUNT_CREATION_FAILED',
                    'account_creation_error': cognito_result.get('error', 'Unknown error')
                }
                self.employee_repo.update_employee_system_fields(tenant_id, employee_id, update_data, created_by)
                
                return {
                    'success': True,
                    'employee': result['employee'],
                    'cognito_account': {
                        'creation_failed': True,
                        'error': cognito_result.get('error'),
                        'error_code': cognito_result.get('error_code')
                    },
                    'warnings': ['Employee created but user account creation failed. Manual account setup required.'],
                    'message': 'Employee created successfully but user account creation failed'
                }
            
            if result['success']:
                logger.info(f"Employee created successfully: {employee_id}")
                return {
                    'success': True,
                    'employee': result['employee'],
                    'employee_id': employee_id,
                    'message': 'Employee created successfully'
                }
            else:
                return result
            
        except Exception as e:
            logger.error(f"Failed to create employee: {str(e)}")
            return {
                'success': False,
                'error': 'Internal server error',
                'error_code': 'INTERNAL_ERROR'
            }
    
    def get_employee(
        self,
        tenant_id: str,
        employee_id: str,
        requesting_user_id: str
    ) -> Dict[str, Any]:
        """Get employee by ID with access control"""
        try:
            # Get employee from repository
            result = self.employee_repo.get_employee_by_id(tenant_id, employee_id)
            
            if not result['success']:
                return result
            
            employee = result['employee']
            
            # Access control: Can view own record or if manager/HR
            if not self._can_view_employee(requesting_user_id, employee):
                return {
                    'success': False,
                    'error': 'Access denied',
                    'error_code': 'ACCESS_DENIED'
                }
            
            return {
                'success': True,
                'employee': employee
            }
            
        except Exception as e:
            logger.error(f"Failed to get employee: {str(e)}")
            return {
                'success': False,
                'error': 'Internal server error',
                'error_code': 'INTERNAL_ERROR'
            }
    
    def update_employee(
        self,
        tenant_id: str,
        employee_id: str,
        request: EmployeeUpdateRequest,
        updated_by: str,
        version: int = None
    ) -> Dict[str, Any]:
        """Update employee with validation"""
        try:
            # Validate update request
            validation_result = self._validate_update_request(request)
            if not validation_result['valid']:
                return {
                    'success': False,
                    'error': validation_result['error'],
                    'error_code': 'VALIDATION_ERROR'
                }
            
            # Get current employee
            current_result = self.employee_repo.get_employee_by_id(tenant_id, employee_id)
            if not current_result['success']:
                return current_result
            
            current_employee = current_result['employee']
            
            # Access control: Can update own basic info or if manager/HR
            if not self._can_update_employee(updated_by, current_employee, request):
                return {
                    'success': False,
                    'error': 'Access denied for requested updates',
                    'error_code': 'ACCESS_DENIED'
                }
            
            # Validate manager change (if provided)
            updates = request.get_updates()
            if 'manager_id' in updates:
                manager_result = self.employee_repo.get_employee_by_id(tenant_id, updates['manager_id'])
                if not manager_result['success']:
                    return {
                        'success': False,
                        'error': f'Manager with ID {updates["manager_id"]} not found',
                        'error_code': 'INVALID_MANAGER'
                    }
                
                # Prevent circular reporting
                if self._creates_circular_reporting(tenant_id, employee_id, updates['manager_id']):
                    return {
                        'success': False,
                        'error': 'Manager assignment would create circular reporting',
                        'error_code': 'CIRCULAR_REPORTING'
                    }
            
            # Update employee in repository
            result = self.employee_repo.update_employee(
                tenant_id, employee_id, updates, updated_by, version
            )
            
            if result['success']:
                logger.info(f"Employee updated successfully: {employee_id}")
                return {
                    'success': True,
                    'employee': result['employee'],
                    'message': 'Employee updated successfully'
                }
            else:
                return result
            
        except Exception as e:
            logger.error(f"Failed to update employee: {str(e)}")
            return {
                'success': False,
                'error': 'Internal server error',
                'error_code': 'INTERNAL_ERROR'
            }
    
    def delete_employee(
        self,
        tenant_id: str,
        employee_id: str,
        deleted_by: str,
        reason: str = None
    ) -> Dict[str, Any]:
        """Delete employee (soft delete)"""
        try:
            # Get current employee
            current_result = self.employee_repo.get_employee_by_id(tenant_id, employee_id)
            if not current_result['success']:
                return current_result
            
            current_employee = current_result['employee']
            
            # Access control: Only HR can delete employees
            if not self._can_delete_employee(deleted_by):
                return {
                    'success': False,
                    'error': 'Access denied - insufficient permissions',
                    'error_code': 'ACCESS_DENIED'
                }
            
            # Check if employee has direct reports
            reports_result = self.employee_repo.get_direct_reports(tenant_id, employee_id)
            if reports_result['success'] and reports_result['count'] > 0:
                return {
                    'success': False,
                    'error': 'Cannot delete employee with direct reports',
                    'error_code': 'HAS_DIRECT_REPORTS'
                }
            
            # Soft delete employee
            result = self.employee_repo.delete_employee(tenant_id, employee_id, deleted_by, soft_delete=True)
            
            if result['success']:
                logger.info(f"Employee deleted successfully: {employee_id}")
                return {
                    'success': True,
                    'message': 'Employee deleted successfully'
                }
            else:
                return result
            
        except Exception as e:
            logger.error(f"Failed to delete employee: {str(e)}")
            return {
                'success': False,
                'error': 'Internal server error',
                'error_code': 'INTERNAL_ERROR'
            }
    
    def list_employees(
        self,
        tenant_id: str,
        requesting_user_id: str,
        status: str = 'ACTIVE',
        department_id: str = None,
        manager_id: str = None,
        limit: int = 50,
        last_key: str = None
    ) -> Dict[str, Any]:
        """List employees with filtering and access control"""
        try:
            # Access control: Can list employees based on role
            if not self._can_list_employees(requesting_user_id):
                return {
                    'success': False,
                    'error': 'Access denied',
                    'error_code': 'ACCESS_DENIED'
                }
            
            # If user is a manager, filter to their reports only (unless HR/Admin)
            if not self._is_hr_or_admin(requesting_user_id) and not manager_id:
                manager_id = requesting_user_id  # Limit to their reports
            
            result = self.employee_repo.list_employees(
                tenant_id, status, department_id, manager_id, limit, last_key
            )
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to list employees: {str(e)}")
            return {
                'success': False,
                'error': 'Internal server error',
                'error_code': 'INTERNAL_ERROR',
                'employees': [],
                'count': 0
            }
    
    def search_employees(
        self,
        tenant_id: str,
        search_text: str,
        requesting_user_id: str,
        status: str = 'ACTIVE',
        limit: int = 20
    ) -> Dict[str, Any]:
        """Search employees with access control"""
        try:
            # Access control
            if not self._can_search_employees(requesting_user_id):
                return {
                    'success': False,
                    'error': 'Access denied',
                    'error_code': 'ACCESS_DENIED'
                }
            
            result = self.employee_repo.search_employees(tenant_id, search_text, status, limit)
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to search employees: {str(e)}")
            return {
                'success': False,
                'error': 'Internal server error',
                'error_code': 'INTERNAL_ERROR',
                'employees': [],
                'count': 0
            }
    
    def get_direct_reports(
        self,
        tenant_id: str,
        manager_id: str,
        requesting_user_id: str,
        status: str = 'ACTIVE'
    ) -> Dict[str, Any]:
        """Get direct reports for a manager"""
        try:
            # Access control: Can view own reports or if HR/Admin
            if not (requesting_user_id == manager_id or self._is_hr_or_admin(requesting_user_id)):
                return {
                    'success': False,
                    'error': 'Access denied',
                    'error_code': 'ACCESS_DENIED'
                }
            
            result = self.employee_repo.get_direct_reports(tenant_id, manager_id, status)
            
            return result
            
        except Exception as e:
            logger.error(f"Failed to get direct reports: {str(e)}")
            return {
                'success': False,
                'error': 'Internal server error',
                'error_code': 'INTERNAL_ERROR',
                'employees': [],
                'count': 0
            }
    
    def _generate_employee_id(self) -> str:
        """Generate unique employee ID"""
        timestamp = int(datetime.utcnow().timestamp())
        return f"EMP{timestamp}"
    
    def _validate_create_request(self, request: EmployeeCreateRequest) -> Dict[str, Any]:
        """Validate employee creation request"""
        errors = []
        
        # Required field validation
        if not request.first_name or len(request.first_name.strip()) < 2:
            errors.append("First name must be at least 2 characters")
        
        if not request.last_name or len(request.last_name.strip()) < 2:
            errors.append("Last name must be at least 2 characters")
        
        if not request.email or '@' not in request.email:
            errors.append("Valid email is required")
        
        if not request.job_title or len(request.job_title.strip()) < 2:
            errors.append("Job title is required")
        
        if not request.department_id:
            errors.append("Department ID is required")
        
        if not request.location_id:
            errors.append("Location ID is required")
        
        # Date validation
        if request.hire_date:
            try:
                hire_date = datetime.fromisoformat(request.hire_date).date()
                if hire_date > datetime.utcnow().date():
                    errors.append("Hire date cannot be in the future")
            except ValueError:
                errors.append("Invalid hire date format (use YYYY-MM-DD)")
        
        if request.date_of_birth:
            try:
                birth_date = datetime.fromisoformat(request.date_of_birth).date()
                if birth_date > datetime.utcnow().date():
                    errors.append("Date of birth cannot be in the future")
            except ValueError:
                errors.append("Invalid date of birth format (use YYYY-MM-DD)")
        
        return {
            'valid': len(errors) == 0,
            'error': '; '.join(errors) if errors else None
        }
    
    def _validate_update_request(self, request: EmployeeUpdateRequest) -> Dict[str, Any]:
        """Validate employee update request"""
        errors = []
        updates = request.get_updates()
        
        # Validate updated fields
        if 'first_name' in updates and len(updates['first_name'].strip()) < 2:
            errors.append("First name must be at least 2 characters")
        
        if 'last_name' in updates and len(updates['last_name'].strip()) < 2:
            errors.append("Last name must be at least 2 characters")
        
        if 'job_title' in updates and len(updates['job_title'].strip()) < 2:
            errors.append("Job title must be at least 2 characters")
        
        return {
            'valid': len(errors) == 0,
            'error': '; '.join(errors) if errors else None
        }
    
    def _can_view_employee(self, requesting_user_id: str, employee: Employee) -> bool:
        """Check if user can view employee record"""
        # Can view own record
        if requesting_user_id == employee.system_info.user_id:
            return True
        
        # Managers can view their reports
        if employee.job_info.manager_id == requesting_user_id:
            return True
        
        # HR and admins can view all
        if self._is_hr_or_admin(requesting_user_id):
            return True
        
        return False
    
    def _can_update_employee(
        self, 
        requesting_user_id: str, 
        employee: Employee, 
        request: EmployeeUpdateRequest
    ) -> bool:
        """Check if user can update employee record"""
        updates = request.get_updates()
        
        # HR and admins can update everything
        if self._is_hr_or_admin(requesting_user_id):
            return True
        
        # Employees can update their own basic personal info
        if requesting_user_id == employee.system_info.user_id:
            allowed_self_updates = {'personal_email', 'phone', 'middle_name'}
            if all(field in allowed_self_updates for field in updates.keys()):
                return True
        
        # Managers can update their reports' job info
        if employee.job_info.manager_id == requesting_user_id:
            allowed_manager_updates = {'job_title', 'cost_center', 'work_location_type'}
            if all(field in allowed_manager_updates for field in updates.keys()):
                return True
        
        return False
    
    def _can_delete_employee(self, requesting_user_id: str) -> bool:
        """Check if user can delete employees"""
        # Only HR and admins can delete
        return self._is_hr_or_admin(requesting_user_id)
    
    def _can_list_employees(self, requesting_user_id: str) -> bool:
        """Check if user can list employees"""
        # All authenticated users can list (with scope restrictions)
        return True
    
    def _can_search_employees(self, requesting_user_id: str) -> bool:
        """Check if user can search employees"""
        # All authenticated users can search
        return True
    
    def _is_hr_or_admin(self, user_id: str) -> bool:
        """Check if user has HR or admin role"""
        # TODO: Implement role checking via policy engine
        # For now, assume this is implemented
        return False
    
    def _creates_circular_reporting(
        self, 
        tenant_id: str, 
        employee_id: str, 
        new_manager_id: str
    ) -> bool:
        """Check if manager assignment would create circular reporting"""
        # TODO: Implement circular reporting detection
        # This would involve traversing the manager hierarchy
        return False
    
    def reset_employee_password(self, tenant_id: str, employee_id: str, requesting_user_id: str) -> Dict[str, Any]:
        """Reset password for employee's Cognito account"""
        try:
            # Get employee details
            employee_result = self.employee_repo.get_employee_by_id(tenant_id, employee_id)
            if not employee_result['success']:
                return {
                    'success': False,
                    'error': 'Employee not found',
                    'error_code': 'EMPLOYEE_NOT_FOUND'
                }
            
            employee = employee_result['employee']
            
            # Check if user can reset password for this employee
            if not self._can_manage_employee_account(requesting_user_id, employee):
                return {
                    'success': False,
                    'error': 'Access denied - cannot reset password for this employee',
                    'error_code': 'ACCESS_DENIED'
                }
            
            # Reset password using Cognito service
            username = employee.email  # Using email as username
            result = self.cognito_service.initiate_password_reset(username)
            
            if result['success']:
                # Log the password reset action
                logger.info(f"Password reset initiated for employee {employee_id} by user {requesting_user_id}")
                
                return {
                    'success': True,
                    'message': 'Password reset email sent successfully',
                    'employee_id': employee_id,
                    'reset_initiated': True
                }
            else:
                return {
                    'success': False,
                    'error': result['error'],
                    'error_code': result.get('error_code', 'PASSWORD_RESET_FAILED')
                }
                
        except Exception as e:
            logger.error(f"Error resetting password for employee {employee_id}: {str(e)}")
            return {
                'success': False,
                'error': 'Failed to reset password',
                'error_code': 'PASSWORD_RESET_ERROR'
            }
    
    def resend_invitation(self, tenant_id: str, employee_id: str, requesting_user_id: str) -> Dict[str, Any]:
        """Resend invitation email to employee"""
        try:
            # Get employee details
            employee_result = self.employee_repo.get_employee_by_id(tenant_id, employee_id)
            if not employee_result['success']:
                return {
                    'success': False,
                    'error': 'Employee not found',
                    'error_code': 'EMPLOYEE_NOT_FOUND'
                }
            
            employee = employee_result['employee']
            
            # Check permissions
            if not self._can_manage_employee_account(requesting_user_id, employee):
                return {
                    'success': False,
                    'error': 'Access denied - cannot resend invitation for this employee',
                    'error_code': 'ACCESS_DENIED'
                }
            
            # Resend invitation using Cognito service
            username = employee.email
            result = self.cognito_service.resend_invitation(username)
            
            if result['success']:
                logger.info(f"Invitation resent for employee {employee_id} by user {requesting_user_id}")
                
                return {
                    'success': True,
                    'message': 'Invitation email resent successfully',
                    'employee_id': employee_id,
                    'email_sent': True
                }
            else:
                return {
                    'success': False,
                    'error': result['error'],
                    'error_code': result.get('error_code', 'INVITATION_RESEND_FAILED')
                }
                
        except Exception as e:
            logger.error(f"Error resending invitation for employee {employee_id}: {str(e)}")
            return {
                'success': False,
                'error': 'Failed to resend invitation',
                'error_code': 'INVITATION_RESEND_ERROR'
            }
    
    def disable_employee_account(self, tenant_id: str, employee_id: str, requesting_user_id: str, reason: str = None) -> Dict[str, Any]:
        """Disable employee's Cognito account"""
        try:
            # Get employee details
            employee_result = self.employee_repo.get_employee_by_id(tenant_id, employee_id)
            if not employee_result['success']:
                return {
                    'success': False,
                    'error': 'Employee not found',
                    'error_code': 'EMPLOYEE_NOT_FOUND'
                }
            
            employee = employee_result['employee']
            
            # Check permissions
            if not self._can_manage_employee_account(requesting_user_id, employee):
                return {
                    'success': False,
                    'error': 'Access denied - cannot disable account for this employee',
                    'error_code': 'ACCESS_DENIED'
                }
            
            # Disable account using Cognito service
            username = employee.email
            result = self.cognito_service.disable_user(username)
            
            if result['success']:
                # Update employee record
                update_data = {
                    'account_status': 'DISABLED',
                    'account_disabled_reason': reason,
                    'account_disabled_by': requesting_user_id,
                    'account_disabled_at': datetime.utcnow().isoformat()
                }
                self.employee_repo.update_employee_system_fields(tenant_id, employee_id, update_data, requesting_user_id)
                
                logger.info(f"Account disabled for employee {employee_id} by user {requesting_user_id}. Reason: {reason}")
                
                return {
                    'success': True,
                    'message': 'Employee account disabled successfully',
                    'employee_id': employee_id,
                    'account_disabled': True
                }
            else:
                return {
                    'success': False,
                    'error': result['error'],
                    'error_code': result.get('error_code', 'ACCOUNT_DISABLE_FAILED')
                }
                
        except Exception as e:
            logger.error(f"Error disabling account for employee {employee_id}: {str(e)}")
            return {
                'success': False,
                'error': 'Failed to disable account',
                'error_code': 'ACCOUNT_DISABLE_ERROR'
            }
    
    def enable_employee_account(self, tenant_id: str, employee_id: str, requesting_user_id: str) -> Dict[str, Any]:
        """Enable employee's Cognito account"""
        try:
            # Get employee details
            employee_result = self.employee_repo.get_employee_by_id(tenant_id, employee_id)
            if not employee_result['success']:
                return {
                    'success': False,
                    'error': 'Employee not found',
                    'error_code': 'EMPLOYEE_NOT_FOUND'
                }
            
            employee = employee_result['employee']
            
            # Check permissions
            if not self._can_manage_employee_account(requesting_user_id, employee):
                return {
                    'success': False,
                    'error': 'Access denied - cannot enable account for this employee',
                    'error_code': 'ACCESS_DENIED'
                }
            
            # Enable account using Cognito service
            username = employee.email
            result = self.cognito_service.enable_user(username)
            
            if result['success']:
                # Update employee record
                update_data = {
                    'account_status': 'ACTIVE',
                    'account_disabled_reason': None,
                    'account_disabled_by': None,
                    'account_disabled_at': None,
                    'account_enabled_by': requesting_user_id,
                    'account_enabled_at': datetime.utcnow().isoformat()
                }
                self.employee_repo.update_employee_system_fields(tenant_id, employee_id, update_data, requesting_user_id)
                
                logger.info(f"Account enabled for employee {employee_id} by user {requesting_user_id}")
                
                return {
                    'success': True,
                    'message': 'Employee account enabled successfully',
                    'employee_id': employee_id,
                    'account_enabled': True
                }
            else:
                return {
                    'success': False,
                    'error': result['error'],
                    'error_code': result.get('error_code', 'ACCOUNT_ENABLE_FAILED')
                }
                
        except Exception as e:
            logger.error(f"Error enabling account for employee {employee_id}: {str(e)}")
            return {
                'success': False,
                'error': 'Failed to enable account',
                'error_code': 'ACCOUNT_ENABLE_ERROR'
            }
    
    def get_employee_account_status(self, tenant_id: str, employee_id: str, requesting_user_id: str) -> Dict[str, Any]:
        """Get employee's Cognito account status"""
        try:
            # Get employee details
            employee_result = self.employee_repo.get_employee_by_id(tenant_id, employee_id)
            if not employee_result['success']:
                return {
                    'success': False,
                    'error': 'Employee not found',
                    'error_code': 'EMPLOYEE_NOT_FOUND'
                }
            
            employee = employee_result['employee']
            
            # Check permissions
            if not self._can_view_employee(requesting_user_id, employee):
                return {
                    'success': False,
                    'error': 'Access denied - cannot view account status for this employee',
                    'error_code': 'ACCESS_DENIED'
                }
            
            # Get account details from Cognito
            username = employee.email
            result = self.cognito_service.get_user_details(username)
            
            if result['success']:
                user_details = result['user_details']
                
                return {
                    'success': True,
                    'employee_id': employee_id,
                    'account_status': {
                        'username': user_details['username'],
                        'user_status': user_details['user_status'],
                        'enabled': user_details['enabled'],
                        'email_verified': user_details['attributes'].get('email_verified', 'false') == 'true',
                        'created_date': user_details['user_create_date'],
                        'last_modified_date': user_details['user_last_modified_date'],
                        'employee_attributes': {
                            'employee_id': user_details['attributes'].get('custom:employee_id'),
                            'tenant_id': user_details['attributes'].get('custom:tenant_id'),
                            'department': user_details['attributes'].get('custom:department'),
                            'job_title': user_details['attributes'].get('custom:job_title')
                        }
                    }
                }
            else:
                return {
                    'success': False,
                    'error': result['error'],
                    'error_code': result.get('error_code', 'ACCOUNT_STATUS_FAILED')
                }
                
        except Exception as e:
            logger.error(f"Error getting account status for employee {employee_id}: {str(e)}")
            return {
                'success': False,
                'error': 'Failed to get account status',
                'error_code': 'ACCOUNT_STATUS_ERROR'
            }
    
    def _can_manage_employee_account(self, requesting_user_id: str, employee: Employee) -> bool:
        """Check if user can manage employee's account (reset password, etc.)"""
        # HR and admins can manage all accounts
        if self._is_hr_or_admin(requesting_user_id):
            return True
        
        # Managers can manage their direct reports' accounts
        if employee.job_info.manager_id == requesting_user_id:
            return True
        
        # Users cannot manage their own accounts (must go through manager/HR)
        return False