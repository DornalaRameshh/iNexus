"""
Employee repository for DynamoDB operations
Implements CRUD operations following the MasterDataTable schema
"""
import boto3
from boto3.dynamodb.conditions import Key, Attr
from typing import Dict, Any, List, Optional
from datetime import datetime
from dataclasses import asdict
import uuid
import logging

import sys
import os

# Add modules to path
current_dir = os.path.dirname(__file__)
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, os.path.join(parent_dir, 'shared'))
sys.path.insert(0, parent_dir)

from shared.db import DynamoDBHelper
from models.employee_models import Employee, EmployeeCreateRequest, EmployeeUpdateRequest

logger = logging.getLogger(__name__)


class EmployeeRepository:
    """Repository for employee CRUD operations in DynamoDB"""
    
    def __init__(self):
        # Support both DYNAMODB_TABLE_NAME and DYNAMODB_TABLE for backward compatibility
        table_name = os.environ.get('DYNAMODB_TABLE_NAME') or os.environ.get('DYNAMODB_TABLE', 'iPersonnel_MasterData')
        table_name = table_name.strip()  # Remove any leading/trailing whitespace
        self.db_helper = DynamoDBHelper(table_name)
        self.dynamodb = boto3.resource('dynamodb')
        self.table = self.dynamodb.Table(table_name)
    
    def create_employee(
        self,
        employee: Employee,
        created_by: str
    ) -> Dict[str, Any]:
        """Create a new employee record"""
        try:
            # Generate unique employee ID if not provided
            if not employee.employee_id:
                employee.employee_id = f"EMP{int(datetime.utcnow().timestamp())}"
            
            # Convert to DynamoDB item
            item = employee.to_dynamodb_item()
            item['CreatedBy'] = created_by
            item['UpdatedBy'] = created_by
            
            # Check if employee with same email already exists
            existing = self.get_employee_by_email(employee.tenant_id, employee.system_info.email)
            if existing['success'] and existing['employee']:
                return {
                    'success': False,
                    'error': 'Employee with this email already exists',
                    'error_code': 'DUPLICATE_EMAIL'
                }
            
            # Create the item
            self.table.put_item(
                Item=item,
                ConditionExpression='attribute_not_exists(PK)'  # Prevent overwrite
            )
            
            logger.info(f"Created employee: {employee.employee_id} for tenant {employee.tenant_id}")
            
            return {
                'success': True,
                'employee': employee,
                'employee_id': employee.employee_id
            }
            
        except Exception as e:
            logger.error(f"Failed to create employee: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_employee_by_id(
        self,
        tenant_id: str,
        employee_id: str
    ) -> Dict[str, Any]:
        """Get employee by ID"""
        try:
            pk = f'TENANT#{tenant_id}#USER#{employee_id}'
            
            # Query to get the latest version
            response = self.table.query(
                KeyConditionExpression=Key('PK').eq(pk),
                ScanIndexForward=False,  # Latest first
                Limit=1
            )
            
            if not response['Items']:
                return {
                    'success': False,
                    'error': 'Employee not found',
                    'employee': None
                }
            
            item = response['Items'][0]
            
            # Check if employee is active
            if item.get('Status') == 'DELETED':
                return {
                    'success': False,
                    'error': 'Employee has been deleted',
                    'employee': None
                }
            
            employee = Employee.from_dynamodb_item(item)
            
            return {
                'success': True,
                'employee': employee
            }
            
        except Exception as e:
            logger.error(f"Failed to get employee: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'employee': None
            }
    
    def get_employee_by_email(
        self,
        tenant_id: str,
        email: str
    ) -> Dict[str, Any]:
        """Get employee by email using scan"""
        try:
            # Use scan to find employee by email (since GSI4 doesn't project Data)
            response = self.table.scan(
                FilterExpression=Attr('TenantId').eq(tenant_id) & 
                               Attr('EntityType').eq('USER') & 
                               Attr('Data.systemInfo.email').eq(email) & 
                               Attr('Status').eq('ACTIVE')
            )
            
            if not response['Items']:
                return {
                    'success': True,
                    'employee': None
                }
            
            # Take the first match (should be unique due to email uniqueness)
            item = response['Items'][0]
            employee = Employee.from_dynamodb_item(item)
            
            return {
                'success': True,
                'employee': employee
            }
            
        except Exception as e:
            logger.error(f"Failed to get employee by email: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'employee': None
            }
    
    def update_employee(
        self,
        tenant_id: str,
        employee_id: str,
        updates: Dict[str, Any],
        updated_by: str,
        version: int = None
    ) -> Dict[str, Any]:
        """Update employee record"""
        try:
            # Get current employee
            current_result = self.get_employee_by_id(tenant_id, employee_id)
            if not current_result['success']:
                return current_result
            
            current_employee = current_result['employee']
            current_version = current_employee.version
            
            # Check version for optimistic locking
            if version and version != current_version:
                return {
                    'success': False,
                    'error': 'Employee has been modified by another user',
                    'error_code': 'VERSION_CONFLICT'
                }
            
            pk = f'TENANT#{tenant_id}#USER#{employee_id}'
            sk = f'METADATA#{datetime.utcnow().isoformat()}'
            
            # Build update expression for nested Data attributes
            update_expr = "SET UpdatedAt = :timestamp, UpdatedBy = :updated_by, Version = :version"
            expr_values = {
                ':timestamp': datetime.utcnow().isoformat(),
                ':updated_by': updated_by,
                ':version': current_version + 1
            }
            
            # Handle nested updates in Data structure
            for field, value in updates.items():
                if field in ['first_name', 'last_name', 'middle_name', 'personal_email', 'date_of_birth', 'gender', 'marital_status', 'nationality']:
                    # Personal info updates
                    update_expr += f", #data.#personalInfo.#{field} = :{field}"
                    expr_values[f":{field}"] = value
                elif field in ['job_title', 'department_id', 'location_id', 'manager_id', 'cost_center', 'salary_grade', 'work_location_type']:
                    # Job info updates
                    update_expr += f", #data.#jobInfo.#{field} = :{field}"
                    expr_values[f":{field}"] = value
                elif field in ['phone', 'status']:
                    # System info updates
                    update_expr += f", #data.#systemInfo.#{field} = :{field}"
                    expr_values[f":{field}"] = value
                elif field == 'Status':
                    # Top-level status update
                    update_expr += f", #{field} = :{field}"
                    expr_values[f":{field}"] = value
            
            # Use expression attribute names for reserved words
            expr_names = {
                '#data': 'Data',
                '#personalInfo': 'personalInfo',
                '#jobInfo': 'jobInfo',
                '#systemInfo': 'systemInfo'
            }
            
            # Add field names to expression attribute names
            for field in updates.keys():
                expr_names[f'#{field}'] = field
            
            # Update search text if name fields changed
            if any(field in updates for field in ['first_name', 'last_name', 'middle_name', 'job_title']):
                # Rebuild search text
                search_terms = [
                    updates.get('first_name', current_employee.personal_info.first_name),
                    updates.get('last_name', current_employee.personal_info.last_name),
                    updates.get('middle_name', current_employee.personal_info.middle_name) or "",
                    employee_id,
                    current_employee.system_info.email,
                    updates.get('job_title', current_employee.job_info.job_title)
                ]
                search_text = " ".join(filter(None, search_terms)).lower()
                update_expr += ", SearchText = :search_text"
                expr_values[':search_text'] = search_text
            
            # Perform update with condition check
            response = self.table.update_item(
                Key={'PK': pk, 'SK': current_employee.created_at},  # Use original SK
                UpdateExpression=update_expr,
                ExpressionAttributeValues=expr_values,
                ExpressionAttributeNames=expr_names,
                ConditionExpression=Attr('Version').eq(current_version),
                ReturnValues='ALL_NEW'
            )
            
            # Convert updated item back to Employee model
            updated_employee = Employee.from_dynamodb_item(response['Attributes'])
            
            logger.info(f"Updated employee: {employee_id} for tenant {tenant_id}")
            
            return {
                'success': True,
                'employee': updated_employee
            }
            
        except Exception as e:
            logger.error(f"Failed to update employee: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def delete_employee(
        self,
        tenant_id: str,
        employee_id: str,
        deleted_by: str,
        soft_delete: bool = True
    ) -> Dict[str, Any]:
        """Delete employee (soft delete by default)"""
        try:
            if soft_delete:
                # Soft delete - just update status
                return self.update_employee(
                    tenant_id=tenant_id,
                    employee_id=employee_id,
                    updates={'Status': 'DELETED'},
                    updated_by=deleted_by
                )
            else:
                # Hard delete - remove from DynamoDB
                result = self.get_employee_by_id(tenant_id, employee_id)
                if not result['success']:
                    return result
                
                employee = result['employee']
                pk = f'TENANT#{tenant_id}#USER#{employee_id}'
                
                # Delete all versions of the employee
                response = self.table.query(
                    KeyConditionExpression=Key('PK').eq(pk)
                )
                
                for item in response['Items']:
                    self.table.delete_item(
                        Key={'PK': item['PK'], 'SK': item['SK']}
                    )
                
                logger.info(f"Hard deleted employee: {employee_id} for tenant {tenant_id}")
                
                return {
                    'success': True,
                    'message': 'Employee permanently deleted'
                }
                
        except Exception as e:
            logger.error(f"Failed to delete employee: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def list_employees(
        self,
        tenant_id: str,
        status: str = 'ACTIVE',
        department_id: str = None,
        manager_id: str = None,
        limit: int = 50,
        last_key: str = None
    ) -> Dict[str, Any]:
        """List employees with filtering"""
        try:
            # Use tenant-entity-index for entity queries
            query_params = {
                'IndexName': 'tenant-entity-index',
                'KeyConditionExpression': Key('GSI1PK').eq(f'TENANT#{tenant_id}#ENTITY'),
                'FilterExpression': Attr('EntityType').eq('USER') & Attr('Status').eq(status),
                'Limit': limit,
                'ScanIndexForward': False  # Latest first
            }
            
            # Add additional filters
            if department_id:
                query_params['FilterExpression'] &= Attr('Data.jobInfo.department_id').eq(department_id)
            
            if manager_id:
                query_params['FilterExpression'] &= Attr('Data.jobInfo.manager_id').eq(manager_id)
            
            if last_key:
                # Implement pagination (simplified)
                query_params['ExclusiveStartKey'] = {'GSI1PK': f'TENANT#{tenant_id}#ENTITY', 'GSI1SK': last_key}
            
            response = self.table.query(**query_params)
            
            employees = []
            for item in response['Items']:
                try:
                    employee = Employee.from_dynamodb_item(item)
                    employees.append(employee)
                except Exception as e:
                    logger.warning(f"Failed to parse employee item: {str(e)}")
                    continue
            
            return {
                'success': True,
                'employees': employees,
                'count': len(employees),
                'has_more': 'LastEvaluatedKey' in response,
                'last_key': response.get('LastEvaluatedKey', {}).get('GSI1SK')
            }
            
        except Exception as e:
            logger.error(f"Failed to list employees: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'employees': [],
                'count': 0
            }
    
    def search_employees(
        self,
        tenant_id: str,
        search_text: str,
        status: str = 'ACTIVE',
        limit: int = 20
    ) -> Dict[str, Any]:
        """Search employees by name, email, or employee ID"""
        try:
            # Use searchable-directory-index for search
            search_key = search_text.lower()
            
            response = self.table.query(
                IndexName='searchable-directory-index',
                KeyConditionExpression=Key('GSI4PK').eq(f'TENANT#{tenant_id}#SEARCH') & 
                                     Key('GSI4SK').begins_with(search_key),
                FilterExpression=Attr('EntityType').eq('USER') & Attr('Status').eq(status),
                Limit=limit
            )
            
            employees = []
            for item in response['Items']:
                try:
                    employee = Employee.from_dynamodb_item(item)
                    employees.append(employee)
                except Exception as e:
                    logger.warning(f"Failed to parse employee item: {str(e)}")
                    continue
            
            return {
                'success': True,
                'employees': employees,
                'count': len(employees)
            }
            
        except Exception as e:
            logger.error(f"Failed to search employees: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'employees': [],
                'count': 0
            }
    
    def get_direct_reports(
        self,
        tenant_id: str,
        manager_id: str,
        status: str = 'ACTIVE'
    ) -> Dict[str, Any]:
        """Get direct reports for a manager"""
        try:
            # Use GSI3 for manager queries
            response = self.table.query(
                IndexName='GSI3',
                KeyConditionExpression=Key('GSI3PK').eq(f'TENANT#{tenant_id}#MANAGER#{manager_id}'),
                FilterExpression=Attr('Status').eq(status),
                ScanIndexForward=False
            )
            
            employees = []
            for item in response['Items']:
                try:
                    employee = Employee.from_dynamodb_item(item)
                    employees.append(employee)
                except Exception as e:
                    logger.warning(f"Failed to parse employee item: {str(e)}")
                    continue
            
            return {
                'success': True,
                'employees': employees,
                'count': len(employees)
            }
            
        except Exception as e:
            logger.error(f"Failed to get direct reports: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'employees': [],
                'count': 0
            }
    
    def update_employee_system_fields(
        self,
        tenant_id: str,
        employee_id: str,
        update_data: Dict[str, Any],
        updated_by: str
    ) -> Dict[str, Any]:
        """Update employee system fields"""
        try:
            # Get current employee
            current_employee = self.get_employee_by_id(tenant_id, employee_id)
            if not current_employee['success']:
                return current_employee
            
            employee = current_employee['employee']
            
            # Update system info
            for key, value in update_data.items():
                if hasattr(employee.system_info, key):
                    setattr(employee.system_info, key, value)
                else:
                    logger.warning(f"Attempted to update non-existent system field: {key}")
            
            # Save updated employee
            result = self.update_employee(tenant_id, employee_id, {'system_info': asdict(employee.system_info)}, updated_by)
            return result
            
        except Exception as e:
            logger.error(f"Failed to update employee system fields: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }