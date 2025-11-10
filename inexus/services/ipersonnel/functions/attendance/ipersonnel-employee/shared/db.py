"""
DynamoDB helper utilities for iNexus
Provides common database operations and query patterns
"""
import boto3
from boto3.dynamodb.conditions import Key, Attr
from botocore.exceptions import ClientError
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
import logging
import uuid

logger = logging.getLogger(__name__)


class DynamoDBHelper:
    """Helper class for DynamoDB operations"""
    
    def __init__(self, table_name: str):
        self.dynamodb = boto3.resource('dynamodb')
        self.table = self.dynamodb.Table(table_name)
        self.table_name = table_name
    
    def create_item(
        self,
        tenant_id: str,
        entity_type: str,
        entity_id: str,
        data: Dict[str, Any],
        created_by: str,
        sk_suffix: str = None,
        ttl: int = None,
        tags: List[str] = None,
        search_text: str = None,
        gsi_attributes: Dict[str, str] = None
    ) -> Dict[str, Any]:
        """Create a new item in DynamoDB"""
        try:
            timestamp = datetime.utcnow().isoformat()
            sk = f"METADATA#{timestamp}"
            if sk_suffix:
                sk = f"{sk_suffix}#{timestamp}"
            
            item = {
                'PK': f'TENANT#{tenant_id}#{entity_type}#{entity_id}',
                'SK': sk,
                'EntityType': entity_type,
                'TenantId': tenant_id,
                'EntityId': entity_id,
                'Status': 'ACTIVE',
                'CreatedAt': timestamp,
                'UpdatedAt': timestamp,
                'CreatedBy': created_by,
                'UpdatedBy': created_by,
                'Version': 1,
                'Data': data
            }
            
            # Add optional attributes
            if ttl:
                item['TTL'] = ttl
            if tags:
                item['Tags'] = tags
            if search_text:
                item['SearchText'] = search_text.lower()
            
            # Add GSI attributes if provided
            if gsi_attributes:
                item.update(gsi_attributes)
            
            self.table.put_item(Item=item)
            logger.info(f"Created item: {entity_type}#{entity_id}")
            
            return {
                'success': True,
                'item': item,
                'entity_id': entity_id
            }
            
        except Exception as e:
            logger.error(f"Failed to create item: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_item(
        self,
        tenant_id: str,
        entity_type: str,
        entity_id: str,
        sk: str = None
    ) -> Dict[str, Any]:
        """Get an item by primary key"""
        try:
            pk = f'TENANT#{tenant_id}#{entity_type}#{entity_id}'
            
            if sk:
                response = self.table.get_item(
                    Key={'PK': pk, 'SK': sk}
                )
            else:
                # Get the latest version (query and take first)
                response = self.table.query(
                    KeyConditionExpression=Key('PK').eq(pk),
                    ScanIndexForward=False,
                    Limit=1
                )
                
                if response['Items']:
                    return {
                        'success': True,
                        'item': response['Items'][0]
                    }
                else:
                    return {
                        'success': False,
                        'error': 'Item not found'
                    }
            
            if 'Item' in response:
                return {
                    'success': True,
                    'item': response['Item']
                }
            else:
                return {
                    'success': False,
                    'error': 'Item not found'
                }
                
        except Exception as e:
            logger.error(f"Failed to get item: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def update_item(
        self,
        tenant_id: str,
        entity_type: str,
        entity_id: str,
        updates: Dict[str, Any],
        updated_by: str,
        sk: str = None,
        version: int = None
    ) -> Dict[str, Any]:
        """Update an existing item"""
        try:
            timestamp = datetime.utcnow().isoformat()
            pk = f'TENANT#{tenant_id}#{entity_type}#{entity_id}'
            
            # Get current item if SK not provided
            if not sk:
                current = self.get_item(tenant_id, entity_type, entity_id)
                if not current['success']:
                    return current
                sk = current['item']['SK']
                if not version:
                    version = current['item'].get('Version', 1)
            
            # Build update expression
            update_expr = "SET UpdatedAt = :timestamp, UpdatedBy = :updated_by, Version = :version"
            expr_values = {
                ':timestamp': timestamp,
                ':updated_by': updated_by,
                ':version': (version or 1) + 1
            }
            
            # Add data updates
            for key, value in updates.items():
                if key.startswith('Data.'):
                    update_expr += f", {key} = :{key.replace('.', '_')}"
                    expr_values[f":{key.replace('.', '_')}"] = value
                else:
                    update_expr += f", {key} = :{key}"
                    expr_values[f":{key}"] = value
            
            # Add condition to prevent overwriting newer versions
            condition_expr = None
            if version:
                condition_expr = Attr('Version').eq(version)
            
            response = self.table.update_item(
                Key={'PK': pk, 'SK': sk},
                UpdateExpression=update_expr,
                ExpressionAttributeValues=expr_values,
                ConditionExpression=condition_expr,
                ReturnValues='ALL_NEW'
            )
            
            logger.info(f"Updated item: {entity_type}#{entity_id}")
            
            return {
                'success': True,
                'item': response['Attributes']
            }
            
        except ClientError as e:
            if e.response['Error']['Code'] == 'ConditionalCheckFailedException':
                return {
                    'success': False,
                    'error': 'Item has been modified by another process'
                }
            else:
                logger.error(f"Failed to update item: {str(e)}")
                return {
                    'success': False,
                    'error': str(e)
                }
        except Exception as e:
            logger.error(f"Failed to update item: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def delete_item(
        self,
        tenant_id: str,
        entity_type: str,
        entity_id: str,
        sk: str = None,
        soft_delete: bool = True
    ) -> Dict[str, Any]:
        """Delete an item (soft delete by default)"""
        try:
            pk = f'TENANT#{tenant_id}#{entity_type}#{entity_id}'
            
            if soft_delete:
                # Soft delete - just update status
                return self.update_item(
                    tenant_id=tenant_id,
                    entity_type=entity_type,
                    entity_id=entity_id,
                    updates={'Status': 'DELETED'},
                    updated_by='SYSTEM',
                    sk=sk
                )
            else:
                # Hard delete
                if sk:
                    self.table.delete_item(Key={'PK': pk, 'SK': sk})
                else:
                    # Delete all versions
                    response = self.table.query(
                        KeyConditionExpression=Key('PK').eq(pk)
                    )
                    
                    for item in response['Items']:
                        self.table.delete_item(
                            Key={'PK': item['PK'], 'SK': item['SK']}
                        )
                
                logger.info(f"Deleted item: {entity_type}#{entity_id}")
                
                return {
                    'success': True,
                    'message': 'Item deleted'
                }
                
        except Exception as e:
            logger.error(f"Failed to delete item: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def query_by_gsi(
        self,
        index_name: str,
        pk_value: str,
        sk_value: str = None,
        sk_condition: str = 'begins_with',
        filter_expression: str = None,
        limit: int = None,
        scan_forward: bool = True
    ) -> Dict[str, Any]:
        """Query using Global Secondary Index"""
        try:
            query_params = {
                'IndexName': index_name,
                'KeyConditionExpression': Key(f'{index_name}PK').eq(pk_value)
            }
            
            if sk_value:
                sk_key = Key(f'{index_name}SK')
                if sk_condition == 'begins_with':
                    query_params['KeyConditionExpression'] &= sk_key.begins_with(sk_value)
                elif sk_condition == 'eq':
                    query_params['KeyConditionExpression'] &= sk_key.eq(sk_value)
                elif sk_condition == 'between':
                    if isinstance(sk_value, (list, tuple)) and len(sk_value) == 2:
                        query_params['KeyConditionExpression'] &= sk_key.between(sk_value[0], sk_value[1])
            
            if filter_expression:
                query_params['FilterExpression'] = filter_expression
            
            if limit:
                query_params['Limit'] = limit
                
            query_params['ScanIndexForward'] = scan_forward
            
            response = self.table.query(**query_params)
            
            return {
                'success': True,
                'items': response['Items'],
                'count': len(response['Items']),
                'has_more': 'LastEvaluatedKey' in response,
                'last_key': response.get('LastEvaluatedKey')
            }
            
        except Exception as e:
            logger.error(f"Failed to query GSI: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'items': [],
                'count': 0
            }
    
    def batch_get_items(
        self,
        keys: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """Get multiple items in a single request"""
        try:
            response = self.dynamodb.batch_get_item(
                RequestItems={
                    self.table_name: {
                        'Keys': keys
                    }
                }
            )
            
            items = response['Responses'].get(self.table_name, [])
            
            return {
                'success': True,
                'items': items,
                'count': len(items)
            }
            
        except Exception as e:
            logger.error(f"Failed to batch get items: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'items': [],
                'count': 0
            }
    
    def search_items(
        self,
        tenant_id: str,
        entity_type: str = None,
        search_text: str = None,
        status: str = 'ACTIVE',
        limit: int = 50
    ) -> Dict[str, Any]:
        """Search items by text and filters"""
        try:
            # Use scan with filters (for simple searches)
            scan_params = {
                'FilterExpression': Attr('TenantId').eq(tenant_id)
            }
            
            if entity_type:
                scan_params['FilterExpression'] &= Attr('EntityType').eq(entity_type)
            
            if status:
                scan_params['FilterExpression'] &= Attr('Status').eq(status)
            
            if search_text:
                scan_params['FilterExpression'] &= Attr('SearchText').contains(search_text.lower())
            
            if limit:
                scan_params['Limit'] = limit
            
            response = self.table.scan(**scan_params)
            
            return {
                'success': True,
                'items': response['Items'],
                'count': len(response['Items']),
                'has_more': 'LastEvaluatedKey' in response
            }
            
        except Exception as e:
            logger.error(f"Failed to search items: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'items': [],
                'count': 0
            }