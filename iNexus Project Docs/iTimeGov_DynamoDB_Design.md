# iTimeGov: Comprehensive Multi-Tenant Hybrid DynamoDB Design

## Design Principles

### Multi-Tenancy Strategy
- **Hybrid Approach**: Pool model for operational data with tenant isolation at partition key level
- **Tenant Isolation**: Use `TENANT#<tenant_id>` prefix for all partition keys
- **Data Segregation**: Compliance and audit data with enhanced security
- **Cross-Tenant Queries**: Prevented by design through partition key constraints
- **Immutable Audit Trail**: Write-once, read-many pattern for compliance

### Key Design Decisions
1. **Single-Table Design** for governance entities (Policies, Rules, Workflows)
2. **Separate Tables** for time-series data (Time Entries, Audit Logs, Events)
3. **Immutable Audit Trail** with cryptographic verification
4. **Time-Based Partitioning** for time entries and logs
5. **Composite Sort Keys** for temporal and hierarchical queries
6. **TTL for Temporary Data** (draft entries, temporary approvals)
7. **Compliance-First Design** with complete traceability

---

## Table of Contents
1. [Core Tables Overview](#core-tables-overview)
2. [Table 1: Governance Hub Table](#table-1-governance-hub-table)
3. [Table 2: Time Tracking Table](#table-2-time-tracking-table)
4. [Table 3: Policy & Compliance Table](#table-3-policy--compliance-table)
5. [Table 4: Workflow & Approvals Table](#table-4-workflow--approvals-table)
6. [Table 5: Audit & Compliance Log Table](#table-5-audit--compliance-log-table)
7. [Table 6: Schedule & Calendar Table](#table-6-schedule--calendar-table)
8. [Table 7: Reports & Analytics Table](#table-7-reports--analytics-table)
9. [Access Patterns Summary](#access-patterns-summary)
10. [Multi-Tenancy Implementation](#multi-tenancy-implementation)
11. [Capacity Planning & Optimization](#capacity-planning-optimization)

---

## Core Tables Overview

```
┌────────────────────────────────────────────────────────────────┐
│                    iTimeGov Tables                              │
├────────────────────────────────────────────────────────────────┤
│ 1. GovernanceHubTable                                          │
│    - Organizations, Departments, Business Units                │
│    - Users, Roles, Permissions, Access Control                │
│    - Policies, Rules, Regulations                              │
│    - Compliance Requirements, Standards                        │
│                                                                 │
│ 2. TimeTrackingTable (High Volume)                            │
│    - Time Entries, Timesheets                                  │
│    - Project Time, Task Time, Activity Time                    │
│    - Billable vs Non-Billable Hours                           │
│    - Time-Off, Breaks, Overtime                                │
│                                                                 │
│ 3. PolicyComplianceTable                                       │
│    - Policy Definitions, Versions                              │
│    - Compliance Checks, Validations                            │
│    - Violations, Exceptions, Waivers                           │
│    - Regulatory Requirements, Mappings                         │
│                                                                 │
│ 4. WorkflowApprovalsTable                                      │
│    - Approval Workflows, Stages                                │
│    - Approval Requests, Decisions                              │
│    - Delegation, Escalation Rules                              │
│    - SLA Tracking, Notifications                               │
│                                                                 │
│ 5. AuditComplianceLogTable (Immutable)                        │
│    - All System Actions                                        │
│    - Data Changes, Access Events                               │
│    - Compliance Events, Policy Violations                      │
│    - Cryptographic Chain for Integrity                         │
│                                                                 │
│ 6. ScheduleCalendarTable                                       │
│    - Work Schedules, Shifts, Rosters                           │
│    - Holidays, Blackout Dates                                  │
│    - Resource Availability, Capacity                           │
│    - Time Zone Management                                      │
│                                                                 │
│ 7. ReportsAnalyticsTable                                       │
│    - Pre-aggregated Metrics                                    │
│    - Time Analytics, Utilization                               │
│    - Compliance Dashboards                                     │
│    - Trend Analysis, Forecasting                               │
└────────────────────────────────────────────────────────────────┘
```

---

## Table 1: Governance Hub Table

### Table Configuration
- **Table Name**: `iTimeGov_GovernanceHub`
- **Billing Mode**: PAY_PER_REQUEST (On-Demand)
- **Point-in-Time Recovery**: Enabled
- **Encryption**: Customer-managed KMS keys (compliance data)
- **Backup**: Automated daily backups with 35-day retention

### Primary Key Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `PK` | String | Partition Key: `TENANT#<tenant_id>#<ENTITY_TYPE>#<entity_id>` |
| `SK` | String | Sort Key: `VERSION#<version>#<timestamp>` or `<RELATIONSHIP>#<related_id>` |

### Attributes

```typescript
{
  PK: string;              // Partition Key
  SK: string;              // Sort Key
  EntityType: string;      // ORG, DEPT, USER, ROLE, POLICY, RULE, STANDARD
  TenantId: string;
  EntityId: string;
  Version: number;         // Version control for policies
  Status: string;          // DRAFT, ACTIVE, INACTIVE, ARCHIVED, DEPRECATED
  EffectiveFrom: string;   // ISO 8601 date
  EffectiveTo: string;     // ISO 8601 date (null for current)
  CreatedAt: string;
  UpdatedAt: string;
  CreatedBy: string;
  UpdatedBy: string;
  ApprovedBy?: string;
  ApprovedAt?: string;
  Data: object;            // Entity-specific data (polymorphic)
  Metadata: {
    tags: string[];
    classification: string; // PUBLIC, INTERNAL, CONFIDENTIAL, RESTRICTED
    retentionPeriod: number;
    complianceReferences: string[];
  };
  Checksum: string;        // SHA-256 hash for integrity
}
```

### Entity-Specific Data Structures

#### Organization/Department Data
```json
{
  "Data": {
    "orgId": "ORG001",
    "name": "Acme Corporation",
    "type": "LEGAL_ENTITY",
    "legalName": "Acme Corporation Inc.",
    "taxId": "12-3456789",
    "registrationNumber": "REG-123456",
    "industry": "Technology",
    "jurisdictions": ["US", "CA", "EU"],
    "headquarters": {
      "address": "123 Main St",
      "city": "San Francisco",
      "state": "CA",
      "country": "USA",
      "timezone": "America/Los_Angeles"
    },
    "fiscalYearStart": "01-01",
    "defaultCurrency": "USD",
    "governanceStructure": {
      "ceo": "USER001",
      "cfo": "USER002",
      "complianceOfficer": "USER003",
      "dataProtectionOfficer": "USER004"
    },
    "certifications": [
      {
        "type": "ISO27001",
        "issuedDate": "2023-01-01",
        "expiryDate": "2026-01-01",
        "certificateUrl": "https://..."
      }
    ]
  }
}
```

#### User with Governance Roles
```json
{
  "Data": {
    "userId": "USER001",
    "employeeId": "EMP001",
    "firstName": "John",
    "lastName": "Doe",
    "email": "john.doe@acme.com",
    "title": "Compliance Manager",
    "department": "Legal & Compliance",
    "manager": "USER002",
    "governanceRoles": [
      {
        "role": "COMPLIANCE_OFFICER",
        "scope": "GLOBAL",
        "assignedDate": "2024-01-01",
        "certifications": ["CISA", "CRISC"]
      },
      {
        "role": "DATA_STEWARD",
        "scope": "DEPARTMENT",
        "departmentId": "DEPT001"
      }
    ],
    "accessLevel": "PRIVILEGED",
    "securityClearance": "SECRET",
    "backgroundCheckDate": "2023-12-01",
    "trainingCompleted": [
      {
        "course": "GDPR Compliance",
        "completedDate": "2024-01-15",
        "expiryDate": "2025-01-15"
      }
    ]
  }
}
```

#### Policy Definition
```json
{
  "Data": {
    "policyId": "POL001",
    "policyName": "Time Entry Policy",
    "policyType": "TIME_TRACKING",
    "description": "Guidelines for time entry submission and approval",
    "version": 2,
    "effectiveFrom": "2024-01-01",
    "effectiveTo": null,
    "owner": "USER003",
    "approvers": ["USER001", "USER002"],
    "scope": {
      "applicability": "ALL_EMPLOYEES",
      "departments": [],
      "locations": [],
      "employeeTypes": ["FULL_TIME", "PART_TIME"]
    },
    "rules": [
      {
        "ruleId": "RULE001",
        "description": "Time entries must be submitted within 7 days",
        "condition": "timeEntry.submittedDate - timeEntry.workDate <= 7 days",
        "action": "REJECT",
        "severity": "CRITICAL"
      },
      {
        "ruleId": "RULE002",
        "description": "Daily hours cannot exceed 12 hours",
        "condition": "SUM(timeEntry.hours) <= 12",
        "action": "FLAG",
        "severity": "HIGH"
      }
    ],
    "violations": {
      "autoReject": true,
      "requireJustification": true,
      "escalateTo": "USER001"
    },
    "complianceFrameworks": ["SOX", "FLSA", "DCAA"],
    "auditFrequency": "QUARTERLY",
    "reviewDate": "2024-12-31"
  }
}
```

#### Access Control Policy
```json
{
  "Data": {
    "policyId": "ACP001",
    "policyName": "Data Access Control Policy",
    "policyType": "ACCESS_CONTROL",
    "accessRules": [
      {
        "resource": "TIME_ENTRIES",
        "principal": "ROLE:EMPLOYEE",
        "permissions": ["READ:OWN", "WRITE:OWN", "DELETE:OWN_DRAFT"],
        "conditions": {
          "timeConstraint": "workDate >= currentDate - 30 days",
          "statusConstraint": "status IN ['DRAFT', 'SUBMITTED']"
        }
      },
      {
        "resource": "TIME_ENTRIES",
        "principal": "ROLE:MANAGER",
        "permissions": ["READ:TEAM", "APPROVE:TEAM", "REJECT:TEAM"],
        "conditions": {
          "hierarchyConstraint": "employee.reportingChain CONTAINS currentUser"
        }
      },
      {
        "resource": "AUDIT_LOGS",
        "principal": "ROLE:AUDITOR",
        "permissions": ["READ:ALL"],
        "conditions": {
          "auditTrailOnly": true,
          "noModification": true
        }
      }
    ],
    "segregationOfDuties": [
      {
        "incompatibleRoles": ["TIMEKEEPER", "APPROVER"],
        "reason": "Prevent self-approval"
      }
    ]
  }
}
```

### Global Secondary Indexes

#### GSI1: Entity Type Index
```
GSI1PK: TENANT#<tenant_id>#<ENTITY_TYPE>
GSI1SK: <STATUS>#<EFFECTIVE_FROM>#<entity_id>
Purpose: Query all entities of a type (with effective date filtering)
```

#### GSI2: Policy Version Index
```
GSI2PK: TENANT#<tenant_id>#POLICY#<policy_id>
GSI2SK: VERSION#<version>#<timestamp>
Purpose: Query all versions of a policy
```

#### GSI3: User Roles Index
```
GSI3PK: TENANT#<tenant_id>#USER#<user_id>#ROLES
GSI3SK: <ROLE_TYPE>#<assigned_date>
Purpose: Query all roles assigned to a user
```

#### GSI4: Compliance Framework Index
```
GSI4PK: TENANT#<tenant_id>#FRAMEWORK#<framework>
GSI4SK: <ENTITY_TYPE>#<entity_id>
Purpose: Query entities by compliance framework (SOX, GDPR, etc.)
```

#### GSI5: Expiry Index
```
GSI5PK: TENANT#<tenant_id>#EXPIRY#<YYYYMM>
GSI5SK: <EFFECTIVE_TO>#<entity_id>
Purpose: Query expiring policies, certifications, etc.
```

### Access Patterns

| # | Access Pattern | Key Used | Query Type |
|---|----------------|----------|------------|
| AP1 | Get organization details | PK=TENANT#T1#ORG#ORG001 | Query |
| AP2 | Get active policies | GSI1: PK=TENANT#T1#POLICY, SK begins_with ACTIVE | Query |
| AP3 | Get policy versions | GSI2: PK=TENANT#T1#POLICY#POL001 | Query |
| AP4 | Get user governance roles | GSI3: PK=TENANT#T1#USER#U123#ROLES | Query |
| AP5 | Get SOX-related policies | GSI4: PK=TENANT#T1#FRAMEWORK#SOX | Query |
| AP6 | Get expiring certifications | GSI5: PK=TENANT#T1#EXPIRY#202402 | Query |
| AP7 | Get org hierarchy | PK query + recursive | Query |
| AP8 | Validate user access | PK query + evaluate rules | Query + Logic |

### Item Examples

#### Active Policy
```json
{
  "PK": "TENANT#T001#POLICY#POL001",
  "SK": "VERSION#2#2024-01-01T00:00:00Z",
  "EntityType": "POLICY",
  "TenantId": "T001",
  "EntityId": "POL001",
  "Version": 2,
  "Status": "ACTIVE",
  "EffectiveFrom": "2024-01-01",
  "EffectiveTo": null,
  "CreatedAt": "2023-12-15T00:00:00Z",
  "UpdatedAt": "2024-01-01T00:00:00Z",
  "CreatedBy": "USER003",
  "ApprovedBy": "USER001",
  "ApprovedAt": "2023-12-20T00:00:00Z",
  "Data": { /* Policy data */ },
  "Metadata": {
    "tags": ["time-tracking", "compliance", "mandatory"],
    "classification": "INTERNAL",
    "retentionPeriod": 2555,
    "complianceReferences": ["SOX-404", "FLSA-Section7"]
  },
  "Checksum": "sha256:abc123...",
  "GSI1PK": "TENANT#T001#POLICY",
  "GSI1SK": "ACTIVE#2024-01-01#POL001",
  "GSI2PK": "TENANT#T001#POLICY#POL001",
  "GSI2SK": "VERSION#2#2024-01-01T00:00:00Z",
  "GSI4PK": "TENANT#T001#FRAMEWORK#SOX",
  "GSI4SK": "POLICY#POL001"
}
```

---

## Table 2: Time Tracking Table

### Table Configuration
- **Table Name**: `iTimeGov_TimeTracking`
- **Billing Mode**: PROVISIONED with Auto-Scaling (high, predictable volume)
- **Stream**: Enabled (for real-time analytics and compliance checks)
- **TTL Enabled**: Optional (for draft entries older than 30 days)

### Primary Key Structure (Time-Based Partitioning)

| Attribute | Type | Description |
|-----------|------|-------------|
| `PK` | String | `TENANT#<tenant_id>#USER#<user_id>#<YYYYMM>` |
| `SK` | String | `TIME#<YYYYMMDD>#<entry_id>` |

### Attributes

```typescript
{
  PK: string;              // Partition Key (monthly partitions)
  SK: string;              // Sort Key
  TenantId: string;
  UserId: string;
  EntryId: string;
  WorkDate: string;        // YYYY-MM-DD
  StartTime?: string;      // HH:MM:SS
  EndTime?: string;        // HH:MM:SS
  TotalHours: number;
  RegularHours: number;
  OvertimeHours: number;
  DoubleTimeHours: number;
  BreakHours: number;
  ProjectId?: string;
  ProjectName?: string;
  TaskId?: string;
  TaskName?: string;
  ActivityCode: string;
  Description: string;
  LocationType: string;    // OFFICE, REMOTE, CLIENT_SITE, FIELD
  Location?: {
    latitude?: number;
    longitude?: number;
    address?: string;
  };
  IsBillable: boolean;
  BillableRate?: number;
  Currency: string;
  CostCenter: string;
  DepartmentId: string;
  ClientId?: string;
  ManagerId: string;
  Status: string;          // DRAFT, SUBMITTED, APPROVED, REJECTED, LOCKED
  SubmittedAt?: string;
  ApprovedBy?: string;
  ApprovedAt?: string;
  RejectedBy?: string;
  RejectedAt?: string;
  RejectionReason?: string;
  LockDate?: string;       // After this date, cannot be modified
  PolicyViolations: Array<{
    policyId: string;
    ruleId: string;
    severity: string;
    description: string;
    overrideBy?: string;
    overrideReason?: string;
  }>;
  Attachments: Array<{
    fileId: string;
    fileName: string;
    fileType: string;
    uploadedAt: string;
  }>;
  Metadata: {
    entryMethod: string;   // MANUAL, TIMER, MOBILE, API, IMPORT
    deviceInfo?: object;
    ipAddress?: string;
    editHistory?: Array<{
      editedBy: string;
      editedAt: string;
      changes: object;
    }>;
  };
  CreatedAt: string;
  UpdatedAt: string;
  Version: number;         // Optimistic locking
  Checksum: string;        // For data integrity
  TTL?: number;            // For draft entries
}
```

### Global Secondary Indexes

#### GSI1: Project Time Index
```
GSI1PK: TENANT#<tenant_id>#PROJECT#<project_id>#<YYYYMM>
GSI1SK: <WORK_DATE>#<user_id>#<entry_id>
Purpose: Query all time entries for a project
```

#### GSI2: Department Time Index
```
GSI2PK: TENANT#<tenant_id>#DEPT#<dept_id>#<YYYYMM>
GSI2SK: <WORK_DATE>#<user_id>
Purpose: Query department time entries
```

#### GSI3: Approval Queue Index
```
GSI3PK: TENANT#<tenant_id>#APPROVER#<manager_id>
GSI3SK: <STATUS>#<SUBMITTED_AT>
Purpose: Manager's approval queue
```

#### GSI4: Billable Time Index
```
GSI4PK: TENANT#<tenant_id>#CLIENT#<client_id>#<YYYYMM>
GSI4SK: <WORK_DATE>#<user_id>
Purpose: Client billable hours reporting
```

#### GSI5: Policy Violation Index
```
GSI5PK: TENANT#<tenant_id>#VIOLATIONS#<YYYYMM>
GSI5SK: <SEVERITY>#<work_date>#<entry_id>
Purpose: Query policy violations for compliance review
```

### Access Patterns

| # | Access Pattern | Key Used | Query Type |
|---|----------------|----------|------------|
| AP1 | Get user's time entries for month | PK=TENANT#T1#USER#U123#202401 | Query |
| AP2 | Get user's time for specific date | PK=TENANT#T1#USER#U123#202401, SK begins_with TIME#20240115 | Query |
| AP3 | Get project time entries | GSI1: PK=TENANT#T1#PROJECT#P001#202401 | Query |
| AP4 | Get department time summary | GSI2: PK=TENANT#T1#DEPT#D001#202401 | Query |
| AP5 | Get manager approval queue | GSI3: PK=TENANT#T1#APPROVER#M123, SK begins_with SUBMITTED | Query |
| AP6 | Get client billable hours | GSI4: PK=TENANT#T1#CLIENT#C001#202401 | Query |
| AP7 | Get policy violations | GSI5: PK=TENANT#T1#VIOLATIONS#202401 | Query |
| AP8 | Get timesheet for week | PK query with date range | Query |
| AP9 | Calculate overtime | PK query + aggregation | Query + Compute |
| AP10 | Validate time entry | PK query + policy check | Query + Validation |

### Item Examples

#### Approved Time Entry
```json
{
  "PK": "TENANT#T001#USER#USER001#202401",
  "SK": "TIME#20240115#TE001",
  "TenantId": "T001",
  "UserId": "USER001",
  "EntryId": "TE001",
  "WorkDate": "2024-01-15",
  "StartTime": "09:00:00",
  "EndTime": "17:30:00",
  "TotalHours": 8.0,
  "RegularHours": 8.0,
  "OvertimeHours": 0,
  "BreakHours": 0.5,
  "ProjectId": "PROJ001",
  "ProjectName": "Website Redesign",
  "TaskId": "TASK123",
  "TaskName": "Frontend Development",
  "ActivityCode": "DEV-FE",
  "Description": "Implemented responsive navigation component",
  "LocationType": "REMOTE",
  "IsBillable": true,
  "BillableRate": 150.00,
  "Currency": "USD",
  "CostCenter": "CC-ENG-001",
  "DepartmentId": "DEPT001",
  "ClientId": "CLIENT001",
  "ManagerId": "USER100",
  "Status": "APPROVED",
  "SubmittedAt": "2024-01-15T18:00:00Z",
  "ApprovedBy": "USER100",
  "ApprovedAt": "2024-01-16T09:00:00Z",
  "PolicyViolations": [],
  "Metadata": {
    "entryMethod": "WEB",
    "deviceInfo": {
      "browser": "Chrome",
      "os": "macOS"
    },
    "ipAddress": "192.168.1.100"
  },
  "CreatedAt": "2024-01-15T17:00:00Z",
  "UpdatedAt": "2024-01-16T09:00:00Z",
  "Version": 2,
  "Checksum": "sha256:def456...",
  "GSI1PK": "TENANT#T001#PROJECT#PROJ001#202401",
  "GSI1SK": "2024-01-15#USER001#TE001",
  "GSI2PK": "TENANT#T001#DEPT#DEPT001#202401",
  "GSI2SK": "2024-01-15#USER001",
  "GSI4PK": "TENANT#T001#CLIENT#CLIENT001#202401",
  "GSI4SK": "2024-01-15#USER001"
}
```

#### Time Entry with Policy Violation
```json
{
  "PK": "TENANT#T001#USER#USER002#202401",
  "SK": "TIME#20240110#TE002",
  "TenantId": "T001",
  "UserId": "USER002",
  "EntryId": "TE002",
  "WorkDate": "2024-01-10",
  "TotalHours": 14.0,
  "RegularHours": 8.0,
  "OvertimeHours": 6.0,
  "Status": "SUBMITTED",
  "SubmittedAt": "2024-01-23T18:00:00Z",
  "PolicyViolations": [
    {
      "policyId": "POL001",
      "ruleId": "RULE001",
      "severity": "CRITICAL",
      "description": "Time entry submitted 13 days after work date (exceeds 7-day limit)"
    },
    {
      "policyId": "POL001",
      "ruleId": "RULE002",
      "severity": "HIGH",
      "description": "Daily hours (14.0) exceeds maximum limit of 12 hours"
    }
  ],
  "GSI3PK": "TENANT#T001#APPROVER#USER100",
  "GSI3SK": "SUBMITTED#2024-01-23T18:00:00Z",
  "GSI5PK": "TENANT#T001#VIOLATIONS#202401",
  "GSI5SK": "CRITICAL#2024-01-10#TE002"
}
```

#### Weekly Timesheet Summary
```json
{
  "PK": "TENANT#T001#USER#USER001#202401",
  "SK": "TIME#WEEK#2024-W03#SUMMARY",
  "TenantId": "T001",
  "UserId": "USER001",
  "WeekNumber": "2024-W03",
  "StartDate": "2024-01-15",
  "EndDate": "2024-01-21",
  "TotalHours": 40.0,
  "RegularHours": 40.0,
  "OvertimeHours": 0,
  "Status": "APPROVED",
  "EntryCount": 5,
  "BillableHours": 32.0,
  "NonBillableHours": 8.0,
  "ProjectBreakdown": {
    "PROJ001": 24.0,
    "PROJ002": 8.0,
    "INTERNAL": 8.0
  }
}
```

---

## Table 3: Policy & Compliance Table

### Table Configuration
- **Table Name**: `iTimeGov_PolicyCompliance`
- **Billing Mode**: PAY_PER_REQUEST
- **Point-in-Time Recovery**: Enabled

### Primary Key Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `PK` | String | `TENANT#<tenant_id>#POLICY#<policy_id>` or `COMPLIANCE#<check_id>` |
| `SK` | String | `CHECK#<timestamp>` or `VIOLATION#<violation_id>` |

### Attributes

```typescript
{
  PK: string;
  SK: string;
  TenantId: string;
  CheckType: string;       // POLICY_VALIDATION, COMPLIANCE_AUDIT, RULE_CHECK
  CheckId: string;
  ExecutedAt: string;
  ExecutedBy: string;      // USER or SYSTEM
  TargetEntity: {
    type: string;          // TIME_ENTRY, USER, PROJECT, DEPARTMENT
    id: string;
  };
  PolicyId: string;
  PolicyVersion: number;
  CheckResult: string;     // PASSED, FAILED, WARNING, EXCEPTION
  ViolationsFound: number;
  Violations: Array<{
    violationId: string;
    ruleId: string;
    ruleName: string;
    severity: string;
    description: string;
    actualValue: any;
    expectedValue: any;
    context: object;
  }>;
  Exceptions: Array<{
    exceptionId: string;
    grantedBy: string;
    grantedAt: string;
    reason: string;
    expiresAt: string;
  }>;
  RemediationActions: Array<{
    action: string;
    assignedTo: string;
    dueDate: string;
    status: string;
    completedAt?: string;
  }>;
  ComplianceScore: number; // 0-100
  Metadata: {
    framework: string[];
    checkDuration: number;
    itemsChecked: number;
  };
}
```

### Global Secondary Indexes

#### GSI1: Compliance Status Index
```
GSI1PK: TENANT#<tenant_id>#COMPLIANCE#<YYYYMM>
GSI1SK: <CHECK_RESULT>#<executed_at>
Purpose: Query compliance checks by result
```

#### GSI2: Policy Violations Index
```
GSI2PK: TENANT#<tenant_id>#POLICY#<policy_id>#VIOLATIONS
GSI2SK: <SEVERITY>#<timestamp>
Purpose: Query all violations for a policy
```

#### GSI3: User Compliance Index
```
GSI3PK: TENANT#<tenant_id>#USER#<user_id>#COMPLIANCE
GSI3SK: <CHECK_RESULT>#<executed_at>
Purpose: Query user's compliance history
```

### Access Patterns

| # | Access Pattern | Key Used | Query Type |
|---|----------------|----------|------------|
| AP1 | Get policy compliance checks | PK=TENANT#T1#POLICY#POL001 | Query |
| AP2 | Get failed compliance checks | GSI1: PK=TENANT#T1#COMPLIANCE#202401, SK begins_with FAILED | Query |
| AP3 | Get policy violations | GSI2: PK=TENANT#T1#POLICY#POL001#VIOLATIONS | Query |
| AP4 | Get user compliance score | GSI3: PK=TENANT#T1#USER#U123#COMPLIANCE | Query |
| AP5 | Get critical violations | GSI2 query + filter on severity | Query + Filter |

### Item Example

```json
{
  "PK": "TENANT#T001#POLICY#POL001",
  "SK": "CHECK#2024-01-15T10:00:00Z#CHK001",
  "TenantId": "T001",
  "CheckType": "POLICY_VALIDATION",
  "CheckId": "CHK001",
  "ExecutedAt": "2024-01-15T10:00:00Z",
  "ExecutedBy": "SYSTEM",
  "TargetEntity": {
    "type": "TIME_ENTRY",
    "id": "TE002"
  },
  "PolicyId": "POL001",
  "PolicyVersion": 2,
  "CheckResult": "FAILED",
  "ViolationsFound": 2,
  "Violations": [
    {
      "violationId": "VIO001",
      "ruleId": "RULE001",
      "ruleName": "Time Entry Submission Window",
      "severity": "CRITICAL",
      "description": "Time entry submitted beyond 7-day limit",
      "actualValue": "13 days",
      "expectedValue": "<= 7 days",
      "context": {
        "workDate": "2024-01-10",
        "submittedDate": "2024-01-23"
      }
    }
  ],
  "RemediationActions": [
    {
      "action": "REQUIRE_MANAGER_APPROVAL",
      "assignedTo": "USER100",
      "dueDate": "2024-01-24",
      "status": "PENDING"
    }
  ],
  "ComplianceScore": 45,
  "GSI1PK": "TENANT#T001#COMPLIANCE#202401",
  "GSI1SK": "FAILED#2024-01-15T10:00:00Z",
  "GSI2PK": "TENANT#T001#POLICY#POL001#VIOLATIONS",
  "GSI2SK": "CRITICAL#2024-01-15T10:00:00Z"
}
```

---

## Table 4: Workflow & Approvals Table

### Table Configuration
- **Table Name**: `iTimeGov_Workflow`
- **Billing Mode**: PAY_PER_REQUEST

### Primary Key Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `PK` | String | `TENANT#<tenant_id>#WORKFLOW#<workflow_id>` |
| `SK` | String | `INSTANCE#<instance_id>#<timestamp>` or `STAGE#<stage_number>` |

### Attributes

```typescript
{
  PK: string;
  SK: string;
  TenantId: string;
  WorkflowId: string;
  WorkflowName: string;
  WorkflowType: string;    // TIME_APPROVAL, POLICY_EXCEPTION, COMPLIANCE_ESCALATION
  InstanceId: string;
  RequestType: string;
  RequesterId: string;
  RequesterName: string;
  TargetEntity: {
    type: string;
    id: string;
    data: object;
  };
  CurrentStage: number;
  TotalStages: number;
  Status: string;          // PENDING, IN_PROGRESS, APPROVED, REJECTED, CANCELLED, ESCALATED
  Priority: string;        // LOW, MEDIUM, HIGH, URGENT
  CreatedAt: string;
  UpdatedAt: string;
  DueDate: string;
  SLA: {
    responseTime: number;  // hours
    resolutionTime: number;
    warningThreshold: number;
    breached: boolean;
    breachedAt?: string;
  };
  Stages: Array<{
    stageNumber: number;
    stageName: string;
    stageType: string;     // APPROVAL, REVIEW, VALIDATION, NOTIFICATION
    assignedTo: string[];  // User IDs or Role IDs
    assignmentType: string; // ANY, ALL, SEQUENTIAL
    status: string;
    startedAt?: string;
    completedAt?: string;
    decision?: string;
    decidedBy?: string;
    comments?: string;
    attachments?: string[];
  }>;
  ApprovalChain: Array<{
    approverId: string;
    approverName: string;
    level: number;
    status: string;
    actionDate?: string;
    decision?: string;
    comments?: string;
    timeToDecision?: number;
  }>;
  EscalationRules: {
    enabled: boolean;
    escalateAfterHours: number;
    escalateTo: string[];
    maxEscalations: number;
    currentEscalationLevel: number;
  };
  Notifications: {
    sent: Array<{
      recipient: string;
      channel: string;
      sentAt: string;
      status: string;
    }>;
  };
  Metadata: {
    tags: string[];
    department: string;
    costImpact?: number;
    complianceRequired: boolean;
  };
}
```

### Global Secondary Indexes

#### GSI1: Approval Queue Index
```
GSI1PK: TENANT#<tenant_id>#APPROVER#<approver_id>
GSI1SK: <STATUS>#<PRIORITY>#<created_at>
Purpose: User's approval queue (prioritized)
```

#### GSI2: Workflow Status Index
```
GSI2PK: TENANT#<tenant_id>#STATUS#<status>
GSI2SK: <WORKFLOW_TYPE>#<created_at>
Purpose: Query workflows by status
```

#### GSI3: SLA Breach Index
```
GSI3PK: TENANT#<tenant_id>#SLA#BREACHED
GSI3SK: <breached_at>
Purpose: Query SLA-breached workflows
```

#### GSI4: Requester Workflow Index
```
GSI4PK: TENANT#<tenant_id>#REQUESTER#<requester_id>
GSI4SK: <STATUS>#<created_at>
Purpose: Query workflows created by a user
```

### Access Patterns

| # | Access Pattern | Key Used | Query Type |
|---|----------------|----------|------------|
| AP1 | Get workflow details | PK=TENANT#T1#WORKFLOW#WF001 | Query |
| AP2 | Get user's approval queue | GSI1: PK=TENANT#T1#APPROVER#U123, SK begins_with PENDING | Query |
| AP3 | Get pending workflows | GSI2: PK=TENANT#T1#STATUS#PENDING | Query |
| AP4 | Get SLA-breached workflows | GSI3: PK=TENANT#T1#SLA#BREACHED | Query |
| AP5 | Get user's submitted requests | GSI4: PK=TENANT#T1#REQUESTER#U123 | Query |
| AP6 | Get urgent approvals | GSI1 query + priority filter | Query + Filter |

### Item Examples

#### Time Approval Workflow
```json
{
  "PK": "TENANT#T001#WORKFLOW#WF001",
  "SK": "INSTANCE#INST001#2024-01-16T09:00:00Z",
  "TenantId": "T001",
  "WorkflowId": "WF001",
  "WorkflowName": "Weekly Timesheet Approval",
  "WorkflowType": "TIME_APPROVAL",
  "InstanceId": "INST001",
  "RequestType": "TIMESHEET_APPROVAL",
  "RequesterId": "USER001",
  "RequesterName": "John Doe",
  "TargetEntity": {
    "type": "TIMESHEET",
    "id": "TS_USER001_2024W03",
    "data": {
      "weekNumber": "2024-W03",
      "totalHours": 40.0,
      "entryCount": 5
    }
  },
  "CurrentStage": 1,
  "TotalStages": 2,
  "Status": "PENDING",
  "Priority": "MEDIUM",
  "CreatedAt": "2024-01-16T09:00:00Z",
  "DueDate": "2024-01-18T17:00:00Z",
  "SLA": {
    "responseTime": 24,
    "resolutionTime": 48,
    "warningThreshold": 36,
    "breached": false
  },
  "Stages": [
    {
      "stageNumber": 1,
      "stageName": "Manager Approval",
      "stageType": "APPROVAL",
      "assignedTo": ["USER100"],
      "assignmentType": "ANY",
      "status": "PENDING",
      "startedAt": "2024-01-16T09:00:00Z"
    },
    {
      "stageNumber": 2,
      "stageName": "Final Review",
      "stageType": "REVIEW",
      "assignedTo": ["ROLE_HR_MANAGER"],
      "assignmentType": "ANY",
      "status": "NOT_STARTED"
    }
  ],
  "ApprovalChain": [
    {
      "approverId": "USER100",
      "approverName": "Manager Smith",
      "level": 1,
      "status": "PENDING"
    }
  ],
  "EscalationRules": {
    "enabled": true,
    "escalateAfterHours": 48,
    "escalateTo": ["USER200"],
    "maxEscalations": 2,
    "currentEscalationLevel": 0
  },
  "GSI1PK": "TENANT#T001#APPROVER#USER100",
  "GSI1SK": "PENDING#MEDIUM#2024-01-16T09:00:00Z",
  "GSI2PK": "TENANT#T001#STATUS#PENDING",
  "GSI2SK": "TIME_APPROVAL#2024-01-16T09:00:00Z",
  "GSI4PK": "TENANT#T001#REQUESTER#USER001",
  "GSI4SK": "PENDING#2024-01-16T09:00:00Z"
}
```

#### Policy Exception Workflow
```json
{
  "PK": "TENANT#T001#WORKFLOW#WF002",
  "SK": "INSTANCE#INST002#2024-01-23T18:00:00Z",
  "WorkflowType": "POLICY_EXCEPTION",
  "RequestType": "POLICY_OVERRIDE_REQUEST",
  "TargetEntity": {
    "type": "TIME_ENTRY",
    "id": "TE002",
    "data": {
      "violation": "Late submission (13 days)",
      "reason": "System outage during submission window"
    }
  },
  "Priority": "HIGH",
  "Status": "IN_PROGRESS",
  "CurrentStage": 2,
  "Stages": [
    {
      "stageNumber": 1,
      "stageName": "Manager Review",
      "status": "APPROVED",
      "completedAt": "2024-01-23T19:00:00Z",
      "decidedBy": "USER100",
      "decision": "APPROVED",
      "comments": "Valid reason, system was down"
    },
    {
      "stageNumber": 2,
      "stageName": "Compliance Officer Approval",
      "assignedTo": ["ROLE_COMPLIANCE_OFFICER"],
      "status": "PENDING",
      "startedAt": "2024-01-23T19:00:00Z"
    }
  ]
}
```

---

## Table 5: Audit & Compliance Log Table

### Table Configuration
- **Table Name**: `iTimeGov_AuditLog`
- **Billing Mode**: PROVISIONED (high, constant write volume)
- **Stream**: Enabled (for SIEM integration)
- **TTL Enabled**: Based on retention policy (7+ years for compliance)
- **Encryption**: Customer-managed KMS with key rotation
- **Immutable**: Write-once, read-many (WORM) pattern
- **Backup**: Automated daily backups with cross-region replication

### Primary Key Structure (Write Sharding)

| Attribute | Type | Description |
|-----------|------|-------------|
| `PK` | String | `TENANT#<tenant_id>#AUDIT#<YYYYMMDD>#<shard>` |
| `SK` | String | `LOG#<timestamp>#<sequence>#<log_id>` |

### Attributes

```typescript
{
  PK: string;              // Partition Key (sharded by date)
  SK: string;              // Sort Key (timestamp + sequence for ordering)
  TenantId: string;
  LogId: string;           // UUID
  Timestamp: string;       // ISO 8601 with microseconds
  SequenceNumber: number;  // For ordering events at same timestamp
  EventType: string;       // CREATE, READ, UPDATE, DELETE, LOGIN, LOGOUT, etc.
  EventCategory: string;   // AUTHENTICATION, DATA_ACCESS, DATA_CHANGE, POLICY, COMPLIANCE
  Severity: string;        // INFO, WARNING, ERROR, CRITICAL
  Actor: {
    userId: string;
    userName: string;
    email: string;
    role: string;
    ipAddress: string;
    userAgent: string;
    sessionId: string;
    impersonatedBy?: string;
  };
  Target: {
    resourceType: string;  // TIME_ENTRY, USER, POLICY, WORKFLOW
    resourceId: string;
    resourceName?: string;
  };
  Action: string;          // Detailed action description
  Result: string;          // SUCCESS, FAILURE, PARTIAL
  Changes: {
    before?: object;       // State before change
    after?: object;        // State after change
    diff?: object;         // Computed differences
  };
  Context: {
    correlationId: string; // For tracing related events
    requestId: string;
    applicationId: string;
    serviceVersion: string;
    geo: {
      country: string;
      region: string;
      city: string;
    };
  };
  ComplianceMetadata: {
    frameworks: string[];  // SOX, GDPR, HIPAA, etc.
    dataClassification: string;
    retentionPeriod: number;
    legalHold: boolean;
  };
  PreviousLogHash?: string; // Hash of previous log entry (blockchain-style)
  CurrentLogHash: string;   // SHA-256 hash of this entry
  Signature?: string;       // Digital signature for integrity
  TTL: number;              // Unix timestamp for retention
  IsImmutable: boolean;     // Always true
  CreatedAt: string;        // Same as Timestamp (for clarity)
}
```

### Global Secondary Indexes

#### GSI1: User Activity Index
```
GSI1PK: TENANT#<tenant_id>#USER#<user_id>#ACTIVITY
GSI1SK: <YYYY-MM-DD>#<timestamp>
Purpose: Query all activities by a user
```

#### GSI2: Resource Audit Trail Index
```
GSI2PK: TENANT#<tenant_id>#RESOURCE#<resource_type>#<resource_id>
GSI2SK: <timestamp>
Purpose: Complete audit trail for a specific resource
```

#### GSI3: Event Type Index
```
GSI3PK: TENANT#<tenant_id>#EVENT#<event_type>#<YYYYMMDD>
GSI3SK: <timestamp>
Purpose: Query events by type (logins, data changes, etc.)
```

#### GSI4: Compliance Framework Index
```
GSI4PK: TENANT#<tenant_id>#FRAMEWORK#<framework>#<YYYYMM>
GSI4SK: <timestamp>
Purpose: Query audit logs for specific compliance framework
```

#### GSI5: Critical Events Index
```
GSI5PK: TENANT#<tenant_id>#SEVERITY#CRITICAL#<YYYYMMDD>
GSI5SK: <timestamp>
Purpose: Query critical security/compliance events
```

### Access Patterns

| # | Access Pattern | Key Used | Query Type |
|---|----------------|----------|------------|
| AP1 | Get audit logs for date | PK=TENANT#T1#AUDIT#20240115#0-9 (parallel) | Query |
| AP2 | Get user activity history | GSI1: PK=TENANT#T1#USER#U123#ACTIVITY | Query |
| AP3 | Get resource audit trail | GSI2: PK=TENANT#T1#RESOURCE#TIME_ENTRY#TE001 | Query |
| AP4 | Get login events | GSI3: PK=TENANT#T1#EVENT#LOGIN#20240115 | Query |
| AP5 | Get SOX compliance logs | GSI4: PK=TENANT#T1#FRAMEWORK#SOX#202401 | Query |
| AP6 | Get critical events | GSI5: PK=TENANT#T1#SEVERITY#CRITICAL#20240115 | Query |
| AP7 | Verify log integrity | Query + verify hash chain | Query + Validation |
| AP8 | Search audit logs | OpenSearch via stream | Full-text search |

### Immutable Log Pattern

```typescript
// Write-once pattern with cryptographic chain
async function writeAuditLog(tenantId: string, logEntry: AuditLog) {
  // Get previous log hash for chain
  const previousLog = await getLatestAuditLog(tenantId);
  const previousHash = previousLog?.CurrentLogHash || 'GENESIS';
  
  // Calculate current hash
  const logData = JSON.stringify({
    ...logEntry,
    PreviousLogHash: previousHash
  });
  const currentHash = crypto.createHash('sha256').update(logData).digest('hex');
  
  // Add hash and signature
  const finalEntry = {
    ...logEntry,
    PreviousLogHash: previousHash,
    CurrentLogHash: currentHash,
    Signature: signData(logData, privateKey),
    IsImmutable: true
  };
  
  // Write to DynamoDB (no updates allowed, only inserts)
  await dynamodb.putItem({
    TableName: 'iTimeGov_AuditLog',
    Item: finalEntry,
    ConditionExpression: 'attribute_not_exists(PK)' // Prevent overwrites
  });
  
  return finalEntry;
}

// Verify log integrity
async function verifyAuditLogIntegrity(
  tenantId: string,
  startDate: string,
  endDate: string
): Promise<boolean> {
  const logs = await getAuditLogsForDateRange(tenantId, startDate, endDate);
  
  for (let i = 1; i < logs.length; i++) {
    const currentLog = logs[i];
    const previousLog = logs[i - 1];
    
    // Verify hash chain
    if (currentLog.PreviousLogHash !== previousLog.CurrentLogHash) {
      return false;
    }
    
    // Verify current hash
    const expectedHash = calculateHash(currentLog);
    if (currentLog.CurrentLogHash !== expectedHash) {
      return false;
    }
    
    // Verify signature
    if (!verifySignature(currentLog, publicKey)) {
      return false;
    }
  }
  
  return true;
}
```

### Item Examples

#### Data Modification Audit Log
```json
{
  "PK": "TENANT#T001#AUDIT#20240115#3",
  "SK": "LOG#2024-01-15T10:30:45.123456Z#000001#LOG001",
  "TenantId": "T001",
  "LogId": "LOG001",
  "Timestamp": "2024-01-15T10:30:45.123456Z",
  "SequenceNumber": 1,
  "EventType": "UPDATE",
  "EventCategory": "DATA_CHANGE",
  "Severity": "INFO",
  "Actor": {
    "userId": "USER001",
    "userName": "John Doe",
    "email": "john.doe@acme.com",
    "role": "EMPLOYEE",
    "ipAddress": "192.168.1.100",
    "userAgent": "Mozilla/5.0...",
    "sessionId": "SESSION123"
  },
  "Target": {
    "resourceType": "TIME_ENTRY",
    "resourceId": "TE001",
    "resourceName": "Time Entry - 2024-01-15"
  },
  "Action": "Updated time entry hours",
  "Result": "SUCCESS",
  "Changes": {
    "before": {
      "totalHours": 7.5,
      "description": "Development work"
    },
    "after": {
      "totalHours": 8.0,
      "description": "Development work on navigation component"
    },
    "diff": {
      "totalHours": { "old": 7.5, "new": 8.0 },
      "description": { "old": "Development work", "new": "Development work on navigation component" }
    }
  },
  "Context": {
    "correlationId": "CORR-123",
    "requestId": "REQ-456",
    "applicationId": "iTimeGov-Web",
    "serviceVersion": "2.5.0",
    "geo": {
      "country": "US",
      "region": "CA",
      "city": "San Francisco"
    }
  },
  "ComplianceMetadata": {
    "frameworks": ["SOX", "FLSA"],
    "dataClassification": "CONFIDENTIAL",
    "retentionPeriod": 2555,
    "legalHold": false
  },
  "PreviousLogHash": "sha256:abc123...",
  "CurrentLogHash": "sha256:def456...",
  "Signature": "RSA-SHA256:ghi789...",
  "TTL": 1799529600,
  "IsImmutable": true,
  "CreatedAt": "2024-01-15T10:30:45.123456Z",
  "GSI1PK": "TENANT#T001#USER#USER001#ACTIVITY",
  "GSI1SK": "2024-01-15#2024-01-15T10:30:45.123456Z",
  "GSI2PK": "TENANT#T001#RESOURCE#TIME_ENTRY#TE001",
  "GSI2SK": "2024-01-15T10:30:45.123456Z",
  "GSI4PK": "TENANT#T001#FRAMEWORK#SOX#202401",
  "GSI4SK": "2024-01-15T10:30:45.123456Z"
}
```

#### Failed Login Attempt
```json
{
  "PK": "TENANT#T001#AUDIT#20240115#5",
  "SK": "LOG#2024-01-15T08:15:30.000000Z#000123#LOG002",
  "LogId": "LOG002",
  "Timestamp": "2024-01-15T08:15:30.000000Z",
  "SequenceNumber": 123,
  "EventType": "LOGIN_FAILED",
  "EventCategory": "AUTHENTICATION",
  "Severity": "WARNING",
  "Actor": {
    "userId": "UNKNOWN",
    "userName": "admin",
    "email": "admin@fake.com",
    "ipAddress": "203.0.113.42",
    "userAgent": "curl/7.68.0",
    "sessionId": null
  },
  "Action": "Failed login attempt - Invalid credentials",
  "Result": "FAILURE",
  "Context": {
    "correlationId": "CORR-789",
    "requestId": "REQ-ABC",
    "attemptNumber": 3,
    "accountLocked": false
  },
  "ComplianceMetadata": {
    "frameworks": ["SOX", "GDPR"],
    "dataClassification": "CONFIDENTIAL",
    "retentionPeriod": 2555,
    "legalHold": false
  },
  "PreviousLogHash": "sha256:prev123...",
  "CurrentLogHash": "sha256:curr456...",
  "IsImmutable": true,
  "GSI3PK": "TENANT#T001#EVENT#LOGIN_FAILED#20240115",
  "GSI3SK": "2024-01-15T08:15:30.000000Z",
  "GSI5PK": "TENANT#T001#SEVERITY#WARNING#20240115",
  "GSI5SK": "2024-01-15T08:15:30.000000Z"
}
```

#### Policy Violation Event
```json
{
  "PK": "TENANT#T001#AUDIT#20240123#7",
  "SK": "LOG#2024-01-23T18:00:00.000000Z#000567#LOG003",
  "LogId": "LOG003",
  "EventType": "POLICY_VIOLATION",
  "EventCategory": "COMPLIANCE",
  "Severity": "CRITICAL",
  "Actor": {
    "userId": "USER002",
    "userName": "Jane Smith",
    "email": "jane.smith@acme.com",
    "role": "EMPLOYEE"
  },
  "Target": {
    "resourceType": "TIME_ENTRY",
    "resourceId": "TE002"
  },
  "Action": "Time entry submitted with critical policy violations",
  "Result": "FLAGGED",
  "Changes": {
    "after": {
      "violations": [
        {
          "policy": "POL001",
          "rule": "RULE001",
          "severity": "CRITICAL",
          "description": "Late submission (13 days)"
        }
      ]
    }
  },
  "ComplianceMetadata": {
    "frameworks": ["SOX", "DCAA"],
    "dataClassification": "CONFIDENTIAL",
    "retentionPeriod": 2555,
    "legalHold": true
  },
  "IsImmutable": true,
  "GSI3PK": "TENANT#T001#EVENT#POLICY_VIOLATION#20240123",
  "GSI3SK": "2024-01-23T18:00:00.000000Z",
  "GSI4PK": "TENANT#T001#FRAMEWORK#SOX#202401",
  "GSI4SK": "2024-01-23T18:00:00.000000Z",
  "GSI5PK": "TENANT#T001#SEVERITY#CRITICAL#20240123",
  "GSI5SK": "2024-01-23T18:00:00.000000Z"
}
```

---

## Table 6: Schedule & Calendar Table

### Table Configuration
- **Table Name**: `iTimeGov_Schedule`
- **Billing Mode**: PAY_PER_REQUEST

### Primary Key Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `PK` | String | `TENANT#<tenant_id>#<ENTITY_TYPE>#<entity_id>` |
| `SK` | String | `SCHEDULE#<YYYY-MM-DD>` or `EVENT#<event_type>#<date>` |

### Attributes

```typescript
{
  PK: string;
  SK: string;
  TenantId: string;
  EntityType: string;      // USER, DEPARTMENT, PROJECT, ORGANIZATION
  EntityId: string;
  ScheduleType: string;    // WORK_SCHEDULE, SHIFT, HOLIDAY, BLACKOUT, CAPACITY
  Date: string;            // YYYY-MM-DD
  DayOfWeek: number;       // 0-6
  WeekNumber: string;      // YYYY-Wnn
  IsWorkingDay: boolean;
  IsHoliday: boolean;
  HolidayName?: string;
  WorkSchedule: {
    startTime: string;     // HH:MM
    endTime: string;       // HH:MM
    breakMinutes: number;
    totalWorkMinutes: number;
    shiftType: string;     // REGULAR, NIGHT, WEEKEND, FLEXIBLE
    location: string;
  };
  Capacity: {
    plannedHours: number;
    availableHours: number;
    bookedHours: number;
    utilizationPercent: number;
  };
  Exceptions: Array<{
    type: string;          // TIME_OFF, TRAINING, MEETING, UNAVAILABLE
    startTime: string;
    endTime: string;
    reason: string;
  }>;
  TimeZone: string;
  RecurrenceRule?: {
    frequency: string;     // DAILY, WEEKLY, MONTHLY, YEARLY
    interval: number;
    endDate?: string;
    exceptions?: string[];
  };
  Metadata: {
    source: string;        // MANUAL, IMPORTED, CALCULATED, INTEGRATION
    lastUpdated: string;
    updatedBy: string;
  };
}
```

### Global Secondary Indexes

#### GSI1: Date Range Index
```
GSI1PK: TENANT#<tenant_id>#SCHEDULE#<YYYYMM>
GSI1SK: <DATE>#<entity_type>#<entity_id>
Purpose: Query all schedules for a month
```

#### GSI2: Holiday Index
```
GSI2PK: TENANT#<tenant_id>#HOLIDAYS#<YYYY>
GSI2SK: <DATE>
Purpose: Query all holidays for a year
```

#### GSI3: Capacity Planning Index
```
GSI3PK: TENANT#<tenant_id>#CAPACITY#<DATE>
GSI3SK: <ENTITY_TYPE>#<entity_id>
Purpose: Capacity planning and resource allocation
```

### Access Patterns

| # | Access Pattern | Key Used | Query Type |
|---|----------------|----------|------------|
| AP1 | Get user's schedule for month | PK=TENANT#T1#USER#U123, SK begins_with SCHEDULE#2024-01 | Query |
| AP2 | Get all schedules for month | GSI1: PK=TENANT#T1#SCHEDULE#202401 | Query |
| AP3 | Get holidays for year | GSI2: PK=TENANT#T1#HOLIDAYS#2024 | Query |
| AP4 | Get capacity for date | GSI3: PK=TENANT#T1#CAPACITY#2024-01-15 | Query |
| AP5 | Check if working day | PK + SK query | Query |

### Item Examples

#### User Work Schedule
```json
{
  "PK": "TENANT#T001#USER#USER001",
  "SK": "SCHEDULE#2024-01-15",
  "TenantId": "T001",
  "EntityType": "USER",
  "EntityId": "USER001",
  "ScheduleType": "WORK_SCHEDULE",
  "Date": "2024-01-15",
  "DayOfWeek": 1,
  "WeekNumber": "2024-W03",
  "IsWorkingDay": true,
  "IsHoliday": false,
  "WorkSchedule": {
    "startTime": "09:00",
    "endTime": "17:30",
    "breakMinutes": 60,
    "totalWorkMinutes": 450,
    "shiftType": "REGULAR",
    "location": "OFFICE"
  },
  "Capacity": {
    "plannedHours": 7.5,
    "availableHours": 7.5,
    "bookedHours": 0,
    "utilizationPercent": 0
  },
  "TimeZone": "America/Los_Angeles",
  "GSI1PK": "TENANT#T001#SCHEDULE#202401",
  "GSI1SK": "2024-01-15#USER#USER001"
}
```

#### Holiday
```json
{
  "PK": "TENANT#T001#ORGANIZATION#ORG001",
  "SK": "SCHEDULE#2024-12-25",
  "ScheduleType": "HOLIDAY",
  "Date": "2024-12-25",
  "IsWorkingDay": false,
  "IsHoliday": true,
  "HolidayName": "Christmas Day",
  "TimeZone": "America/Los_Angeles",
  "RecurrenceRule": {
    "frequency": "YEARLY",
    "interval": 1
  },
  "GSI2PK": "TENANT#T001#HOLIDAYS#2024",
  "GSI2SK": "2024-12-25"
}
```

---

## Table 7: Reports & Analytics Table

### Table Configuration
- **Table Name**: `iTimeGov_Analytics`
- **Billing Mode**: PAY_PER_REQUEST
- **Purpose**: Pre-aggregated metrics and materialized views

### Primary Key Structure

| Attribute | Type | Description |
|-----------|------|-------------|
| `PK` | String | `TENANT#<tenant_id>#METRIC#<metric_type>#<entity_id>` |
| `SK` | String | `PERIOD#<period_type>#<YYYY-MM-DD>` |

### Attributes

```typescript
{
  PK: string;
  SK: string;
  TenantId: string;
  MetricType: string;      // TIME_UTILIZATION, COMPLIANCE_SCORE, PRODUCTIVITY
  EntityType: string;      // USER, DEPARTMENT, PROJECT, ORGANIZATION
  EntityId: string;
  PeriodType: string;      // DAILY, WEEKLY, MONTHLY, QUARTERLY, YEARLY
  PeriodStart: string;
  PeriodEnd: string;
  Metrics: {
    // Time metrics
    totalHours?: number;
    regularHours?: number;
    overtimeHours?: number;
    billableHours?: number;
    nonBillableHours?: number;
    utilizationRate?: number;
    
    // Compliance metrics
    complianceScore?: number;
    policyViolations?: number;
    criticalViolations?: number;
    exceptionsGranted?: number;
    
    // Workflow metrics
    pendingApprovals?: number;
    approvalTime?: number;
    slaBreaches?: number;
    
    // Productivity metrics
    tasksCompleted?: number;
    projectHours?: object;  // { projectId: hours }
    activityBreakdown?: object;
  };
  Trends: {
    previousPeriod: object;
    percentageChange: object;
    movingAverage: object;
  };
  CalculatedAt: string;
  DataQuality: {
    completeness: number;  // 0-100
    accuracy: number;
    timeliness: number;
  };
}
```

### Global Secondary Indexes

#### GSI1: Period Analytics Index
```
GSI1PK: TENANT#<tenant_id>#ANALYTICS#<period_type>#<YYYYMM>
GSI1SK: <METRIC_TYPE>#<entity_type>#<entity_id>
Purpose: Query all analytics for a period
```

#### GSI2: Entity Performance Index
```
GSI2PK: TENANT#<tenant_id>#ENTITY#<entity_type>#<entity_id>
GSI2SK: <PERIOD_TYPE>#<period_start>
Purpose: Query entity performance over time
```

### Access Patterns

| # | Access Pattern | Key Used | Query Type |
|---|----------------|----------|------------|
| AP1 | Get user time utilization | PK=TENANT#T1#METRIC#TIME_UTILIZATION#U123 | Query |
| AP2 | Get monthly analytics | GSI1: PK=TENANT#T1#ANALYTICS#MONTHLY#202401 | Query |
| AP3 | Get dept performance trend | GSI2: PK=TENANT#T1#ENTITY#DEPT#D001 | Query |
| AP4 | Get compliance dashboard | Multiple PK queries | Parallel queries |

### Item Example

```json
{
  "PK": "TENANT#T001#METRIC#TIME_UTILIZATION#USER001",
  "SK": "PERIOD#MONTHLY#2024-01-01",
  "TenantId": "T001",
  "MetricType": "TIME_UTILIZATION",
  "EntityType": "USER",
  "EntityId": "USER001",
  "PeriodType": "MONTHLY",
  "PeriodStart": "2024-01-01",
  "PeriodEnd": "2024-01-31",
  "Metrics": {
    "totalHours": 168.0,
    "regularHours": 160.0,
    "overtimeHours": 8.0,
    "billableHours": 140.0,
    "nonBillableHours": 28.0,
    "utilizationRate": 83.3,
    "projectHours": {
      "PROJ001": 80.0,
      "PROJ002": 60.0,
      "INTERNAL": 28.0
    }
  },
  "Trends": {
    "previousPeriod": {
      "totalHours": 160.0,
      "utilizationRate": 80.0
    },
    "percentageChange": {
      "totalHours": 5.0,
      "utilizationRate": 4.1
    }
  },
  "CalculatedAt": "2024-02-01T00:00:00Z",
  "DataQuality": {
    "completeness": 100,
    "accuracy": 98,
    "timeliness": 95
  },
  "GSI1PK": "TENANT#T001#ANALYTICS#MONTHLY#202401",
  "GSI1SK": "TIME_UTILIZATION#USER#USER001"
}
```

---

## Access Patterns Summary

### Cross-Table Access Patterns

| # | Use Case | Tables Involved | Strategy |
|---|----------|----------------|----------|
| AP1 | Submit timesheet | TimeTracking, PolicyCompliance, Workflow | Transaction pattern |
| AP2 | Approve timesheet | Workflow, TimeTracking, AuditLog | Multi-table update |
| AP3 | Compliance dashboard | PolicyCompliance, AuditLog, Analytics | Parallel queries + aggregation |
| AP4 | User activity report | TimeTracking, AuditLog, Schedule | Time-range queries |
| AP5 | Policy enforcement | GovernanceHub, PolicyCompliance, TimeTracking | Rule evaluation |
| AP6 | Capacity planning | Schedule, TimeTracking, Analytics | Forecast calculation |
| AP7 | Audit investigation | AuditLog, TimeTracking, Workflow | Correlation analysis |
| AP8 | Compliance certification | All tables | Comprehensive audit |

---

## Multi-Tenancy Implementation

### Tenant Isolation

#### 1. Partition Key Prefixing
All partition keys include `TENANT#<tenant_id>` prefix.

```typescript
class TenantContext {
  constructor(private tenantId: string, private userId: string) {
    this.validateTenant();
  }
  
  private validateTenant() {
    if (!this.tenantId) {
      throw new Error('Tenant ID required');
    }
  }
  
  buildPK(entityType: string, entityId: string): string {
    return `TENANT#${this.tenantId}#${entityType}#${entityId}`;
  }
  
  async validateAccess(pk: string): Promise<boolean> {
    // Verify tenant match
    if (!pk.startsWith(`TENANT#${this.tenantId}#`)) {
      await this.auditUnauthorizedAccess(pk);
      return false;
    }
    
    // Verify user permissions
    const hasPermission = await this.checkUserPermissions(pk);
    if (!hasPermission) {
      await this.auditUnauthorizedAccess(pk);
      return false;
    }
    
    return true;
  }
  
  private async auditUnauthorizedAccess(pk: string) {
    await writeAuditLog({
      eventType: 'UNAUTHORIZED_ACCESS_ATTEMPT',
      severity: 'CRITICAL',
      userId: this.userId,
      targetResource: pk
    });
  }
}
```

#### 2. IAM Policy for Tenant Isolation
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
        "arn:aws:dynamodb:*:*:table/iTimeGov_*",
        "arn:aws:dynamodb:*:*:table/iTimeGov_*/index/*"
      ],
      "Condition": {
        "ForAllValues:StringLike": {
          "dynamodb:LeadingKeys": ["TENANT#${aws:PrincipalTag/TenantId}#*"]
        }
      }
    },
    {
      "Effect": "Deny",
      "Action": [
        "dynamodb:DeleteItem",
        "dynamodb:BatchWriteItem"
      ],
      "Resource": "arn:aws:dynamodb:*:*:table/iTimeGov_AuditLog"
    }
  ]
}
```

#### 3. Data Encryption and Key Management
```typescript
// Tenant-specific KMS keys for enhanced isolation
async function encryptSensitiveData(
  tenantId: string,
  data: object
): Promise<string> {
  const kmsClient = new KMSClient();
  const keyId = await getTenantKMSKey(tenantId);
  
  const encryptedData = await kmsClient.encrypt({
    KeyId: keyId,
    Plaintext: JSON.stringify(data),
    EncryptionContext: {
      TenantId: tenantId,
      Purpose: 'DATA_ENCRYPTION'
    }
  });
  
  return encryptedData.CiphertextBlob.toString('base64');
}
```

### Tenant Configuration

```json
{
  "PK": "TENANT#T001#CONFIG",
  "SK": "METADATA",
  "TenantId": "T001",
  "TenantName": "Acme Corporation",
  "Status": "ACTIVE",
  "Subscription": {
    "plan": "ENTERPRISE",
    "maxUsers": 10000,
    "features": [
      "ADVANCED_COMPLIANCE",
      "CUSTOM_POLICIES",
      "API_ACCESS",
      "AUDIT_LOGS",
      "CUSTOM_REPORTS",
      "MULTI_REGION"
    ],
    "startDate": "2024-01-01",
    "renewalDate": "2025-01-01",
    "billingCycle": "ANNUAL"
  },
  "ComplianceSettings": {
    "frameworks": ["SOX", "FLSA", "DCAA", "GDPR"],
    "auditRetentionYears": 7,
    "dataResidency": "US",
    "encryptionRequired": true,
    "mfaRequired": true,
    "passwordPolicy": {
      "minLength": 12,
      "requireUppercase": true,
      "requireLowercase": true,
      "requireNumbers": true,
      "requireSpecialChars": true,
      "expiryDays": 90
    },
    "sessionPolicy": {
      "maxSessionDuration": 480,
      "inactivityTimeout": 30,
      "concurrentSessionsAllowed": 1
    }
  },
  "GovernanceSettings": {
    "timeEntry": {
      "submissionWindowDays": 7,
      "maxDailyHours": 12,
      "maxWeeklyHours": 60,
      "requireProjectCode": true,
      "requireTaskCode": true,
      "requireDescription": true,
      "minDescriptionLength": 10,
      "allowFutureEntries": false,
      "allowBackdating": true,
      "backdatingLimitDays": 30
    },
    "approval": {
      "defaultApprovalLevels": 2,
      "autoApprovalThreshold": 0,
      "escalationHours": 48,
      "reminderIntervalHours": 24,
      "allowDelegation": true,
      "allowBulkApproval": true
    },
    "policy": {
      "enforceStrictCompliance": true,
      "allowPolicyExceptions": true,
      "exceptionRequiresApproval": true,
      "autoRejectViolations": false,
      "violationNotifications": true
    }
  },
  "IntegrationSettings": {
    "erp": {
      "provider": "SAP",
      "enabled": true,
      "syncFrequency": "HOURLY"
    },
    "payroll": {
      "provider": "ADP",
      "enabled": true,
      "syncFrequency": "WEEKLY"
    },
    "projectManagement": {
      "provider": "JIRA",
      "enabled": true,
      "syncFrequency": "REAL_TIME"
    }
  },
  "Limits": {
    "maxTimeEntriesPerDay": 20,
    "maxProjectsPerUser": 50,
    "maxApproversPerWorkflow": 5,
    "maxPoliciesActive": 100,
    "maxCustomRules": 500
  },
  "Branding": {
    "companyName": "Acme Corporation",
    "logoUrl": "https://cdn.example.com/logos/acme.png",
    "primaryColor": "#003366",
    "customDomain": "timegov.acme.com"
  }
}
```

---

## Capacity Planning & Optimization

### 1. Read/Write Capacity Estimation

#### GovernanceHubTable
- **Estimated Items**: 100K - 1M per tenant
- **Read Pattern**: 70% reads, 30% writes
- **Peak Load**: 2000 RCU, 600 WCU per tenant
- **Recommendation**: On-Demand

#### TimeTrackingTable (HIGH VOLUME)
- **Estimated Items**: Millions per tenant (365 days × employees × entries/day)
- **Write Pattern**: Burst writes (end of day, end of week)
- **Peak Load**: 10,000 WCU during submission windows
- **Recommendation**: Provisioned with Auto-Scaling

#### PolicyComplianceTable
- **Estimated Items**: 100K - 500K per tenant
- **Read Pattern**: 60% reads, 40% writes (validation checks)
- **Peak Load**: 3000 RCU, 2000 WCU
- **Recommendation**: On-Demand

#### WorkflowApprovalsTable
- **Estimated Items**: 50K - 200K per tenant
- **Read/Write**: Moderate, predictable
- **Peak Load**: 1500 RCU, 800 WCU
- **Recommendation**: On-Demand

#### AuditLogTable (CRITICAL - HIGH VOLUME)
- **Estimated Items**: Tens of millions per tenant
- **Write Pattern**: Continuous writes (every action logged)
- **Peak Load**: 50,000 WCU
- **Recommendation**: Provisioned (cost-effective for constant load)
- **Special**: Write sharding + immutable pattern

#### ScheduleCalendarTable
- **Estimated Items**: 365 × employees per year
- **Read Pattern**: 80% reads, 20% writes
- **Peak Load**: 1000 RCU, 300 WCU
- **Recommendation**: On-Demand

#### ReportsAnalyticsTable
- **Estimated Items**: Pre-aggregated metrics (lower volume)
- **Read Pattern**: 95% reads, 5% writes (batch calculations)
- **Peak Load**: 2000 RCU, 500 WCU
- **Recommendation**: On-Demand

### 2. Write Sharding for Audit Logs

```typescript
// 20-way sharding for audit logs (critical for compliance)
function getAuditLogShardedPK(tenantId: string, date: string): string {
  const shard = Math.floor(Math.random() * 20); // 0-19
  return `TENANT#${tenantId}#AUDIT#${date}#${shard}`;
}

// Read from all shards in parallel
async function getAuditLogsForDate(
  tenantId: string,
  date: string,
  limit: number = 1000
): Promise<AuditLog[]> {
  const queries = [];
  const shardsPerQuery = Math.ceil(limit / 20);
  
  for (let shard = 0; shard < 20; shard++) {
    const pk = `TENANT#${tenantId}#AUDIT#${date}#${shard}`;
    queries.push(
      dynamodb.query({
        KeyConditionExpression: 'PK = :pk',
        ExpressionAttributeValues: { ':pk': pk },
        ScanIndexForward: false,
        Limit: shardsPerQuery
      })
    );
  }
  
  const results = await Promise.all(queries);
  return results
    .flatMap(r => r.Items)
    .sort((a, b) => b.Timestamp.localeCompare(a.Timestamp))
    .slice(0, limit);
}
```

### 3. Cost Optimization

#### Reserved Capacity for Predictable Workloads
```typescript
// TimeTrackingTable - Reserve capacity for base load
const reservedCapacity = {
  writeCapacity: 5000, // WCU
  readCapacity: 10000, // RCU
  term: '3_YEAR',
  estimatedSavings: 0.65 // 65% vs On-Demand
};

// AuditLogTable - Reserve capacity for continuous writes
const auditReservedCapacity = {
  writeCapacity: 20000, // WCU
  readCapacity: 5000,   // RCU
  term: '1_YEAR',
  estimatedSavings: 0.50 // 50% vs On-Demand
};
```

#### Data Lifecycle Management
```typescript
// Archive old time tracking data to S3
async function archiveOldTimeData() {
  const cutoffDate = new Date();
  cutoffDate.setFullYear(cutoffDate.getFullYear() - 3); // Keep 3 years hot
  
  // Export to S3
  await dynamodb.exportTableToPointInTime({
    TableArn: 'arn:aws:dynamodb:us-east-1:123456789012:table/iTimeGov_TimeTracking',
    S3Bucket: 'itimegov-archive',
    S3Prefix: `time-tracking/${cutoffDate.getFullYear()}/`,
    ExportFormat: 'DYNAMODB_JSON'
  });
  
  // Data remains in S3 Glacier for compliance (7+ years)
  // Query via Athena when needed
}

// Audit logs - move to S3 Glacier after 1 year (keep 7 years)
async function archiveAuditLogs() {
  const cutoffDate = new Date();
  cutoffDate.setFullYear(cutoffDate.getFullYear() - 1);
  
  // Export to S3 (Glacier storage class)
  await dynamodb.exportTableToPointInTime({
    TableArn: 'arn:aws:dynamodb:us-east-1:123456789012:table/iTimeGov_AuditLog',
    S3Bucket: 'itimegov-audit-archive',
    S3Prefix: `audit/${cutoffDate.getFullYear()}/`,
    ExportFormat: 'DYNAMODB_JSON',
    S3StorageClass: 'GLACIER'
  });
}
```

### 4. Real-Time Compliance Monitoring

```typescript
// DynamoDB Stream → Lambda → Real-time policy validation
exports.handler = async (event) => {
  for (const record of event.Records) {
    if (record.eventName === 'INSERT' || record.eventName === 'MODIFY') {
      const timeEntry = unmarshall(record.dynamodb.NewImage);
      
      if (timeEntry.EntityType === 'TIME_ENTRY') {
        // Real-time policy validation
        const violations = await validateTimeEntryPolicies(timeEntry);
        
        if (violations.length > 0) {
          // Write to PolicyComplianceTable
          await recordPolicyViolations(timeEntry, violations);
          
          // Trigger notification
          await notifyComplianceOfficer(timeEntry, violations);
          
          // Auto-reject if critical
          if (violations.some(v => v.severity === 'CRITICAL')) {
            await autoRejectTimeEntry(timeEntry);
          }
        }
      }
    }
  }
};
```

### 5. Advanced Analytics Pipeline

```
┌──────────────┐
│  DynamoDB    │
│  Tables      │
└──────┬───────┘
       │
       │ Streams
       ▼
┌──────────────┐
│   Lambda     │
│  Aggregator  │
└──────┬───────┘
       │
       ├───────────────┬────────────────┐
       │               │                │
       ▼               ▼                ▼
┌──────────┐    ┌──────────┐    ┌──────────┐
│ Kinesis  │    │ Redshift │    │ S3 Data  │
│ Analytics│    │ Spectrum │    │   Lake   │
└──────────┘    └──────────┘    └──────────┘
       │               │                │
       └───────────────┴────────────────┘
                       │
                       ▼
              ┌──────────────┐
              │   QuickSight │
              │   Dashboards │
              └──────────────┘
```

### 6. Disaster Recovery

#### Multi-Region Setup
```typescript
// DynamoDB Global Tables for DR
const globalTableConfig = {
  tableName: 'iTimeGov_AuditLog',
  regions: ['us-east-1', 'us-west-2', 'eu-west-1'],
  replicationType: 'ACTIVE_ACTIVE',
  rpo: 0, // Zero Recovery Point Objective
  rto: 300 // 5 minutes Recovery Time Objective
};
```

#### Backup Strategy
```yaml
Backup:
  AuditLog:
    frequency: CONTINUOUS
    pitr: 35_DAYS
    snapshots: DAILY
    retention: 7_YEARS
    crossRegion: true
  
  TimeTracking:
    frequency: DAILY
    pitr: 35_DAYS
    snapshots: WEEKLY
    retention: 3_YEARS
    crossRegion: true
  
  GovernanceHub:
    frequency: DAILY
    pitr: 35_DAYS
    snapshots: WEEKLY
    retention: INDEFINITE
    crossRegion: true
```

---

## Conclusion

This comprehensive multi-tenant DynamoDB design for iTimeGov provides:

1. **Complete Tenant Isolation**: Through partition key prefixing and IAM policies
2. **Immutable Audit Trail**: Blockchain-style cryptographic chain for compliance
3. **Policy Enforcement**: Real-time validation with automated workflows
4. **Scalability**: Write sharding for high-volume audit logs and time entries
5. **Performance**: Sub-100ms query latency with proper indexing
6. **Compliance-First**: Designed for SOX, FLSA, DCAA, GDPR, HIPAA
7. **Security**: Customer-managed KMS keys, data encryption, access controls
8. **Cost Efficiency**: Strategic capacity planning and archival policies
9. **Disaster Recovery**: Multi-region setup with continuous backups

The design supports all major iTimeGov modules:
- **Time Tracking & Timesheets**: High-volume time entry management
- **Policy Management**: Version-controlled policies with approval workflows
- **Compliance Monitoring**: Real-time validation and violation tracking
- **Workflow & Approvals**: Multi-stage approval with SLA tracking
- **Immutable Audit Logs**: Complete traceability for compliance
- **Schedule Management**: Work schedules, holidays, capacity planning
- **Analytics & Reporting**: Pre-aggregated metrics and dashboards

This architecture can handle **50,000+ employees per tenant** with **millions of time entries** and **audit logs per day**, supporting **thousands of tenants** on shared infrastructure while maintaining strict compliance and data isolation requirements.

---

**Summary: All Three Products Completed**

1. **iPersonnel** - COMPLETED
2. **iConnect** - COMPLETED
3. **iTimeGov** - COMPLETED

All three comprehensive multi-tenant hybrid DynamoDB designs are now complete with detailed access patterns, capacity planning, and compliance considerations!

