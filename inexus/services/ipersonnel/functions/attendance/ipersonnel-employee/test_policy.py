#!/usr/bin/env python3
"""
Test the policy engine to debug permission checking
"""
import sys
import os

# Add the current directory to Python path for imports
current_dir = os.path.dirname(__file__)
sys.path.insert(0, os.path.join(current_dir, 'shared'))

from shared.policy_ipersonnel import iPersonnelPolicyEngine
import json

def test_policy_engine():
    """Test the policy engine for the system admin user"""
    
    user_id = "6ad01552-e7bb-4f40-8e11-1f67f4399457"
    tenant_id = "T001"
    
    policy_engine = iPersonnelPolicyEngine()
    
    print(f"Testing policy engine for user: {user_id}")
    print(f"Tenant: {tenant_id}")
    print("=" * 50)
    
    # Test getting user roles
    print("1. Getting user roles...")
    user_roles = policy_engine._get_user_roles(user_id, tenant_id)
    print(f"Found {len(user_roles)} roles:")
    for i, role in enumerate(user_roles):
        print(f"  Role {i+1}: {role.get('role', 'Unknown')} (ID: {role.get('rid', 'N/A')})")
        policies = role.get('Policies', 'None')
        if isinstance(policies, str):
            print(f"    Policies: {policies[:100]}...")
        else:
            print(f"    Policies: {str(policies)[:100]}...")
    
    print("\n2. Testing specific permissions...")
    
    # Test Employee view permission
    has_employee_view = policy_engine.check_permission(
        user_id=user_id,
        tenant_id=tenant_id,
        module="Employee",
        action="view"
    )
    print(f"Employee view permission: {has_employee_view}")
    
    # Test Users view permission
    has_users_view = policy_engine.check_permission(
        user_id=user_id,
        tenant_id=tenant_id,
        module="Users",
        action="view"
    )
    print(f"Users view permission: {has_users_view}")
    
    # Test old MasterData read permission (should fail)
    has_masterdata_read = policy_engine.check_permission(
        user_id=user_id,
        tenant_id=tenant_id,
        module="MasterData",
        action="read"
    )
    print(f"MasterData read permission: {has_masterdata_read}")
    
    print("\n3. Getting all user permissions...")
    permissions = policy_engine.get_user_permissions(user_id, tenant_id)
    print(f"Success: {permissions.get('success')}")
    print(f"Available modules: {list(permissions.get('permissions', {}).keys())}")
    
    # Show Employee module permissions if available
    if 'Employee' in permissions.get('permissions', {}):
        employee_perms = permissions['permissions']['Employee']
        print(f"Employee module permissions:")
        print(f"  Allow: {employee_perms.get('allow', {})}")
        print(f"  Deny: {employee_perms.get('deny', {})}")

if __name__ == "__main__":
    test_policy_engine()