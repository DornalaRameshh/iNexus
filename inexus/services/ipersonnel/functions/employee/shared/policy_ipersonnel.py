"""
iPersonnel Policy Engine
Implements sophisticated role-based access control using the policy system
"""
import boto3
import json
from datetime import datetime
from typing import Dict, Any, List, Optional, Union
import logging
from boto3.dynamodb.conditions import Key

logger = logging.getLogger(__name__)


class iPersonnelPolicyEngine:
    """Policy engine for iPersonnel module permissions"""
    
    def __init__(self):
        import os
        self.dynamodb = boto3.resource('dynamodb')
        # Support both DYNAMODB_TABLE_NAME and DYNAMODB_TABLE for backward compatibility
        master_table_name = os.environ.get('DYNAMODB_TABLE_NAME') or os.environ.get('DYNAMODB_TABLE', 'iPersonnel_MasterData')
        master_table_name = master_table_name.strip()  # Remove any leading/trailing whitespace
        self.roles_table = self.dynamodb.Table(os.environ.get('DYNAMODB_ROLES_TABLE_NAME', 'iPersonnel_Roles').strip())
        self.role_assignments_table = self.dynamodb.Table(os.environ.get('DYNAMODB_ROLE_ASSIGNMENTS_TABLE_NAME', 'iPersonnel_RoleAssignments').strip())
        self.master_data_table = self.dynamodb.Table(master_table_name)
    
    def check_permission(
        self,
        user_id: str,
        tenant_id: str,
        module: str,
        action: str,
        resource_type: str = None,
        resource_id: str = None,
        context: Dict[str, Any] = None
    ) -> bool:
        """
        Check if user has permission to perform action on resource
        
        Args:
            user_id: UUID of the user
            tenant_id: Tenant identifier
            module: Module name (MasterData, Attendance, Leave, etc.)
            action: Action to perform (view, create, update, delete, etc.)
            resource_type: Type of resource (USER, EMPLOYEE, etc.)
            resource_id: Specific resource ID
            context: Additional context for permission evaluation
        
        Returns:
            bool: True if permission granted, False otherwise
        """
        try:
            # Get user's roles
            user_roles = self._get_user_roles(user_id, tenant_id)
            if not user_roles:
                logger.warning(f"No roles found for user {user_id}")
                return False
            
            # Check each role for permission
            for role in user_roles:
                if self._check_role_permission(
                    role=role,
                    module=module,
                    action=action,
                    user_id=user_id,
                    resource_type=resource_type,
                    resource_id=resource_id,
                    context=context or {}
                ):
                    return True
            
            return False
            
        except Exception as e:
            logger.error(f"Permission check failed: {str(e)}")
            return False
    
    def _get_user_roles(self, user_id: str, tenant_id: str) -> List[Dict[str, Any]]:
        """Get all roles assigned to a user"""
        try:
            # 1) get everything for this user
            resp = self.role_assignments_table.query(
                KeyConditionExpression=Key("userID").eq(user_id)
            )
        except Exception as e:
            logger.error(f"Failed to query roles for user {user_id}: {e}")
            return []

        roles = []
        for item in resp.get("Items", []):
            # table has both TenantId and tid — pick the one you standardize on
            item_tenant = item.get("TenantId") or item.get("tid")
            if item_tenant != tenant_id:
                continue

            if not item.get("IsActive", True):
                continue

            role_rid = item.get("RoleRID")
            role_name = item.get("RoleName", "Unknown")

            if role_rid:
                role = self._get_role_by_id(role_rid, tenant_id)
                if role:
                    roles.append(role)
                else:
                    roles.append({
                        "rid": role_rid,
                        "role": role_name,
                        "Policies": '{"Employee": {"allow": {"view": ["all"], "create": ["all"], "update": ["all"], "delete": ["all"]}}, "Users": {"allow": {"view": ["all"], "manage": ["all"], "reset_password": ["all"]}}}'
                    })

        return roles
    
    def _get_role_by_id(self, role_id: str, tenant_id: str) -> Optional[Dict[str, Any]]:
        """Get role details by role ID"""
        try:
            # Try tenant-roles-index GSI lookup (GSI2PK = tenant, GSI2SK = role)
            try:
                response = self.roles_table.query(
                    IndexName='tenant-roles-index',
                    KeyConditionExpression='GSI2PK = :tenant AND GSI2SK = :role',
                    ExpressionAttributeValues={
                        ':tenant': tenant_id,
                        ':role': role_id
                    }
                )

                if response['Items']:
                    return response['Items'][0]
            except Exception as gsi_error:
                logger.warning(f"tenant-roles-index lookup failed: {str(gsi_error)}")

            # Try role-name-index GSI lookup (role name + rid)
            try:
                response = self.roles_table.query(
                    IndexName='role-name-index',
                    KeyConditionExpression='#role_name = :role_name AND rid = :rid',
                    ExpressionAttributeNames={
                        '#role_name': 'role'
                    },
                    ExpressionAttributeValues={
                        ':role_name': f'{tenant_id}#ROLE#{role_id}',  # Try tenant#ROLE#role_id format
                        ':rid': role_id
                    }
                )

                if response['Items']:
                    return response['Items'][0]
            except Exception as gsi_error:
                logger.warning(f"role-name-index lookup failed: {str(gsi_error)}")

            # Fallback: try to find by scanning for the role
            # This is inefficient but works as a last resort
            try:
                response = self.roles_table.scan(
                    FilterExpression='rid = :rid',
                    ExpressionAttributeValues={
                        ':rid': role_id
                    },
                    Limit=1
                )

                if response['Items']:
                    return response['Items'][0]
            except Exception as scan_error:
                logger.warning(f"Scan lookup failed: {str(scan_error)}")

            # If still not found, try old format lookup for known role types
            role_types = ['SYSTEM_ADMIN', 'MANAGER', 'EMPLOYEE']
            for role_type in role_types:
                if role_id.upper() == role_type or role_id == role_type.lower():
                    try:
                        response = self.roles_table.get_item(
                            Key={
                                'rid': role_id,
                                'SK': f'METADATA#{datetime.utcnow().date()}'
                            }
                        )
                        if 'Item' in response:
                            return response['Item']
                    except:
                        continue

            logger.warning(f"Role {role_id} not found for tenant {tenant_id}")
            return None

        except Exception as e:
            logger.error(f"Failed to get role {role_id}: {str(e)}")
            return None
    
    def _check_role_permission(
        self,
        role: Dict[str, Any],
        module: str,
        action: str,
        user_id: str,
        resource_type: str = None,
        resource_id: str = None,
        context: Dict[str, Any] = None
    ) -> bool:
        """Check if a specific role grants permission for the action"""
        try:
            # Parse policies
            policies_str = role.get('Policies', '{}')
            if isinstance(policies_str, str):
                policies = json.loads(policies_str)
            else:
                policies = policies_str
            
            module_policy = policies.get(module, {})
            if not module_policy:
                return False
            
            # Check deny rules first (deny overrides allow)
            if self._is_denied(module_policy, action, user_id, resource_id, context):
                return False
            
            # Check allow rules
            return self._is_allowed(module_policy, action, user_id, resource_id, context)
            
        except Exception as e:
            logger.error(f"Failed to check role permission: {str(e)}")
            return False
    
    def _is_denied(
        self,
        module_policy: Dict[str, Any],
        action: str,
        user_id: str,
        resource_id: str = None,
        context: Dict[str, Any] = None
    ) -> bool:
        """Check if action is explicitly denied"""
        deny_rules = module_policy.get('deny', {})
        
        # Check if action is denied for all
        if action in deny_rules and 'all' in deny_rules[action]:
            return True
        
        # Check denied IDs
        denied_ids = module_policy.get('DeniedIds', {}).get(action, [])
        if resource_id and resource_id in denied_ids:
            return True
        
        # Check denied creators
        denied_creators = module_policy.get('DeniedCreators', {}).get(action, [])
        if context and context.get('created_by') in denied_creators:
            return True
        
        return False
    
    def _is_allowed(
        self,
        module_policy: Dict[str, Any],
        action: str,
        user_id: str,
        resource_id: str = None,
        context: Dict[str, Any] = None
    ) -> bool:
        """Check if action is allowed"""
        allow_rules = module_policy.get('allow', {})
        
        if action not in allow_rules:
            return False
        
        scopes = allow_rules[action]
        
        # Check each scope
        for scope in scopes:
            if scope == 'all':
                return True
            elif scope == 'self':
                # User can only access their own resources
                if resource_id == user_id:
                    return True
                # For employee resources, check if it's the user's employee record
                if context and context.get('employee_id') == user_id:
                    return True
            elif scope == 'selected':
                # Check selected IDs
                selected_ids = module_policy.get('SelectedIds', {}).get(action, [])
                if resource_id in selected_ids:
                    return True
            elif scope == 'selected_by_creator':
                # Check if user created the resource or if creator is in selected creators
                selected_creators = module_policy.get('SelectedCreators', {}).get(action, [])
                if context:
                    created_by = context.get('created_by')
                    if created_by == user_id or created_by in selected_creators:
                        return True
        
        return False
    
    def get_user_permissions(
        self,
        user_id: str,
        tenant_id: str,
        module: str = None
    ) -> Dict[str, Any]:
        """Get all permissions for a user"""
        try:
            user_roles = self._get_user_roles(user_id, tenant_id)
            permissions = {}
            
            for role in user_roles:
                policies_str = role.get('Policies', '{}')
                if isinstance(policies_str, str):
                    role_policies = json.loads(policies_str)
                else:
                    role_policies = policies_str
                
                # Merge permissions (allow rules from all roles)
                for mod, policy in role_policies.items():
                    if module and mod != module:
                        continue
                    
                    if mod not in permissions:
                        permissions[mod] = {'allow': {}, 'deny': {}}
                    
                    # Merge allow rules
                    for action, scopes in policy.get('allow', {}).items():
                        if action not in permissions[mod]['allow']:
                            permissions[mod]['allow'][action] = []
                        permissions[mod]['allow'][action].extend(scopes)
                    
                    # Merge deny rules (accumulative)
                    for action, scopes in policy.get('deny', {}).items():
                        if action not in permissions[mod]['deny']:
                            permissions[mod]['deny'][action] = []
                        permissions[mod]['deny'][action].extend(scopes)
            
            # Remove duplicates
            for mod in permissions:
                for action in permissions[mod]['allow']:
                    permissions[mod]['allow'][action] = list(set(permissions[mod]['allow'][action]))
                for action in permissions[mod]['deny']:
                    permissions[mod]['deny'][action] = list(set(permissions[mod]['deny'][action]))
            
            return {
                'success': True,
                'permissions': permissions,
                'roles': [role['role'] for role in user_roles]
            }
            
        except Exception as e:
            logger.error(f"Failed to get user permissions: {str(e)}")
            return {
                'success': False,
                'error': str(e),
                'permissions': {}
            }
    
    def assign_system_admin_role(self, user_id: str, tenant_id: str = "T001") -> bool:
        """Assign the System Administrator role to a user"""
        try:
            # Find the System Administrator role dynamically
            admin_role = self._find_system_admin_role(tenant_id)
            if not admin_role:
                logger.error(f"System Administrator role not found for tenant {tenant_id}")
                return False

            system_admin_role_rid = admin_role.get('rid')
            system_admin_role_name = admin_role.get('role', 'System Administrator')

            # Check if assignment already exists
            existing = self.role_assignments_table.query(
                KeyConditionExpression=Key("userID").eq(user_id)
            )

            for item in existing.get("Items", []):
                if (item.get("RoleRID") == system_admin_role_rid and
                    (item.get("TenantId") == tenant_id or item.get("tid") == tenant_id) and
                    item.get("IsActive", True)):
                    logger.info(f"User {user_id} already has System Administrator role")
                    return True

            # Create the assignment
            from datetime import datetime
            timestamp = datetime.utcnow().isoformat()
            assignment_id = f"RA_{int(datetime.utcnow().timestamp())}"

            item = {
                'userID': user_id,
                'RoleRID': system_admin_role_rid,
                'RoleName': system_admin_role_name,
                'TenantId': tenant_id,
                'tid': tenant_id,
                'IsActive': True,
                'AssignedAt': timestamp,
                'AssignedBy': 'SYSTEM',
                'EntityType': 'ROLE_ASSIGNMENT',
                'EntityId': assignment_id,
                'Status': 'ACTIVE'
            }

            self.role_assignments_table.put_item(Item=item)
            logger.info(f"Assigned System Administrator role to user {user_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to assign System Administrator role: {str(e)}")
            return False

    def _find_system_admin_role(self, tenant_id: str) -> Optional[Dict[str, Any]]:
        """Find the System Administrator role for a tenant"""
        try:
            # Try to find by EntityId = SYSTEM_ADMIN
            try:
                response = self.roles_table.query(
                    IndexName='tenant-roles-index',
                    KeyConditionExpression='GSI2PK = :tenant',
                    FilterExpression='EntityId = :entity_id',
                    ExpressionAttributeValues={
                        ':tenant': tenant_id,
                        ':entity_id': 'SYSTEM_ADMIN'
                    }
                )

                if response['Items']:
                    return response['Items'][0]
            except Exception as e:
                logger.warning(f"Failed to find admin role by EntityId: {str(e)}")

            # Try to find by role name
            try:
                response = self.roles_table.query(
                    IndexName='role-name-index',
                    KeyConditionExpression='#role_name = :role_name',
                    FilterExpression='tid = :tid',
                    ExpressionAttributeNames={
                        '#role_name': 'role'
                    },
                    ExpressionAttributeValues={
                        ':role_name': 'System Administrator',
                        ':tid': tenant_id
                    }
                )

                if response['Items']:
                    return response['Items'][0]
            except Exception as e:
                logger.warning(f"Failed to find admin role by name: {str(e)}")

            # Fallback: scan for the role
            try:
                response = self.roles_table.scan(
                    FilterExpression='EntityId = :entity_id AND tid = :tid',
                    ExpressionAttributeValues={
                        ':entity_id': 'SYSTEM_ADMIN',
                        ':tid': tenant_id
                    },
                    Limit=1
                )

                if response['Items']:
                    return response['Items'][0]
            except Exception as e:
                logger.warning(f"Failed to scan for admin role: {str(e)}")

            logger.warning(f"System Administrator role not found for tenant {tenant_id}")
            return None

        except Exception as e:
            logger.error(f"Error finding System Administrator role: {str(e)}")
            return None