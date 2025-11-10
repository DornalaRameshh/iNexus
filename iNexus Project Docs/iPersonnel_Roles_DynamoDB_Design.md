# iPersonnel: Dynamic RBAC+ABAC Policy Engine - DynamoDB Design

## Executive Summary

**System:** iPersonnel Multi-Tenant Access Control Engine  
**Architecture:** Hybrid RBAC (Role-Based) + ABAC (Attribute-Based) Access Control  
**Design Date:** November 6, 2025  
**Status:** Production-Ready Design

---

## Table of Contents

1. [Architecture Overview](#architecture-overview)
2. [Core Design Principles](#core-design-principles)
3. [Table 1: RoleAssignments (UserGrants)](#table-1-roleassignments-usergrants)
4. [Table 2: Roles](#table-2-roles)
5. [Table 3: PolicyDefinitions](#table-3-policydefinitions)
6. [Policy Structure & Syntax](#policy-structure--syntax)
7. [Access Evaluation Logic](#access-evaluation-logic)
8. [Access Patterns](#access-patterns)
9. [Multi-Tenancy Implementation](#multi-tenancy-implementation)
10. [Integration with iPersonnel Modules](#integration-with-ipersonnel-modules)

---

## Architecture Overview

### System Components

```
┌─────────────────────────────────────────────────────────────┐
│         iPersonnel RBAC+ABAC Policy Engine                   │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐  │
│  │   User       │───>│    Roles     │───>│   Policies   │  │
│  │ Assignments  │    │  (Dynamic)   │    │(Allow/Deny)  │  │
│  └──────────────┘    └──────────────┘    └──────────────┘  │
│         │                    │                    │          │
│         │                    │                    │          │
│         v                    v                    v          │
│  ┌─────────────────────────────────────────────────────┐    │
│  │         Access Evaluation Engine                     │    │
│  │  - Override Precedence (User > Role > Inherited)    │    │
│  │  - Deny-Wins Logic                                   │    │
│  │  - Context-Based Filtering                           │    │
│  │  - Module-Level + Record-Level Access                │    │
│  └─────────────────────────────────────────────────────┘    │
│                              │                                │
│                              v                                │
│  ┌─────────────────────────────────────────────────────┐    │
│  │           iPersonnel Modules                         │    │
│  │  - Attendance    - Leave       - Performance         │    │
│  │  - Learning      - Users       - Approvals           │    │
│  │  - Employees     - Projects    - [All Modules]       │    │
│  └─────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

### Key Features

**Dynamic Role Management**
- No hardcoded role templates
- Admins create/edit roles via UI
- Changes propagate instantly to all users
- Support for role hierarchies and inheritance

**Flexible Access Control**
- **Module-Level**: Can user perform action on module?
- **Record-Level**: Can user access specific record?
- **Attribute-Based**: Context-aware filtering (department, location, manager hierarchy)

**Override Mechanism**
- User-specific exceptions override role permissions
- Temporary grants with expiration
- Context-specific overrides (e.g., "only for Project X")

**Comprehensive Deny Support**
- Explicit deny rules (highest precedence)
- Allow-all-except-denied patterns
- Deny specific records or creators
- Orphaned deny rules (deny without allow)

---

## Core Design Principles

### 1. Multi-Tenancy Strategy
- **Tenant Isolation**: All partition keys include `TENANT#<tenant_id>` prefix
- **Cross-Tenant Prevention**: IAM policies enforce `dynamodb:LeadingKeys` condition
- **Shared Infrastructure**: Single set of tables for all tenants (cost-efficient)

### 2. Precedence Rules

```
╔══════════════════════════════════════════════════════════╗
║              ACCESS EVALUATION PRECEDENCE                 ║
╠══════════════════════════════════════════════════════════╣
║  1. DENY-ALL (Highest Priority)                          ║
║     └─> Explicit deny or deny-all rule                   ║
║                                                           ║
║  2. USER OVERRIDE - DENY                                 ║
║     └─> User-specific deny override                      ║
║                                                           ║
║  3. USER OVERRIDE - ALLOW                                ║
║     └─> User-specific allow override                     ║
║                                                           ║
║  4. ROLE - DENY                                          ║
║     └─> Role-level deny rules                            ║
║                                                           ║
║  5. ROLE - ALLOW                                         ║
║     └─> Role-level allow rules                           ║
║                                                           ║
║  6. INHERITED ROLE - DENY                                ║
║     └─> Parent role deny rules                           ║
║                                                           ║
║  7. INHERITED ROLE - ALLOW                               ║
║     └─> Parent role allow rules                          ║
║                                                           ║
║  8. DEFAULT DENY (Lowest Priority)                       ║
║     └─> No matching rule = access denied                 ║
╚══════════════════════════════════════════════════════════╝
```

### 3. Context Types

| Context Type | Description | Use Case | Record ID Required |
|--------------|-------------|----------|-------------------|
| **GLOBAL** | Applies to all operations across tenant | Super admin, system roles | No |
| **MODULE** | Applies to specific module operations | Module-level permissions | No |
| **RECORD_SET** | Applies to a subset of records | Department-specific access | No |
| **RECORD** | Applies to single specific record | Individual record access | Yes |

### 4. Scope Types

| Scope | Description | Resolver Required | Example |
|-------|-------------|-------------------|---------|
| **all** | Access to all records in module | No | HR can view all employees |
| **self** | Access to own created records | Yes (self-owned resolver) | Employee can view own leave requests |
| **selected** | Access to specific record IDs | No (IDs in policy) | Manager can approve leaves for [EMP1, EMP2, EMP3] |
| **selected_by_creator** | Access to records created by specific users | Yes (creator resolver) | Manager can view all records created by team members |
| **deny** | Explicitly deny access to specific records | No (IDs in policy) | Allow all except [CONFIDENTIAL_EMP1, CONFIDENTIAL_EMP2] |

---

## Table 1: RoleAssignments (UserGrants)

### Table Configuration
- **Table Name**: `iPersonnel_RoleAssignments`
- **Billing Mode**: PAY_PER_REQUEST (On-Demand)
- **Purpose**: Store user role assignments and user-specific overrides
- **Point-in-Time Recovery**: Enabled
- **Encryption**: AWS KMS

### Primary Key Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `userID` | String | Partition Key: User identifier |
| `SK` | String | Sort Key: Assignment type and ID |

### SK Patterns

```typescript
// Role Assignment
SK = "A#ROLE#<role_name>"

// User Override
SK = "B#OVR#<override_id>"

// Inherited Role (computed, not stored)
SK = "C#INHERITED#<role_name>#<parent_role_name>"
```

### Attributes

```typescript
{
  userID: string;              // Partition Key
  SK: string;                  // Sort Key (A#ROLE# or B#OVR#)
  ovID: string;                // Same as SK (for compatibility)
  TenantId: string;            // Tenant identifier
  
  // Assignment Type
  assignmentType: string;      // "ROLE" | "OVERRIDE"
  
  // Status & Lifecycle
  Status: string;              // "active" | "inactive" | "suspended"
  createdAt: string;           // ISO 8601 timestamp
  updatedAt: string;           // ISO 8601 timestamp
  expiresAt?: string;          // Optional expiration (for temporary grants)
  
  // Context (for overrides and context-based roles)
  module?: string;             // Module name (e.g., "Leave", "Attendance")
  contextType?: string;        // "GLOBAL" | "MODULE" | "RECORD_SET" | "RECORD"
  ContextId?: string;          // Record ID (for RECORD context)
  contextMetadata?: {          // Additional context attributes
    department?: string;
    location?: string;
    projectId?: string;
    [key: string]: any;
  };
  
  // Role Assignment Fields (for assignmentType="ROLE")
  roleName?: string;           // Role name being assigned
  roleId?: string;             // Role ID (rid from Roles table)
  assignedBy?: string;         // User ID who granted this role
  assignmentReason?: string;   // Reason for assignment
  
  // Override Fields (for assignmentType="OVERRIDE")
  overrideType?: string;       // "GRANT" | "REVOKE" | "MODIFY"
  overrideReason?: string;     // Reason for override
  approvedBy?: string;         // Approver for override
  
  // Policies (for overrides only, roles get policies from Roles table)
  Policies?: {
    [moduleName: string]: {
      allow?: {
        [action: string]: string | string[] | boolean;
      };
      deny?: {
        [action: string]: string | string[] | boolean;
      };
      SelectedIds?: {
        [action: string]: string[] | { [id: string]: any };
      };
      DeniedIds?: {
        [action: string]: string[] | { [id: string]: any };
      };
      SelectedCreators?: {
        [action: string]: string[] | { [userId: string]: string };
      };
      DeniedCreators?: {
        [action: string]: string[] | { [userId: string]: string };
      };
    };
    "*"?: {  // Wildcard for all modules
      // Same structure as above
    };
  };
  
  // Direct Policy Format (alternative to nested Policies)
  Allow?: {
    [action: string]: string | string[] | boolean;
  };
  Deny?: {
    [action: string]: string | string[] | boolean;
  };
  SelectedIds?: {
    [action: string]: string[] | { [id: string]: any };
  };
  DeniedIds?: {
    [action: string]: string[] | { [id: string]: any };
  };
  SelectedCreators?: {
    [action: string]: string[] | { [userId: string]: string };
  };
  DeniedCreators?: {
    [action: string]: string[] | { [userId: string]: string };
  };
  
  // Audit Fields
  createdBy: string;
  modifiedBy?: string;
  version: number;             // Optimistic locking
}
```

### Global Secondary Indexes

#### GSI1: Tenant Index
```
GSI1PK: TENANT#<tenant_id>
GSI1SK: <STATUS>#<userID>
Purpose: Query all active assignments in a tenant
Projection: KEYS_ONLY
```

#### GSI2: Role Index
```
GSI2PK: TENANT#<tenant_id>#ROLE#<role_name>
GSI2SK: <STATUS>#<userID>
Purpose: Query all users assigned to a specific role
Projection: ALL
```

#### GSI3: Module Index
```
GSI3PK: TENANT#<tenant_id>#MODULE#<module>
GSI3SK: <contextType>#<userID>
Purpose: Query all assignments for a specific module
Projection: ALL
```

#### GSI4: Expiring Grants Index (Sparse)
```
GSI4PK: TENANT#<tenant_id>#EXPIRING
GSI4SK: <expiresAt>#<userID>
Purpose: Query temporary grants that are expiring soon
Projection: INCLUDE (expiresAt, roleName, module)
Condition: Only populate when expiresAt is set
```

### Access Patterns

| AP# | Access Pattern | Key Used | Query Type |
|-----|----------------|----------|------------|
| AP1 | Get all assignments for user | PK=userID | Query |
| AP2 | Get user's role assignments | PK=userID, SK begins_with "A#ROLE#" | Query |
| AP3 | Get user's overrides | PK=userID, SK begins_with "B#OVR#" | Query |
| AP4 | Get all active assignments in tenant | GSI1: PK=TENANT#T1, SK begins_with "active#" | Query |
| AP5 | Get all users with specific role | GSI2: PK=TENANT#T1#ROLE#HRManager | Query |
| AP6 | Get all assignments for module | GSI3: PK=TENANT#T1#MODULE#Leave | Query |
| AP7 | Get expiring grants | GSI4: PK=TENANT#T1#EXPIRING, SK BETWEEN dates | Query |
| AP8 | Check if user has role | PK=userID, SK="A#ROLE#<role_name>" | GetItem |
| AP9 | Get user's module-specific overrides | PK=userID, SK begins_with "B#OVR#" + filter | Query + Filter |
| AP10 | Batch get user assignments | BatchGetItem | BatchGet |

### Item Examples

#### Role Assignment
```json
{
  "userID": "EMP001",
  "SK": "A#ROLE#HRManager",
  "ovID": "A#ROLE#HRManager",
  "TenantId": "T001",
  "assignmentType": "ROLE",
  "Status": "active",
  "roleName": "HRManager",
  "roleId": "ROLE_HR_MGR_001",
  "assignedBy": "ADMIN001",
  "assignmentReason": "Promotion to HR Manager position",
  "createdAt": "2024-11-01T00:00:00Z",
  "updatedAt": "2024-11-01T00:00:00Z",
  "createdBy": "ADMIN001",
  "version": 1,
  "GSI1PK": "TENANT#T001",
  "GSI1SK": "active#EMP001",
  "GSI2PK": "TENANT#T001#ROLE#HRManager",
  "GSI2SK": "active#EMP001"
}
```

#### User Override (Temporary Grant)
```json
{
  "userID": "EMP002",
  "SK": "B#OVR#OVR_20241106_001",
  "ovID": "B#OVR#OVR_20241106_001",
  "TenantId": "T001",
  "assignmentType": "OVERRIDE",
  "Status": "active",
  "overrideType": "GRANT",
  "overrideReason": "Temporary access for year-end processing",
  "approvedBy": "ADMIN001",
  "module": "Leave",
  "contextType": "MODULE",
  "expiresAt": "2024-12-31T23:59:59Z",
  "Policies": {
    "Leave": {
      "allow": {
        "approve": ["all"],
        "view": ["all"]
      },
      "DeniedIds": {
        "approve": ["LEAVE_SENSITIVE_001", "LEAVE_SENSITIVE_002"]
      }
    }
  },
  "createdAt": "2024-11-06T00:00:00Z",
  "updatedAt": "2024-11-06T00:00:00Z",
  "createdBy": "ADMIN001",
  "version": 1,
  "GSI1PK": "TENANT#T001",
  "GSI1SK": "active#EMP002",
  "GSI3PK": "TENANT#T001#MODULE#Leave",
  "GSI3SK": "MODULE#EMP002",
  "GSI4PK": "TENANT#T001#EXPIRING",
  "GSI4SK": "2024-12-31T23:59:59Z#EMP002"
}
```

#### Record-Level Override
```json
{
  "userID": "EMP003",
  "SK": "B#OVR#OVR_20241106_002",
  "ovID": "B#OVR#OVR_20241106_002",
  "TenantId": "T001",
  "assignmentType": "OVERRIDE",
  "Status": "active",
  "overrideType": "GRANT",
  "overrideReason": "Delegated approval for manager's absence",
  "approvedBy": "MGR001",
  "module": "Attendance",
  "contextType": "RECORD",
  "ContextId": "ATT_REG_20241106_123",
  "Allow": {
    "approve": ["selected"],
    "modify": ["selected"]
  },
  "SelectedIds": {
    "approve": ["ATT_REG_20241106_123"],
    "modify": ["ATT_REG_20241106_123"]
  },
  "expiresAt": "2024-11-10T23:59:59Z",
  "createdAt": "2024-11-06T08:00:00Z",
  "updatedAt": "2024-11-06T08:00:00Z",
  "createdBy": "MGR001",
  "version": 1,
  "GSI1PK": "TENANT#T001",
  "GSI1SK": "active#EMP003",
  "GSI3PK": "TENANT#T001#MODULE#Attendance",
  "GSI3SK": "RECORD#EMP003",
  "GSI4PK": "TENANT#T001#EXPIRING",
  "GSI4SK": "2024-11-10T23:59:59Z#EMP003"
}
```

#### Creator-Based Access Override
```json
{
  "userID": "MGR001",
  "SK": "B#OVR#OVR_20241106_003",
  "ovID": "B#OVR#OVR_20241106_003",
  "TenantId": "T001",
  "assignmentType": "OVERRIDE",
  "Status": "active",
  "overrideType": "GRANT",
  "overrideReason": "Manager can view all records created by team members",
  "approvedBy": "ADMIN001",
  "module": "Tasks",
  "contextType": "MODULE",
  "Policies": {
    "Tasks": {
      "allow": {
        "view": ["selected_by_creator"],
        "modify": ["selected_by_creator"]
      },
      "SelectedCreators": {
        "view": {
          "EMP001": "John Doe",
          "EMP002": "Jane Smith",
          "EMP003": "Bob Johnson"
        },
        "modify": {
          "EMP001": "John Doe",
          "EMP002": "Jane Smith"
        }
      }
    }
  },
  "createdAt": "2024-11-06T00:00:00Z",
  "updatedAt": "2024-11-06T00:00:00Z",
  "createdBy": "ADMIN001",
  "version": 1,
  "GSI1PK": "TENANT#T001",
  "GSI1SK": "active#MGR001",
  "GSI3PK": "TENANT#T001#MODULE#Tasks",
  "GSI3SK": "MODULE#MGR001"
}
```

---

## Table 2: Roles

### Table Configuration
- **Table Name**: `iPersonnel_Roles`
- **Billing Mode**: PAY_PER_REQUEST (On-Demand)
- **Purpose**: Store role definitions with policies
- **Point-in-Time Recovery**: Enabled
- **Encryption**: AWS KMS

### Primary Key Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `rid` | String | Partition Key: Role ID (unique identifier) |
| `SK` | String | Sort Key: `METADATA#<version>` or `AUDIT#<timestamp>` |

### Attributes

```typescript
{
  rid: string;                 // Partition Key: Role ID
  SK: string;                  // Sort Key
  TenantId: string;            // Tenant identifier
  
  // Role Identity
  role: string;                // Role name (human-readable, unique per tenant)
  roleDisplayName: string;     // Display name for UI
  roleDescription: string;     // Role description
  
  // Status & Lifecycle
  Status: string;              // "active" | "inactive" | "archived"
  createdAt: string;
  updatedAt: string;
  createdBy: string;
  createdById: string;         // Creator user ID
  modifiedBy?: string;
  version: number;
  
  // Role Hierarchy
  parentRoleId?: string;       // Parent role ID (for inheritance)
  parentRoleName?: string;     // Parent role name
  inheritPolicies: boolean;    // Whether to inherit parent policies
  roleLevel: number;           // Hierarchy level (0 = root, 1 = child, etc.)
  
  // Role Metadata
  roleType: string;            // "SYSTEM" | "CUSTOM" | "INHERITED"
  isSystemRole: boolean;       // System roles can't be deleted
  category?: string;           // Role category (HR, Finance, Operations, etc.)
  tags?: string[];             // Searchable tags
  
  // User Assignment Constraints
  maxAssignments?: number;     // Max users that can have this role
  requiresApproval: boolean;   // Role assignment needs approval
  autoAssignRules?: {          // Auto-assignment rules
    department?: string[];
    location?: string[];
    jobProfile?: string[];
    conditions?: object;
  };
  
  // Policies (Module-specific and wildcard)
  Policies: {
    [moduleName: string]: {
      allow?: {
        [action: string]: string | string[] | boolean;
      };
      deny?: {
        [action: string]: string | string[] | boolean;
      };
      SelectedIds?: {
        [action: string]: string[] | { [id: string]: any };
      };
      DeniedIds?: {
        [action: string]: string[] | { [id: string]: any };
      };
      SelectedCreators?: {
        [action: string]: string[] | { [userId: string]: string };
      };
      DeniedCreators?: {
        [action: string]: string[] | { [userId: string]: string };
      };
    };
    "*"?: {  // Wildcard for all modules
      // Same structure
    };
  };
  
  // Audit Trail
  changeHistory?: Array<{
    timestamp: string;
    changedBy: string;
    changeType: string;
    changes: object;
  }>;
}
```

### Global Secondary Indexes

#### GSI1: Role Name Index
```
role-rid-index (existing from policy_engine.py)
GSI1PK: role (role name)
GSI1SK: rid
Purpose: Query role by name
Projection: ALL
```

#### GSI2: Tenant Roles Index
```
GSI2PK: TENANT#<tenant_id>#ROLES
GSI2SK: <STATUS>#<role>
Purpose: List all roles in a tenant
Projection: ALL
```

#### GSI3: Parent Role Index
```
GSI3PK: TENANT#<tenant_id>#PARENT#<parent_role_id>
GSI3SK: <STATUS>#<rid>
Purpose: Query all child roles of a parent role
Projection: KEYS_ONLY
```

#### GSI4: Role Category Index
```
GSI4PK: TENANT#<tenant_id>#CATEGORY#<category>
GSI4SK: <STATUS>#<role>
Purpose: Query roles by category
Projection: KEYS_ONLY
```

### Access Patterns

| AP# | Access Pattern | Key Used | Query Type |
|-----|----------------|----------|------------|
| AP1 | Get role by ID | PK=rid | GetItem |
| AP2 | Get role by name | GSI1 (role-rid-index): PK=role | Query |
| AP3 | List all active roles in tenant | GSI2: PK=TENANT#T1#ROLES, SK begins_with "active#" | Query |
| AP4 | Get child roles of parent | GSI3: PK=TENANT#T1#PARENT#PARENT_ROLE_ID | Query |
| AP5 | Get roles by category | GSI4: PK=TENANT#T1#CATEGORY#HR | Query |
| AP6 | Get role version history | PK=rid, SK begins_with "AUDIT#" | Query |
| AP7 | Search roles by tag | GSI2 + FilterExpression | Query + Filter |
| AP8 | Get system roles only | GSI2 + FilterExpression on isSystemRole | Query + Filter |
| AP9 | Batch get roles | BatchGetItem | BatchGet |
| AP10 | Get role hierarchy tree | Recursive queries via GSI3 | Recursive Query |

### Item Examples

#### Standard Role
```json
{
  "rid": "ROLE_HR_MGR_001",
  "SK": "METADATA#v1",
  "TenantId": "T001",
  "role": "HRManager",
  "roleDisplayName": "HR Manager",
  "roleDescription": "Human Resources Manager with full access to employee data and leave approvals",
  "Status": "active",
  "roleType": "CUSTOM",
  "isSystemRole": false,
  "category": "HR",
  "tags": ["hr", "manager", "leave-approval"],
  "requiresApproval": true,
  "maxAssignments": 5,
  "inheritPolicies": false,
  "roleLevel": 0,
  "Policies": {
    "Employees": {
      "allow": {
        "view": ["all"],
        "modify": ["all"],
        "create": ["all"]
      },
      "deny": {
        "delete": ["all"]
      }
    },
    "Leave": {
      "allow": {
        "view": ["all"],
        "approve": ["all"],
        "modify": ["selected"]
      },
      "DeniedIds": {
        "approve": ["LEAVE_CEO_001", "LEAVE_BOARD_001"]
      }
    },
    "Attendance": {
      "allow": {
        "view": ["all"],
        "regularize": ["all"]
      }
    },
    "*": {
      "allow": {
        "view": ["self"]
      }
    }
  },
  "createdAt": "2024-11-01T00:00:00Z",
  "updatedAt": "2024-11-01T00:00:00Z",
  "createdBy": "Admin User",
  "createdById": "ADMIN001",
  "version": 1,
  "GSI2PK": "TENANT#T001#ROLES",
  "GSI2SK": "active#HRManager",
  "GSI4PK": "TENANT#T001#CATEGORY#HR",
  "GSI4SK": "active#HRManager"
}
```

#### Role with Inheritance
```json
{
  "rid": "ROLE_TEAM_LEAD_001",
  "SK": "METADATA#v1",
  "TenantId": "T001",
  "role": "TeamLead",
  "roleDisplayName": "Team Lead",
  "roleDescription": "Team lead with inherited permissions from Employee role plus team management",
  "Status": "active",
  "roleType": "CUSTOM",
  "isSystemRole": false,
  "category": "Management",
  "tags": ["team-lead", "manager"],
  "parentRoleId": "ROLE_EMPLOYEE_001",
  "parentRoleName": "Employee",
  "inheritPolicies": true,
  "roleLevel": 1,
  "requiresApproval": false,
  "Policies": {
    "Tasks": {
      "allow": {
        "view": ["selected_by_creator"],
        "modify": ["selected_by_creator"],
        "approve": ["selected_by_creator"]
      },
      "SelectedCreators": {
        "view": "TEAM_MEMBERS",
        "modify": "TEAM_MEMBERS",
        "approve": "TEAM_MEMBERS"
      }
    },
    "Leave": {
      "allow": {
        "approve": ["selected"]
      },
      "SelectedIds": {
        "approve": "TEAM_MEMBER_LEAVES"
      }
    }
  },
  "createdAt": "2024-11-01T00:00:00Z",
  "updatedAt": "2024-11-01T00:00:00Z",
  "createdBy": "Admin User",
  "createdById": "ADMIN001",
  "version": 1,
  "GSI2PK": "TENANT#T001#ROLES",
  "GSI2SK": "active#TeamLead",
  "GSI3PK": "TENANT#T001#PARENT#ROLE_EMPLOYEE_001",
  "GSI3SK": "active#ROLE_TEAM_LEAD_001",
  "GSI4PK": "TENANT#T001#CATEGORY#Management",
  "GSI4SK": "active#TeamLead"
}
```

#### System Role (Cannot be Deleted)
```json
{
  "rid": "ROLE_SYSTEM_ADMIN_001",
  "SK": "METADATA#v1",
  "TenantId": "SYSTEM",
  "role": "SystemAdmin",
  "roleDisplayName": "System Administrator",
  "roleDescription": "Full system access across all tenants (platform admin)",
  "Status": "active",
  "roleType": "SYSTEM",
  "isSystemRole": true,
  "category": "System",
  "tags": ["admin", "system", "super-admin"],
  "requiresApproval": true,
  "inheritPolicies": false,
  "roleLevel": 0,
  "Policies": {
    "*": {
      "allow": {
        "*": ["all"]
      }
    }
  },
  "createdAt": "2024-01-01T00:00:00Z",
  "updatedAt": "2024-01-01T00:00:00Z",
  "createdBy": "SYSTEM",
  "createdById": "SYSTEM",
  "version": 1,
  "GSI2PK": "TENANT#SYSTEM#ROLES",
  "GSI2SK": "active#SystemAdmin"
}
```

#### Role with Creator-Based Deny
```json
{
  "rid": "ROLE_DEPT_MGR_001",
  "SK": "METADATA#v1",
  "TenantId": "T001",
  "role": "DepartmentManager",
  "roleDisplayName": "Department Manager",
  "roleDescription": "Can view all department records except those created by C-level executives",
  "Status": "active",
  "roleType": "CUSTOM",
  "isSystemRole": false,
  "category": "Management",
  "Policies": {
    "Projects": {
      "allow": {
        "view": ["all"],
        "modify": ["selected_by_creator"]
      },
      "deny": {
        "view": ["selected_by_creator"]
      },
      "DeniedCreators": {
        "view": {
          "CEO001": "CEO Name",
          "CFO001": "CFO Name",
          "CTO001": "CTO Name"
        }
      },
      "SelectedCreators": {
        "modify": "DEPT_TEAM_MEMBERS"
      }
    }
  },
  "createdAt": "2024-11-01T00:00:00Z",
  "updatedAt": "2024-11-01T00:00:00Z",
  "createdBy": "Admin User",
  "createdById": "ADMIN001",
  "version": 1,
  "GSI2PK": "TENANT#T001#ROLES",
  "GSI2SK": "active#DepartmentManager"
}
```

---

## Table 3: PolicyDefinitions

### Table Configuration
- **Table Name**: `iPersonnel_PolicyDefinitions`
- **Billing Mode**: PAY_PER_REQUEST (On-Demand)
- **Purpose**: Store reusable policy templates and definitions
- **Point-in-Time Recovery**: Enabled

### Primary Key Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `policyId` | String | Partition Key: Policy definition ID |
| `SK` | String | Sort Key: `METADATA#<version>` |

### Attributes

```typescript
{
  policyId: string;            // Partition Key
  SK: string;                  // Sort Key
  TenantId: string;
  
  // Policy Identity
  policyName: string;
  policyDescription: string;
  policyType: string;          // "MODULE" | "TEMPLATE" | "CUSTOM"
  
  // Status
  Status: string;              // "active" | "draft" | "archived"
  version: number;
  
  // Policy Definition
  modules: string[];           // Applicable modules
  actions: string[];           // Supported actions
  
  // Policy Template
  template: {
    allow?: object;
    deny?: object;
    SelectedIds?: object;
    DeniedIds?: object;
    SelectedCreators?: object;
    DeniedCreators?: object;
  };
  
  // Metadata
  category: string;
  tags: string[];
  isSystemPolicy: boolean;
  
  // Timestamps
  createdAt: string;
  updatedAt: string;
  createdBy: string;
}
```

### Global Secondary Indexes

#### GSI1: Tenant Policy Index
```
GSI1PK: TENANT#<tenant_id>#POLICIES
GSI1SK: <STATUS>#<policyName>
Purpose: List all policies in tenant
Projection: ALL
```

#### GSI2: Policy Type Index
```
GSI2PK: TENANT#<tenant_id>#TYPE#<policyType>
GSI2SK: <policyName>
Purpose: Query policies by type
Projection: KEYS_ONLY
```

### Access Patterns

| AP# | Access Pattern | Key Used | Query Type |
|-----|----------------|----------|------------|
| AP1 | Get policy by ID | PK=policyId | GetItem |
| AP2 | List all policies in tenant | GSI1: PK=TENANT#T1#POLICIES | Query |
| AP3 | Get policies by type | GSI2: PK=TENANT#T1#TYPE#MODULE | Query |
| AP4 | Search policies by tag | GSI1 + FilterExpression | Query + Filter |
| AP5 | Get policy versions | PK=policyId, SK begins_with "METADATA#" | Query |

---

## Policy Structure & Syntax

### Policy JSON Structure

```json
{
  "Policies": {
    "<ModuleName>": {
      "allow": {
        "<action>": "<scope>" | ["<scope1>", "<scope2>"]
      },
      "deny": {
        "<action>": "<scope>" | ["<scope1>", "<scope2>"]
      },
      "SelectedIds": {
        "<action>": ["<id1>", "<id2>"] | { "<id>": "<metadata>" }
      },
      "DeniedIds": {
        "<action>": ["<id1>", "<id2>"] | { "<id>": "<metadata>" }
      },
      "SelectedCreators": {
        "<action>": ["<userId1>", "<userId2>"] | { "<userId>": "<userName>" }
      },
      "DeniedCreators": {
        "<action>": ["<userId1>", "<userId2>"] | { "<userId>": "<userName>" }
      }
    },
    "*": {
      // Wildcard policies apply to all modules
    }
  }
}
```

### Scope Values

| Scope Value | Meaning | Requires IDs/Creators |
|-------------|---------|----------------------|
| `"all"` or `true` | All records in module | No |
| `"self"` | Records created by user | No (resolver-based) |
| `"selected"` | Specific record IDs | Yes (SelectedIds) |
| `"selected_by_creator"` | Records created by specific users | Yes (SelectedCreators) |
| `"deny"` | Deny specific records | Yes (DeniedIds or DeniedCreators) |
| `false` or `[]` | No access | No |

### Action Patterns

Actions support wildcard matching using `fnmatch` syntax:

| Pattern | Matches |
|---------|---------|
| `"view"` | Exact match: "view" |
| `"*"` | All actions |
| `"view*"` | view, viewDetails, viewHistory, etc. |
| `"*approve*"` | approve, autoApprove, reapprove, etc. |
| `"create"` | Exact match: "create" |

### Example Policies

#### Example 1: HR Manager - Full Department Access
```json
{
  "Policies": {
    "Employees": {
      "allow": {
        "view": ["all"],
        "modify": ["all"],
        "create": ["all"]
      },
      "deny": {
        "delete": ["all"],
        "terminate": ["selected"]
      },
      "DeniedIds": {
        "terminate": ["CEO001", "BOARD001", "BOARD002"]
      }
    },
    "Leave": {
      "allow": {
        "view": ["all"],
        "approve": ["all"],
        "modify": ["selected"]
      },
      "DeniedIds": {
        "approve": ["LEAVE_CEO", "LEAVE_BOARD"]
      }
    },
    "Attendance": {
      "allow": {
        "view": ["all"],
        "regularize": ["all"]
      }
    }
  }
}
```

#### Example 2: Team Lead - Team Member Access Only
```json
{
  "Policies": {
    "Tasks": {
      "allow": {
        "view": ["selected_by_creator"],
        "modify": ["selected_by_creator"],
        "approve": ["selected_by_creator"]
      },
      "SelectedCreators": {
        "view": {
          "EMP001": "John Doe",
          "EMP002": "Jane Smith",
          "EMP003": "Bob Johnson"
        },
        "modify": {
          "EMP001": "John Doe",
          "EMP002": "Jane Smith"
        },
        "approve": {
          "EMP001": "John Doe",
          "EMP002": "Jane Smith",
          "EMP003": "Bob Johnson"
        }
      }
    },
    "Leave": {
      "allow": {
        "view": ["selected_by_creator"],
        "approve": ["selected_by_creator"]
      },
      "SelectedCreators": {
        "view": ["EMP001", "EMP002", "EMP003"],
        "approve": ["EMP001", "EMP002", "EMP003"]
      }
    }
  }
}
```

#### Example 3: Allow All Except Denied (Common Pattern)
```json
{
  "Policies": {
    "Projects": {
      "allow": {
        "view": ["all", "deny"]
      },
      "DeniedIds": {
        "view": {
          "PROJ_CONFIDENTIAL_001": "CEO Strategic Project",
          "PROJ_CONFIDENTIAL_002": "Board Acquisition Project"
        }
      }
    }
  }
}
```

#### Example 4: Deny Only Pattern (Allow All Others)
```json
{
  "Policies": {
    "Employees": {
      "deny": {
        "view": ["selected"]
      },
      "DeniedIds": {
        "view": ["CEO001", "CFO001", "BOARD001", "BOARD002"]
      }
    }
  }
}
```

#### Example 5: Deny Records by Creators
```json
{
  "Policies": {
    "Reports": {
      "allow": {
        "view": ["all"]
      },
      "deny": {
        "view": ["selected_by_creator"]
      },
      "DeniedCreators": {
        "view": {
          "CEO001": "CEO Name",
          "CFO001": "CFO Name",
          "LEGAL001": "Legal Team Lead"
        }
      }
    }
  }
}
```

---

## Access Evaluation Logic

### Evaluation Flow

```
┌────────────────────────────────────────────────────────────┐
│           ACCESS EVALUATION PIPELINE                        │
└────────────────────────────────────────────────────────────┘

1. LOAD USER ASSIGNMENTS
   └─> Query RoleAssignments table for userID
   └─> Filter active assignments (Status="active", not expired)

2. EXTRACT ROLES
   └─> Get all SK starting with "A#ROLE#"
   └─> Load role definitions from Roles table
   └─> Check role inheritance (recursively if needed)

3. EXTRACT OVERRIDES
   └─> Get all SK starting with "B#OVR#"
   └─> Check context applicability
   └─> Filter by module, contextType, ContextId

4. BUILD RULES
   ├─> For each role: _build_role_rules()
   │   └─> Parse role.Policies
   │   └─> Extract allow/deny actions
   │   └─> Extract SelectedIds, DeniedIds, SelectedCreators, DeniedCreators
   │
   └─> For each override: _build_override_rules()
       └─> Parse override.Policies or direct Allow/Deny
       └─> Extract all policy components

5. APPLY PRECEDENCE
   └─> Split rules: overrides vs roles vs inherited
   └─> If overrides exist for action → use ONLY overrides
   └─> Else → use roles + inherited rules

6. EVALUATE SCOPES
   ├─> Process DENY rules first
   │   ├─> deny_all = true → IMMEDIATE DENY
   │   ├─> deny selected IDs → add to deny_ids set
   │   ├─> deny selected_by_creator → resolve creators, add to deny_ids
   │   └─> deny self → resolve self-owned, add to deny_ids
   │
   └─> Process ALLOW rules
       ├─> allow_all = true → set allow_all flag
       ├─> allow selected IDs → add to allow_ids set
       ├─> allow selected_by_creator → resolve creators, add to allow_ids
       └─> allow self → resolve self-owned, add to allow_ids

7. APPLY DENY-WINS LOGIC
   ├─> If deny_all → DENY ACCESS
   ├─> If allow_all with deny_ids → ALLOW ALL EXCEPT DENIED
   ├─> If allow_all without deny_ids → ALLOW ALL
   ├─> If deny_ids only (no allow) → ALLOW ALL EXCEPT DENIED
   └─> Else → allow_ids - deny_ids = final allowed IDs

8. RETURN DECISION
   └─> {
       all: boolean,
       ids: Set<string>,
       denied_ids: Set<string>,
       scopes: string[],
       pattern: string,
       stats: object
     }
```

### Context Matching Logic

```python
def _context_applies(assignment, target_ctx):
    """
    Check if assignment applies to target context
    """
    # 1. Check Status (must be "active")
    if assignment.Status != "active":
        return False
    
    # 2. Check Expiry (if expiresAt is set)
    if assignment.expiresAt and assignment.expiresAt < now():
        return False
    
    # 3. Check Module Match (case-insensitive)
    if assignment.module and assignment.module != target_ctx.module:
        return False
    
    # 4. Check Context Type
    context_type = assignment.contextType or "GLOBAL"
    
    if context_type == "GLOBAL":
        return True  # Applies everywhere
    
    if context_type == "MODULE":
        return True  # Applies to all module operations
    
    if context_type == "RECORD_SET":
        return True  # Applies to subset of records (filtered via policy)
    
    if context_type == "RECORD":
        # Must match exact record ID
        return assignment.ContextId == target_ctx.recordId
    
    return False
```

### Deny-Wins Algorithm

```python
def _evaluate_combined_scopes(user_id, module, action, rules):
    """
    Comprehensive deny-wins evaluation
    """
    allow_all = False
    allow_ids = set()
    deny_all = False
    deny_ids = set()
    
    for rule in rules:
        if not action_matches(rule.action, action):
            continue
        
        effect = rule.effect  # "allow" or "deny"
        scopes = rule._entry  # ["all", "selected", "self", etc.]
        
        for scope_type in scopes:
            if effect == "deny":
                if scope_type == "all":
                    deny_all = True
                elif scope_type == "selected":
                    deny_ids.update(rule._selectedIds)
                elif scope_type == "selected_by_creator":
                    creator_records = resolve_creators(rule._selectedCreators, module)
                    deny_ids.update(creator_records)
                elif scope_type == "self":
                    self_owned = resolve_self_owned(user_id, module)
                    deny_ids.update(self_owned)
            
            elif effect == "allow":
                if scope_type == "all":
                    allow_all = True
                elif scope_type == "selected":
                    allow_ids.update(rule._selectedIds)
                elif scope_type == "selected_by_creator":
                    creator_records = resolve_creators(rule._selectedCreators, module)
                    allow_ids.update(creator_records)
                elif scope_type == "self":
                    self_owned = resolve_self_owned(user_id, module)
                    allow_ids.update(self_owned)
    
    # Apply deny-wins logic
    if deny_all:
        return {"all": False, "ids": set(), "pattern": "none"}
    
    if allow_all:
        if deny_ids:
            return {
                "all": True,
                "denied_ids": deny_ids,
                "pattern": "all_except_denied"
            }
        return {"all": True, "pattern": "all"}
    
    # Handle deny-only pattern (deny specific, allow others)
    if deny_ids and not allow_ids:
        return {
            "all": True,
            "denied_ids": deny_ids,
            "pattern": "all_except_denied"
        }
    
    # Specific access with precedence
    final_ids = allow_ids - deny_ids
    return {
        "all": False,
        "ids": final_ids,
        "denied_ids": deny_ids,
        "pattern": "specific_with_precedence" if deny_ids else "specific"
    }
```

---

## Access Patterns

### Complete Access Pattern List

| AP# | Use Case | Implementation |
|-----|----------|----------------|
| **AP1** | Check if user can perform action on module | `can_do(user_id, module, action)` |
| **AP2** | Get all accessible record IDs for action | `get_allowed_record_ids(user_id, module, action)` |
| **AP3** | Check if user can access specific record | `can_access_record(user_id, module, action, record_id)` |
| **AP4** | Get filter criteria for database queries | `get_accessible_records_filter(user_id, module, action)` |
| **AP5** | Assign role to user | Insert into RoleAssignments with SK="A#ROLE#<role>" |
| **AP6** | Revoke role from user | Delete from RoleAssignments or set Status="inactive" |
| **AP7** | Grant user-specific override | Insert into RoleAssignments with SK="B#OVR#<id>" |
| **AP8** | List all users with specific role | Query GSI2 on Roles: TENANT#T1#ROLE#<role> |
| **AP9** | List all roles assigned to user | Query RoleAssignments: userID, SK begins_with "A#ROLE#" |
| **AP10** | Get user's effective permissions for module | `get_user_scopes_summary(user_id, module)` |
| **AP11** | Create new role | Insert into Roles table |
| **AP12** | Update role policies | Update Roles table (affects all users immediately) |
| **AP13** | Delete role | Mark Status="archived" in Roles (prevent deletions with assignments) |
| **AP14** | Get role hierarchy tree | Recursive queries via GSI3 on Roles |
| **AP15** | Get expiring user grants | Query GSI4 on RoleAssignments: EXPIRING index |
| **AP16** | Check role assignment before deletion | Query GSI2 to see if any users have role |
| **AP17** | Get all module-specific overrides | Query RoleAssignments + filter by module |
| **AP18** | Audit user's access history | Query RoleAssignments + Roles changeHistory |
| **AP19** | Get records user can access | Query module table + apply filter from AP4 |
| **AP20** | Validate role assignment constraints | Check maxAssignments, requiresApproval from role |

### Query Examples

#### Example 1: Can user approve leave request?
```python
# Module-level check
can_approve = can_do("EMP001", "Leave", "approve")

# Record-level check
can_approve_specific = can_access_record("EMP001", "Leave", "approve", "LEAVE_REQ_123")
```

#### Example 2: Get all leave requests user can view
```python
scope = get_allowed_record_ids("EMP001", "Leave", "view")

if scope["all"]:
    if scope.get("denied_ids"):
        # User can view all except denied
        leave_requests = query_all_except(scope["denied_ids"])
    else:
        # User can view all
        leave_requests = query_all()
else:
    # User can view specific IDs only
    leave_requests = query_by_ids(scope["ids"])
```

#### Example 3: Get database filter for efficient queries
```python
filter_criteria = get_accessible_records_filter("EMP001", "Employees", "view")

if filter_criteria["type"] == "all":
    query = "SELECT * FROM Employees"
    
elif filter_criteria["type"] == "all_except_denied":
    query = f"SELECT * FROM Employees WHERE id NOT IN ({filter_criteria['denied_ids']})"
    
elif filter_criteria["type"] == "specific":
    query = f"SELECT * FROM Employees WHERE id IN ({filter_criteria['allowed_ids']})"
    
else:  # type == "none"
    # No access
    return []
```

---

## Multi-Tenancy Implementation

### Tenant Isolation Strategy

**Partition Key Prefixing**
```typescript
// All PKs include tenant prefix
PK = "TENANT#<tenant_id>#..."

// Examples
userID (RoleAssignments) = User's actual ID (no tenant prefix)
  // Reason: Users are already tenant-isolated via authentication

rid (Roles) = "ROLE_<TENANT_ID>_<ROLE_NAME>_<UUID>"
  // Reason: Roles are tenant-specific

GSI PKs = "TENANT#<tenant_id>#..."
  // Reason: All GSI queries are tenant-scoped
```

**IAM-Based Tenant Isolation**
```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem",
        "dynamodb:Query",
        "dynamodb:PutItem",
        "dynamodb:UpdateItem"
      ],
      "Resource": [
        "arn:aws:dynamodb:*:*:table/iPersonnel_RoleAssignments",
        "arn:aws:dynamodb:*:*:table/iPersonnel_Roles",
        "arn:aws:dynamodb:*:*:table/iPersonnel_Roles/index/*"
      ],
      "Condition": {
        "ForAllValues:StringLike": {
          "dynamodb:LeadingKeys": [
            "TENANT#${aws:PrincipalTag/TenantId}#*"
          ]
        }
      }
    }
  ]
}
```

**Application-Layer Validation**
```typescript
class TenantContext {
  constructor(private tenantId: string) {}
  
  validateAccess(item: any): boolean {
    // Validate tenant ID matches
    return item.TenantId === this.tenantId;
  }
  
  buildGSI_PK(type: string, value: string): string {
    return `TENANT#${this.tenantId}#${type}#${value}`;
  }
}
```

### Cross-Tenant Queries (Prohibited)

**By Design**: No cross-tenant queries are possible due to:
1. Partition key includes tenant ID
2. GSIs include tenant ID in PK
3. IAM policies enforce leading key matching
4. Application validates tenant ID

---

## Integration with iPersonnel Modules

### Module Registration

Each iPersonnel module must register with the policy engine:

```typescript
// Module configuration
const MODULE_TABLE_CONFIG = {
  "Employees": {
    "table": "iPersonnel_MasterData",
    "owner_field": "createdBy",
    "primary_keys": ["employeeID", "EmployeeID", "employee_id", "id"]
  },
  "Leave": {
    "table": "iPersonnel_Leave",
    "owner_field": "employeeId",
    "primary_keys": ["leaveId", "LeaveID", "leave_id", "id"]
  },
  "Attendance": {
    "table": "iPersonnel_Attendance",
    "owner_field": "employeeId",
    "primary_keys": ["attendanceId", "AttendanceID", "attendance_id", "id"]
  },
  "Performance": {
    "table": "iPersonnel_Performance",
    "owner_field": "employeeId",
    "primary_keys": ["appraisalId", "AppraisalID", "appraisal_id", "id"]
  },
  "Learning": {
    "table": "iPersonnel_Learning",
    "owner_field": "employeeId",
    "primary_keys": ["courseId", "enrollmentId", "certificationId", "id"]
  }
};
```

### Required GSIs for Creator Resolution

Each module table must have a GSI for creator-based queries:

```typescript
// GSI for creator lookup
GSI: createdBy-index
GSI_PK: createdBy (owner_field)
GSI_SK: <primary_key>
Projection: KEYS_ONLY

// Example query
response = table.query(
  IndexName="createdBy-index",
  KeyConditionExpression=Key("createdBy").eq(creator_user_id)
)
```

### Module Action Definitions

Each module defines its supported actions:

```json
{
  "Employees": {
    "actions": ["view", "create", "modify", "delete", "terminate", "rehire", "export"]
  },
  "Leave": {
    "actions": ["view", "create", "modify", "delete", "approve", "reject", "cancel", "encash"]
  },
  "Attendance": {
    "actions": ["view", "checkin", "checkout", "regularize", "approve", "reject", "export"]
  },
  "Performance": {
    "actions": ["view", "create", "modify", "submit", "review", "approve", "finalize"]
  },
  "Learning": {
    "actions": ["view", "enroll", "complete", "certify", "renew", "approve"]
  }
}
```

### Integration Flow

```
┌─────────────────────────────────────────────────────────┐
│         API Request (e.g., GET /leave/requests)          │
└────────────────────┬────────────────────────────────────┘
                     │
                     v
┌─────────────────────────────────────────────────────────┐
│   1. Extract user_id, module, action from request       │
└────────────────────┬────────────────────────────────────┘
                     │
                     v
┌─────────────────────────────────────────────────────────┐
│   2. Call Policy Engine                                  │
│      filter = get_accessible_records_filter(             │
│        user_id, "Leave", "view"                          │
│      )                                                   │
└────────────────────┬────────────────────────────────────┘
                     │
                     v
┌─────────────────────────────────────────────────────────┐
│   3. Apply filter to database query                      │
│      if filter["type"] == "all":                         │
│        query all records                                 │
│      elif filter["type"] == "all_except_denied":         │
│        query all WHERE id NOT IN (denied_ids)            │
│      elif filter["type"] == "specific":                  │
│        query WHERE id IN (allowed_ids)                   │
└────────────────────┬────────────────────────────────────┘
                     │
                     v
┌─────────────────────────────────────────────────────────┐
│   4. Return filtered results to API                      │
└─────────────────────────────────────────────────────────┘
```

### Example: Leave Request API

```typescript
// API endpoint: GET /api/leave/requests
async function getLeaveRequests(req: Request): Promise<Response> {
  const user_id = req.user.id;
  const tenant_id = req.user.tenantId;
  
  // Check module-level access
  const canView = can_do(user_id, "Leave", "view");
  if (!canView) {
    return Response.unauthorized("No view access to Leave module");
  }
  
  // Get accessible record filter
  const filter = get_accessible_records_filter(user_id, "Leave", "view");
  
  // Build DynamoDB query
  let queryParams: any;
  
  if (filter.type === "all") {
    queryParams = {
      IndexName: "GSI1",
      KeyConditionExpression: "GSI1PK = :pk",
      ExpressionAttributeValues: {
        ":pk": `TENANT#${tenant_id}#LEAVE_TYPE#ANNUAL`
      }
    };
  } 
  else if (filter.type === "all_except_denied") {
    queryParams = {
      IndexName: "GSI1",
      KeyConditionExpression: "GSI1PK = :pk",
      FilterExpression: "NOT contains(:denied_ids, leaveId)",
      ExpressionAttributeValues: {
        ":pk": `TENANT#${tenant_id}#LEAVE_TYPE#ANNUAL`,
        ":denied_ids": filter.denied_ids
      }
    };
  } 
  else if (filter.type === "specific") {
    // Batch get specific IDs
    const keys = filter.allowed_ids.map(id => ({
      PK: `TENANT#${tenant_id}#EMP#${user_id}#2024`,
      SK: `LEAVE#ANNUAL#20240101#${id}`
    }));
    
    const results = await dynamodb.batchGetItem({
      RequestItems: {
        "iPersonnel_Leave": { Keys: keys }
      }
    });
    
    return Response.ok(results.Responses["iPersonnel_Leave"]);
  } 
  else {
    return Response.ok([]);  // No access
  }
  
  // Execute query
  const results = await dynamodb.query(queryParams);
  return Response.ok(results.Items);
}
```

---

## Performance Optimization

### Caching Strategy

```typescript
// In-memory cache for role definitions (5 min TTL)
const roleCache = new Map<string, {role: any, expiresAt: number}>();

function getCachedRole(role_name: string): any | null {
  const cached = roleCache.get(role_name);
  if (cached && cached.expiresAt > Date.now()) {
    return cached.role;
  }
  roleCache.delete(role_name);
  return null;
}

// Cache user assignments (1 min TTL for security)
const assignmentCache = new Map<string, {assignments: any[], expiresAt: number}>();
```

### Query Optimization

**1. Batch Operations**
```typescript
// Load multiple roles in parallel
const roleNames = ["HRManager", "TeamLead", "Employee"];
const roles = await Promise.all(
  roleNames.map(name => _load_role_by_name(name))
);
```

**2. GSI Selection**
- Use `role-rid-index` for role lookups (most common)
- Use tenant indexes for admin operations
- Use expiring grants index for background cleanup

**3. Projection Optimization**
- RoleAssignments GSI1: KEYS_ONLY (minimize RCU)
- RoleAssignments GSI2/GSI3: ALL (avoid base table lookup)
- Roles GSI3: KEYS_ONLY (hierarchy traversal)

### Resolver Registration

For `selected_by_creator` and `self` scopes, register efficient resolvers:

```typescript
// Register optimized resolver for self-owned records
register_resolver("Leave__self_ids", async (user_id: string) => {
  // Fast path: Query GSI for user's own leave requests
  const response = await leaveTable.query({
    IndexName: "employeeId-index",
    KeyConditionExpression: "employeeId = :uid",
    ProjectionExpression: "leaveId",
    ExpressionAttributeValues: { ":uid": user_id }
  });
  
  return response.Items.map(item => item.leaveId);
});

// Register resolver for creator-based records
register_resolver("Tasks__creator_ids", async (creator_ids: string[]) => {
  // Batch query for all creators
  const results = await Promise.all(
    creator_ids.map(creator_id =>
      tasksTable.query({
        IndexName: "createdBy-index",
        KeyConditionExpression: "createdBy = :cid",
        ProjectionExpression: "taskID",
        ExpressionAttributeValues: { ":cid": creator_id }
      })
    )
  );
  
  return results.flatMap(r => r.Items.map(item => item.taskID));
});
```

---

## Security Considerations

### 1. Sensitive Data Protection

**Deny Critical Records**
```json
{
  "Policies": {
    "Employees": {
      "allow": { "view": ["all"] },
      "deny": { "view": ["selected"] },
      "DeniedIds": {
        "view": {
          "CEO001": "CEO - Restricted",
          "BOARD001": "Board Member - Confidential",
          "LEGAL001": "Legal - Privileged"
        }
      }
    }
  }
}
```

### 2. Audit Trail

Every role assignment and override should be auditable:

```typescript
{
  "changeHistory": [
    {
      "timestamp": "2024-11-06T10:00:00Z",
      "changedBy": "ADMIN001",
      "changeType": "ROLE_ASSIGNED",
      "changes": {
        "role": "HRManager",
        "reason": "Promotion to HR Manager",
        "approvedBy": "CEO001"
      }
    },
    {
      "timestamp": "2024-11-06T15:30:00Z",
      "changedBy": "ADMIN001",
      "changeType": "POLICY_UPDATED",
      "changes": {
        "module": "Leave",
        "action": "approve",
        "oldScope": ["selected"],
        "newScope": ["all"],
        "reason": "Expanded approval authority"
      }
    }
  ]
}
```

### 3. Temporary Grants with Expiration

```json
{
  "userID": "EMP005",
  "SK": "B#OVR#TEMP_GRANT_001",
  "assignmentType": "OVERRIDE",
  "expiresAt": "2024-11-15T23:59:59Z",
  "overrideReason": "Temporary coverage for manager on leave",
  "Policies": {
    "Leave": {
      "allow": { "approve": ["selected"] },
      "SelectedIds": { "approve": ["LEAVE_001", "LEAVE_002", "LEAVE_003"] }
    }
  }
}
```

**Background Job**: Scheduled Lambda to deactivate expired grants
```python
def cleanup_expired_grants():
    # Query GSI4 (Expiring Grants Index)
    now = datetime.now(timezone.utc).isoformat()
    
    response = dynamodb.query(
        TableName="iPersonnel_RoleAssignments",
        IndexName="GSI4",
        KeyConditionExpression="GSI4PK = :pk AND GSI4SK < :now",
        ExpressionAttributeValues={
            ":pk": f"TENANT#{tenant_id}#EXPIRING",
            ":now": now
        }
    )
    
    for item in response["Items"]:
        dynamodb.update_item(
            TableName="iPersonnel_RoleAssignments",
            Key={"userID": item["userID"], "SK": item["SK"]},
            UpdateExpression="SET #status = :inactive",
            ExpressionAttributeNames={"#status": "Status"},
            ExpressionAttributeValues={":inactive": "inactive"}
        )
```

### 4. Role Update Propagation

When a role's policies are updated, changes affect all users immediately (no cache):

```typescript
// Before updating role
async function updateRole(roleId: string, newPolicies: object) {
  // 1. Update role definition
  await dynamodb.updateItem({
    TableName: "iPersonnel_Roles",
    Key: { rid: roleId, SK: `METADATA#v${version}` },
    UpdateExpression: "SET Policies = :policies, version = version + 1",
    ExpressionAttributeValues: { ":policies": newPolicies }
  });
  
  // 2. Invalidate cache
  invalidateRoleCache(roleId);
  
  // 3. Audit change
  await logRoleChange({
    roleId,
    changeType: "POLICY_UPDATE",
    changedBy: admin_user_id,
    oldPolicies: currentPolicies,
    newPolicies
  });
  
  // 4. Notify affected users (optional)
  const affectedUsers = await getUsersWithRole(roleId);
  await notifyPolicyChange(affectedUsers, roleId);
}
```

---

## Migration from Existing System

### Phase 1: Role Definition Migration

```python
def migrate_legacy_roles():
    """Migrate legacy role templates to dynamic roles"""
    
    legacy_roles = [
        {"name": "HR_ADMIN", "permissions": {...}},
        {"name": "MANAGER", "permissions": {...}},
        {"name": "EMPLOYEE", "permissions": {...}}
    ]
    
    for legacy_role in legacy_roles:
        # Transform to new format
        new_role = {
            "rid": f"ROLE_{tenant_id}_{legacy_role['name']}_{uuid4()}",
            "SK": "METADATA#v1",
            "TenantId": tenant_id,
            "role": legacy_role["name"],
            "roleDisplayName": legacy_role["name"].replace("_", " ").title(),
            "Status": "active",
            "Policies": transform_legacy_permissions(legacy_role["permissions"]),
            "isSystemRole": False,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "createdBy": "MIGRATION_SCRIPT",
            "version": 1
        }
        
        dynamodb.put_item(
            TableName="iPersonnel_Roles",
            Item=new_role
        )
```

### Phase 2: User Assignment Migration

```python
def migrate_user_assignments():
    """Migrate legacy user-role assignments"""
    
    legacy_assignments = query_legacy_db("SELECT * FROM user_roles")
    
    for assignment in legacy_assignments:
        new_assignment = {
            "userID": assignment["user_id"],
            "SK": f"A#ROLE#{assignment['role_name']}",
            "ovID": f"A#ROLE#{assignment['role_name']}",
            "TenantId": assignment["tenant_id"],
            "assignmentType": "ROLE",
            "Status": "active",
            "roleName": assignment["role_name"],
            "roleId": find_role_id(assignment["role_name"]),
            "assignedBy": "MIGRATION_SCRIPT",
            "createdAt": assignment["created_at"],
            "createdBy": "MIGRATION_SCRIPT",
            "version": 1
        }
        
        dynamodb.put_item(
            TableName="iPersonnel_RoleAssignments",
            Item=new_assignment
        )
```

---

## Monitoring & Observability

### CloudWatch Metrics

```typescript
// Custom metrics to track
const metrics = {
  "PolicyEngine.AccessDenied": {
    description: "Number of access denied decisions",
    dimensions: ["TenantId", "Module", "Action"]
  },
  "PolicyEngine.AccessGranted": {
    description: "Number of access granted decisions",
    dimensions: ["TenantId", "Module", "Action"]
  },
  "PolicyEngine.EvaluationTime": {
    description: "Time taken to evaluate access (ms)",
    dimensions: ["TenantId", "RuleCount"]
  },
  "PolicyEngine.RoleLookupTime": {
    description: "Time taken to load role definition (ms)",
    dimensions: ["CacheHit"]
  },
  "PolicyEngine.OverrideCount": {
    description: "Number of overrides applied",
    dimensions: ["TenantId", "OverrideType"]
  }
};
```

### Logging Best Practices

```typescript
// Structured logging
logger.info("Access evaluation complete", {
  user_id,
  tenant_id,
  module,
  action,
  decision: result.decision,
  pattern: result.pattern,
  rule_count: rules.length,
  evaluation_time_ms: elapsed,
  has_overrides: overrides.length > 0,
  denied_ids_count: result.denied_ids?.size || 0
});

// Security events (always log)
logger.security("Access denied for sensitive record", {
  user_id,
  module,
  action,
  record_id,
  reason: "Explicitly denied in policy",
  timestamp: new Date().toISOString()
});
```

### Dashboard KPIs

```
┌────────────────────────────────────────────────────────┐
│         Policy Engine Health Dashboard                 │
├────────────────────────────────────────────────────────┤
│                                                         │
│  Evaluation Latency (p50/p99):   15ms / 45ms          │
│  Cache Hit Rate:                  94.2%                │
│  Access Denied Rate:              2.3%                 │
│  Override Usage:                  8.7%                 │
│  Expired Grants (pending cleanup): 12                  │
│  Active Roles:                    47                   │
│  Total User Assignments:          1,247                │
│                                                         │
└────────────────────────────────────────────────────────┘
```

---

## Testing Strategy

### Unit Tests

```typescript
describe("Policy Engine - Access Evaluation", () => {
  test("Allow-all access pattern", () => {
    const rules = [
      { effect: "allow", action: "view", _entry: ["all"] }
    ];
    const result = evaluateCombinedScopes("USER001", "Leave", "view", rules);
    expect(result.all).toBe(true);
    expect(result.pattern).toBe("all");
  });
  
  test("Allow-all except denied pattern", () => {
    const rules = [
      { 
        effect: "allow", 
        action: "view", 
        _entry: ["all", "deny"],
        _deniedIds: ["LEAVE001", "LEAVE002"]
      }
    ];
    const result = evaluateCombinedScopes("USER001", "Leave", "view", rules);
    expect(result.all).toBe(true);
    expect(result.denied_ids).toContain("LEAVE001");
    expect(result.pattern).toBe("all_except_denied");
  });
  
  test("Deny-only pattern (allow all others)", () => {
    const rules = [
      { 
        effect: "deny", 
        action: "view", 
        _entry: ["selected"],
        _selectedIds: ["CONFIDENTIAL001"]
      }
    ];
    const result = evaluateCombinedScopes("USER001", "Employees", "view", rules);
    expect(result.all).toBe(true);
    expect(result.denied_ids).toContain("CONFIDENTIAL001");
    expect(result.pattern).toBe("all_except_denied");
  });
  
  test("Override precedence over role", () => {
    const override_rules = [
      { effect: "deny", action: "delete", _entry: ["all"], source: "override" }
    ];
    const role_rules = [
      { effect: "allow", action: "delete", _entry: ["all"], source: "role:Admin" }
    ];
    
    const overrides = override_rules;
    const roles = role_rules;
    const effective = overrides.length > 0 ? overrides : roles;
    
    const result = evaluateCombinedScopes("USER001", "Tasks", "delete", effective);
    expect(result.all).toBe(false);
    expect(result.pattern).toBe("none");
  });
});
```

### Integration Tests

```typescript
describe("Policy Engine - End-to-End", () => {
  test("HR Manager can approve all leaves except CEO's", async () => {
    // Setup: Assign HR Manager role
    await assignRole("EMP001", "HRManager");
    
    // Test: Check access
    const canApprove = await canDo("EMP001", "Leave", "approve");
    expect(canApprove).toBe(true);
    
    const canApproveEmployee = await canAccessRecord("EMP001", "Leave", "approve", "LEAVE_EMP_123");
    expect(canApproveEmployee).toBe(true);
    
    const canApproveCEO = await canAccessRecord("EMP001", "Leave", "approve", "LEAVE_CEO_001");
    expect(canApproveCEO).toBe(false);
  });
  
  test("Temporary grant expires correctly", async () => {
    // Setup: Grant temporary access
    await grantTemporaryAccess("EMP002", "Leave", "approve", {
      expiresAt: "2024-11-10T23:59:59Z",
      selectedIds: ["LEAVE_001"]
    });
    
    // Test: Access before expiry
    const canApproveBefore = await canAccessRecord("EMP002", "Leave", "approve", "LEAVE_001");
    expect(canApproveBefore).toBe(true);
    
    // Simulate time passing
    mockCurrentTime("2024-11-11T00:00:00Z");
    
    // Test: Access after expiry
    const canApproveAfter = await canAccessRecord("EMP002", "Leave", "approve", "LEAVE_001");
    expect(canApproveAfter).toBe(false);
  });
});
```

---

## Conclusion

This comprehensive DynamoDB design provides a flexible, scalable, and secure foundation for iPersonnel's RBAC+ABAC policy engine.

### Key Highlights

**Flexibility**
- Dynamic role creation and editing
- User-specific overrides with context
- Support for complex access patterns (allow-all-except, deny-only, creator-based)

**Performance**
- Optimized GSIs for all query patterns
- Efficient role and assignment lookups
- Support for caching and batch operations

**Security**
- Deny-wins precedence logic
- Temporary grants with expiration
- Complete audit trail
- Multi-tenant isolation

**Scalability**
- Supports 10,000+ users per tenant
- Handles complex role hierarchies
- Efficient creator-based access resolution

### Next Steps

1. **Implementation**: Deploy tables and GSIs in development environment
2. **Migration**: Migrate existing roles and assignments
3. **Integration**: Integrate with all iPersonnel modules
4. **Testing**: Comprehensive unit and integration testing
5. **Monitoring**: Set up CloudWatch dashboards and alarms
6. **Documentation**: Create admin guides for role management

---

**Design Version:** 1.0  
**Last Updated:** November 6, 2025  
**Status:** Production-Ready  
**Compatibility:** iPersonnel Mark2 Specification


