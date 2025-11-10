"""
Shared middleware for iNexus applications
Provides authentication, authorization, audit logging, and response handling
"""
import json
import jwt
import boto3
from datetime import datetime
from functools import wraps
from typing import Dict, Any, Callable, Optional, List
import logging

from .audit import AuditLogger
from shared.policy_ipersonnel import iPersonnelPolicyEngine

logger = logging.getLogger(__name__)


class APIResponse:
    """Standard API response format"""
    
    @staticmethod
    def success(data: Any = None, message: str = "Success", status_code: int = 200) -> Dict[str, Any]:
        return {
            'statusCode': status_code,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
                'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
            },
            'body': json.dumps({
                'success': True,
                'message': message,
                'data': data,
                'timestamp': datetime.utcnow().isoformat()
            })
        }
    
    @staticmethod
    def error(message: str, status_code: int = 400, error_code: str = None) -> Dict[str, Any]:
        return {
            'statusCode': status_code,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*',
                'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
                'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
            },
            'body': json.dumps({
                'success': False,
                'message': message,
                'error_code': error_code,
                'timestamp': datetime.utcnow().isoformat()
            })
        }


def with_auth(func: Callable) -> Callable:
    """Authentication decorator - validates JWT token"""
    @wraps(func)
    def wrapper(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
        try:
            # Extract token from Authorization header
            headers = event.get('headers', {})
            auth_header = headers.get('Authorization') or headers.get('authorization')
            
            if not auth_header:
                return APIResponse.error("Missing Authorization header", 401, "MISSING_AUTH")
            
            if not auth_header.startswith('Bearer '):
                return APIResponse.error("Invalid Authorization header format", 401, "INVALID_AUTH_FORMAT")
            
            token = auth_header.split(' ')[1]
            
            # Decode JWT token (simplified - in production use proper validation)
            try:
                payload = jwt.decode(token, options={"verify_signature": False})
                event['user'] = payload
                # Extract tenant_id from headers first, then JWT, then default
                tenant_header = headers.get('tenant_id') or headers.get('Tenant-ID') or headers.get('tenant-id')
                event['tenant_id'] = tenant_header or payload.get('tenant_id', 'T001')
                # Use cognito:username as user_id for role lookups
                event['user_id'] = payload.get('cognito:username') or payload.get('sub') or payload.get('user_id')

            except jwt.InvalidTokenError as e:
                return APIResponse.error(f"Invalid token: {str(e)}", 401, "INVALID_TOKEN")
            
            return func(event, context)
            
        except Exception as e:
            logger.error(f"Authentication error: {str(e)}")
            return APIResponse.error("Authentication failed", 401, "AUTH_ERROR")
    
    return wrapper


def with_policy(module: str, action: str, resource_type: str = None) -> Callable:
    """Authorization decorator - validates permissions using policy engine"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
            try:
                user_id = event.get('user_id')
                tenant_id = event.get('tenant_id')
                
                if not user_id or not tenant_id:
                    return APIResponse.error("Missing user or tenant information", 403, "MISSING_USER_INFO")
                
                # Get resource ID from path parameters if available
                resource_id = None
                path_params = event.get('pathParameters') or {}
                if 'employeeId' in path_params:
                    resource_id = path_params['employeeId']
                elif 'id' in path_params:
                    resource_id = path_params['id']
                
                # Check permissions using iPersonnel policy engine
                policy_engine = iPersonnelPolicyEngine()
                has_permission = policy_engine.check_permission(
                    user_id=user_id,
                    tenant_id=tenant_id,
                    module=module,
                    action=action,
                    resource_id=resource_id
                )
                
                if not has_permission:
                    return APIResponse.error(
                        f"Access denied for {action} on {module}",
                        403,
                        "ACCESS_DENIED"
                    )
                
                # Store permission context for use in function
                event['permission_context'] = {
                    'module': module,
                    'action': action,
                    'resource_type': resource_type,
                    'resource_id': resource_id
                }
                
                return func(event, context)
                
            except Exception as e:
                import traceback
                logger.error(f"Authorization error: {str(e)}")
                logger.error(f"Traceback: {traceback.format_exc()}")
                return APIResponse.error("Authorization failed", 403, "AUTHZ_ERROR")
        
        return wrapper
    return decorator


def with_audit(action: str, resource_type: str = None) -> Callable:
    """Audit logging decorator"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
            audit_logger = AuditLogger()
            start_time = datetime.utcnow()
            
            try:
                # Log the start of the action
                audit_logger.log_action(
                    user_id=event.get('user_id'),
                    tenant_id=event.get('tenant_id'),
                    action=action,
                    resource_type=resource_type,
                    resource_id=(event.get('pathParameters') or {}).get('id'),
                    details={
                        'method': event.get('httpMethod'),
                        'path': event.get('path'),
                        'user_agent': event.get('headers', {}).get('User-Agent'),
                        'ip_address': event.get('requestContext', {}).get('identity', {}).get('sourceIp')
                    },
                    status='STARTED'
                )
                
                # Execute the function
                result = func(event, context)
                
                # Log successful completion
                audit_logger.log_action(
                    user_id=event.get('user_id'),
                    tenant_id=event.get('tenant_id'),
                    action=action,
                    resource_type=resource_type,
                    resource_id=(event.get('pathParameters') or {}).get('id'),
                    details={
                        'duration_ms': (datetime.utcnow() - start_time).total_seconds() * 1000,
                        'status_code': result.get('statusCode')
                    },
                    status='SUCCESS'
                )
                
                return result
                
            except Exception as e:
                # Log failure
                audit_logger.log_action(
                    user_id=event.get('user_id'),
                    tenant_id=event.get('tenant_id'),
                    action=action,
                    resource_type=resource_type,
                    resource_id=(event.get('pathParameters') or {}).get('id'),
                    details={
                        'duration_ms': (datetime.utcnow() - start_time).total_seconds() * 1000,
                        'error': str(e)
                    },
                    status='FAILED'
                )
                raise
        
        return wrapper
    return decorator


def validate_json_body(required_fields: List[str] = None) -> Callable:
    """Validates JSON body and required fields"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
            try:
                body = event.get('body')
                if not body:
                    return APIResponse.error("Missing request body", 400, "MISSING_BODY")
                
                try:
                    if isinstance(body, str):
                        event['json_body'] = json.loads(body)
                    else:
                        event['json_body'] = body
                except json.JSONDecodeError:
                    return APIResponse.error("Invalid JSON format", 400, "INVALID_JSON")
                
                # Check required fields
                if required_fields:
                    missing_fields = []
                    for field in required_fields:
                        if field not in event['json_body']:
                            missing_fields.append(field)
                    
                    if missing_fields:
                        return APIResponse.error(
                            f"Missing required fields: {', '.join(missing_fields)}",
                            400,
                            "MISSING_FIELDS"
                        )
                
                return func(event, context)
                
            except Exception as e:
                logger.error(f"Body validation error: {str(e)}")
                return APIResponse.error("Request validation failed", 400, "VALIDATION_ERROR")
        
        return wrapper
    return decorator


def handle_cors(func: Callable) -> Callable:
    """Handle CORS preflight requests"""
    @wraps(func)
    def wrapper(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
        # Handle OPTIONS request for CORS
        if event.get('httpMethod') == 'OPTIONS':
            return {
                'statusCode': 200,
                'headers': {
                    'Access-Control-Allow-Origin': '*',
                    'Access-Control-Allow-Headers': 'Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token',
                    'Access-Control-Allow-Methods': 'GET,POST,PUT,DELETE,OPTIONS'
                },
                'body': ''
            }
        
        return func(event, context)
    
    return wrapper
