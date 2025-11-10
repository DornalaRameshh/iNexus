"""
Audit logging service for iNexus
Logs all user actions to DynamoDB for compliance and security
"""
import boto3
import json
from datetime import datetime
from typing import Dict, Any, Optional
import logging
import uuid

logger = logging.getLogger(__name__)


class AuditLogger:
    """Handles audit logging to DynamoDB"""
    
    def __init__(self):
        self.dynamodb = boto3.resource('dynamodb')
        self.table = self.dynamodb.Table('iPersonnel_AuditLog')
    
    def log_action(
        self,
        user_id: str,
        tenant_id: str,
        action: str,
        resource_type: str = None,
        resource_id: str = None,
        details: Dict[str, Any] = None,
        status: str = 'SUCCESS'
    ) -> bool:
        """Log an action to the audit table"""
        try:
            timestamp = datetime.utcnow().isoformat()
            audit_id = str(uuid.uuid4())
            
            item = {
                'PK': f'TENANT#{tenant_id}#AUDIT#{timestamp[:7]}',  # YYYY-MM for partitioning
                'SK': f'LOG#{timestamp}#{audit_id}',
                'EntityType': 'AUDIT_LOG',
                'TenantId': tenant_id,
                'EntityId': audit_id,
                'Status': 'ACTIVE',
                'CreatedAt': timestamp,
                'UpdatedAt': timestamp,
                'CreatedBy': user_id,
                'UpdatedBy': user_id,
                'Version': 1,
                'Data': {
                    'userId': user_id,
                    'action': action,
                    'resourceType': resource_type,
                    'resourceId': resource_id,
                    'status': status,
                    'details': details or {},
                    'timestamp': timestamp
                },
                'SearchText': f'{user_id} {action} {resource_type} {status}'.lower(),
                'Tags': [action, status, resource_type] if resource_type else [action, status]
            }
            
            # Add GSI attributes for querying
            item['GSI1PK'] = f'TENANT#{tenant_id}#USER#{user_id}'
            item['GSI1SK'] = f'ACTION#{action}#{timestamp}'
            item['GSI2PK'] = f'TENANT#{tenant_id}#RESOURCE#{resource_type}' if resource_type else f'TENANT#{tenant_id}#ACTION#{action}'
            item['GSI2SK'] = f'{timestamp}#{user_id}'
            
            self.table.put_item(Item=item)
            logger.info(f"Audit log created: {audit_id} for user {user_id} action {action}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create audit log: {str(e)}")
            return False
    
    def get_user_activity(
        self,
        tenant_id: str,
        user_id: str,
        limit: int = 50,
        start_date: str = None
    ) -> Dict[str, Any]:
        """Get activity logs for a specific user"""
        try:
            query_params = {
                'IndexName': 'GSI1',
                'KeyConditionExpression': 'GSI1PK = :pk',
                'ExpressionAttributeValues': {
                    ':pk': f'TENANT#{tenant_id}#USER#{user_id}'
                },
                'Limit': limit,
                'ScanIndexForward': False  # Most recent first
            }
            
            if start_date:
                query_params['KeyConditionExpression'] += ' AND GSI1SK >= :start_date'
                query_params['ExpressionAttributeValues'][':start_date'] = f'ACTION#{start_date}'
            
            response = self.table.query(**query_params)
            
            return {
                'success': True,
                'data': response['Items'],
                'count': len(response['Items']),
                'has_more': 'LastEvaluatedKey' in response
            }
            
        except Exception as e:
            logger.error(f"Failed to get user activity: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'data': [],
                'count': 0
            }
    
    def get_resource_activity(
        self,
        tenant_id: str,
        resource_type: str,
        resource_id: str = None,
        limit: int = 50
    ) -> Dict[str, Any]:
        """Get activity logs for a specific resource"""
        try:
            if resource_id:
                # Filter by specific resource
                query_params = {
                    'FilterExpression': 'Data.resourceId = :resource_id',
                    'ExpressionAttributeValues': {
                        ':resource_id': resource_id
                    }
                }
            else:
                query_params = {}
            
            query_params.update({
                'IndexName': 'GSI2',
                'KeyConditionExpression': 'GSI2PK = :pk',
                'ExpressionAttributeValues': {
                    **query_params.get('ExpressionAttributeValues', {}),
                    ':pk': f'TENANT#{tenant_id}#RESOURCE#{resource_type}'
                },
                'Limit': limit,
                'ScanIndexForward': False
            })
            
            response = self.table.query(**query_params)
            
            return {
                'success': True,
                'data': response['Items'],
                'count': len(response['Items']),
                'has_more': 'LastEvaluatedKey' in response
            }
            
        except Exception as e:
            logger.error(f"Failed to get resource activity: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'data': [],
                'count': 0
            }