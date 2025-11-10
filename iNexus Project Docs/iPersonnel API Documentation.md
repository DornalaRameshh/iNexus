# iPersonnel API Documentation

## Version 1.0 | November 6, 2025

---

## Table of Contents

1. [Overview](#overview)
2. [Authentication & Authorization](#authentication--authorization)
3. [Response Format & Error Handling](#response-format--error-handling)
4. [Master Data & Provisioning APIs](#master-data--provisioning-apis)
5. [Attendance APIs](#attendance-apis)
6. [Leave Management APIs](#leave-management-apis)
7. [Performance Management APIs](#performance-management-apis)
8. [Learning & Development APIs](#learning--development-apis)
9. [Holiday Calendar APIs](#holiday-calendar-apis)
10. [Reporting & Analytics APIs](#reporting--analytics-apis)
11. [Data Models](#data-models)
12. [Error Codes Reference](#error-codes-reference)
13. [Usage Examples](#usage-examples)

---

## Overview

### Purpose

The iPersonnel API provides programmatic access to the authoritative system of record for all people data, organizational structure, and core HR processes. It enables client applications to manage the complete employee lifecycle, attendance tracking, leave management, performance reviews, and learning initiatives.

### Base URL

```
Production: https://api.inexus.io/ipersonnel/v1
Staging: https://staging-api.inexus.io/ipersonnel/v1
Development: https://dev-api.inexus.io/ipersonnel/v1
```

### API Characteristics

- **RESTful Architecture**: Standard HTTP methods (GET, POST, PUT, PATCH, DELETE)
- **JSON Format**: All request and response bodies use JSON
- **UTF-8 Encoding**: All text data is UTF-8 encoded
- **Versioned**: API version in URL path for backwards compatibility
- **Rate Limited**: 1000 requests per minute per tenant
- **Multi-Tenant**: Tenant isolation enforced at authentication layer

### Key Features

- **Unified Access**: Single API for all HR operations
- **Real-Time Data**: Immediate consistency for critical operations
- **Role-Based Access**: Fine-grained permissions via Policy Engine
- **Audit Trail**: Complete audit logging for compliance
- **Batch Operations**: Bulk endpoints for efficient data operations
- **Webhook Support**: Event notifications for real-time integrations

---

## Authentication & Authorization

### Authentication Method

iPersonnel uses **JWT (JSON Web Tokens)** for authentication with OAuth 2.0 authorization flow.

#### Obtaining Access Token

**Endpoint:** `POST /auth/token`

**Request:**

```json
{
  "grant_type": "password",
  "username": "user@company.com",
  "password": "secure_password",
  "tenant_id": "T001"
}
```

**Response:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "refresh_token": "def50200a8f3c...",
  "user_id": "EMP001",
  "tenant_id": "T001",
  "roles": ["HR_MANAGER", "EMPLOYEE"]
}
```

#### Using Access Token

Include the access token in the `Authorization` header for all API requests:

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

#### Token Refresh

**Endpoint:** `POST /auth/refresh`

**Request:**

```json
{
  "refresh_token": "def50200a8f3c...",
  "tenant_id": "T001"
}
```

**Response:**

```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "Bearer",
  "expires_in": 3600
}
```

### Authorization Model

The API uses a hybrid **RBAC (Role-Based Access Control)** + **ABAC (Attribute-Based Access Control)** model:

- **Module-Level Permissions**: Can user access this module?
- **Action-Level Permissions**: Can user perform this action?
- **Record-Level Permissions**: Can user access this specific record?
- **Context-Based Filtering**: Permissions vary by department, location, hierarchy

#### Permission Check Response

When permission is denied, the API returns:

```json
{
  "error": {
    "code": "PERMISSION_DENIED",
    "message": "You do not have permission to perform this action",
    "details": {
      "required_permission": "Leave.approve",
      "user_permissions": ["Leave.view", "Leave.create"],
      "reason": "Missing approve permission for Leave module"
    }
  }
}
```

---

## Response Format & Error Handling

### Standard Response Format

#### Success Response

```json
{
  "success": true,
  "data": {
    // Response data
  },
  "metadata": {
    "timestamp": "2024-11-06T10:30:00Z",
    "request_id": "req_abc123",
    "tenant_id": "T001"
  }
}
```

#### Success Response with Pagination

```json
{
  "success": true,
  "data": [...],
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total_pages": 10,
    "total_count": 487,
    "has_next": true,
    "has_prev": false,
    "next_page": 2
  },
  "metadata": {
    "timestamp": "2024-11-06T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

### Error Response Format

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      // Additional error context
    },
    "trace_id": "trace_xyz789"
  },
  "metadata": {
    "timestamp": "2024-11-06T10:30:00Z",
    "request_id": "req_abc123"
  }
}
```

### HTTP Status Codes

| Status Code | Meaning | Usage |
|-------------|---------|-------|
| 200 | OK | Request succeeded |
| 201 | Created | Resource created successfully |
| 204 | No Content | Request succeeded with no response body |
| 400 | Bad Request | Invalid request parameters |
| 401 | Unauthorized | Missing or invalid authentication |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource does not exist |
| 409 | Conflict | Resource conflict (duplicate, version mismatch) |
| 422 | Unprocessable Entity | Validation failed |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server error |
| 503 | Service Unavailable | Service temporarily unavailable |

### Validation Error Format

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": {
      "validation_errors": [
        {
          "field": "email",
          "message": "Email must be a valid email address",
          "code": "INVALID_FORMAT"
        },
        {
          "field": "startDate",
          "message": "Start date must be in the future",
          "code": "INVALID_DATE"
        }
      ]
    }
  }
}
```

---

## Master Data & Provisioning APIs

### 1. Users & Employees

#### 1.1 Create Employee

Creates a new employee record in the system.

**Endpoint:** `POST /employees`

**HTTP Method:** POST

**Description:** Creates a new employee profile with core identity attributes, organizational assignment, and initial access provisioning.

**Required Permissions:** `Employees.create`

**Request Headers:**

```
Authorization: Bearer {access_token}
Content-Type: application/json
X-Tenant-ID: T001
```

**Request Body:**

```json
{
  "employeeId": "EMP001",
  "firstName": "John",
  "lastName": "Doe",
  "email": "john.doe@company.com",
  "phoneNumber": "+1234567890",
  "dateOfJoining": "2024-01-01",
  "dateOfBirth": "1990-01-01",
  "gender": "Male",
  "address": {
    "street": "123 Main St",
    "city": "San Francisco",
    "state": "CA",
    "zipCode": "94102",
    "country": "USA"
  },
  "emergencyContact": {
    "name": "Jane Doe",
    "relationship": "Spouse",
    "phone": "+1234567891"
  },
  "managerId": "EMP000",
  "departmentId": "DEPT001",
  "designation": "Senior Engineer",
  "gradeId": "GRADE_L5",
  "bandId": "BAND_E3",
  "workLocation": "San Francisco Office",
  "employmentType": "FULL_TIME",
  "probationPeriodMonths": 3
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "employeeId": "EMP001",
    "userId": "USR_abc123",
    "status": "ACTIVE",
    "firstName": "John",
    "lastName": "Doe",
    "email": "john.doe@company.com",
    "managerId": "EMP000",
    "departmentId": "DEPT001",
    "designation": "Senior Engineer",
    "gradeId": "GRADE_L5",
    "createdAt": "2024-11-06T10:30:00Z",
    "effectiveFrom": "2024-01-01"
  },
  "metadata": {
    "timestamp": "2024-11-06T10:30:00Z",
    "request_id": "req_create_emp_001"
  }
}
```

**Error Responses:**

```json
{
  "success": false,
  "error": {
    "code": "DUPLICATE_EMPLOYEE",
    "message": "Employee with this email already exists",
    "details": {
      "existing_employee_id": "EMP000",
      "email": "john.doe@company.com"
    }
  }
}
```

**Related DB Tables:**
- **MasterDataTable**: Primary employee record
- **GSI1**: Entity type index (for querying all employees)
- **GSI3**: Manager index (for reporting hierarchy)
- **GSI6**: Grade/Band index (for compensation queries)
- **GSI7**: Location index (for location-based reports)

**Validation Rules:**
- Email must be unique across active employees
- Manager ID must reference an existing active employee
- Join date cannot be in the past beyond 30 days
- Employment type must be: FULL_TIME, PART_TIME, CONTRACT, INTERN
- Probation period must be between 0-12 months

**Notes:**
- Automatically creates user account with status PENDING_ACTIVATION
- Sends welcome email with activation link
- Assigns default "Employee" role unless specified otherwise
- Triggers onboarding workflow if configured

---

#### 1.2 Get Employee by ID

Retrieves complete employee profile information.

**Endpoint:** `GET /employees/{employeeId}`

**HTTP Method:** GET

**Description:** Retrieves detailed employee information including current assignment, manager, department, and audit trail.

**Required Permissions:** `Employees.view`

**Path Parameters:**
- `employeeId` (string, required): Unique employee identifier

**Query Parameters:**
- `include_history` (boolean, optional): Include historical changes (default: false)
- `include_manager` (boolean, optional): Include manager details (default: true)
- `include_department` (boolean, optional): Include department details (default: true)

**Request Example:**

```
GET /employees/EMP001?include_history=true&include_manager=true
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "employeeId": "EMP001",
    "firstName": "John",
    "lastName": "Doe",
    "email": "john.doe@company.com",
    "phoneNumber": "+1234567890",
    "status": "ACTIVE",
    "dateOfJoining": "2024-01-01",
    "dateOfBirth": "1990-01-01",
    "gender": "Male",
    "address": {
      "street": "123 Main St",
      "city": "San Francisco",
      "state": "CA",
      "zipCode": "94102",
      "country": "USA"
    },
    "emergencyContact": {
      "name": "Jane Doe",
      "relationship": "Spouse",
      "phone": "+1234567891"
    },
    "manager": {
      "employeeId": "EMP000",
      "name": "Jane Manager",
      "email": "jane.manager@company.com",
      "designation": "Engineering Manager"
    },
    "department": {
      "departmentId": "DEPT001",
      "name": "Engineering",
      "code": "ENG",
      "headId": "EMP000"
    },
    "designation": "Senior Engineer",
    "gradeId": "GRADE_L5",
    "bandId": "BAND_E3",
    "workLocation": "San Francisco Office",
    "employmentType": "FULL_TIME",
    "probationEndDate": "2024-04-01",
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-11-06T10:30:00Z",
    "effectiveFrom": "2024-01-01",
    "effectiveTo": null,
    "history": [
      {
        "changeDate": "2024-06-01T00:00:00Z",
        "changeType": "PROMOTION",
        "changes": {
          "designation": {
            "from": "Engineer",
            "to": "Senior Engineer"
          },
          "gradeId": {
            "from": "GRADE_L4",
            "to": "GRADE_L5"
          }
        },
        "changedBy": "ADMIN001",
        "reason": "Annual promotion cycle"
      }
    ]
  },
  "metadata": {
    "timestamp": "2024-11-06T10:30:00Z",
    "request_id": "req_get_emp_001"
  }
}
```

**Error Responses:**

```json
{
  "success": false,
  "error": {
    "code": "EMPLOYEE_NOT_FOUND",
    "message": "Employee with ID EMP001 not found",
    "details": {
      "employee_id": "EMP001"
    }
  }
}
```

**Related DB Tables:**
- **MasterDataTable**: PK=TENANT#T001#USER#EMP001, SK=METADATA#<timestamp>
- **Access Pattern**: AP1 (Get user by ID)

---

#### 1.3 Update Employee

Updates employee profile information.

**Endpoint:** `PATCH /employees/{employeeId}`

**HTTP Method:** PATCH

**Description:** Updates specific fields of an employee record. Supports partial updates and maintains complete audit trail.

**Required Permissions:** `Employees.modify`

**Path Parameters:**
- `employeeId` (string, required): Unique employee identifier

**Request Body:**

```json
{
  "phoneNumber": "+1234567899",
  "address": {
    "street": "456 New Ave",
    "city": "San Francisco",
    "state": "CA",
    "zipCode": "94103",
    "country": "USA"
  },
  "designation": "Lead Engineer",
  "gradeId": "GRADE_L6",
  "effectiveFrom": "2024-12-01",
  "reason": "Promotion to Lead Engineer"
}
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "employeeId": "EMP001",
    "updatedFields": ["phoneNumber", "address", "designation", "gradeId"],
    "effectiveFrom": "2024-12-01",
    "updatedAt": "2024-11-06T10:35:00Z",
    "version": 3
  },
  "metadata": {
    "timestamp": "2024-11-06T10:35:00Z",
    "request_id": "req_update_emp_001"
  }
}
```

**Related DB Tables:**
- **MasterDataTable**: Updates record with new SK for historical tracking
- **AuditLogTable**: Logs all changes with before/after values

**Validation Rules:**
- Cannot update employeeId (immutable)
- Cannot update dateOfJoining to future date
- Cannot update manager to create circular reporting
- Grade changes require approval for salary impact

**Notes:**
- Effective dating supported for future changes
- Previous version preserved with effectiveTo date
- Triggers notification to employee and manager
- May trigger workflow for approval if grade/band changes

---

#### 1.4 List Employees

Retrieves a paginated list of employees with filtering and sorting.

**Endpoint:** `GET /employees`

**HTTP Method:** GET

**Description:** Lists all employees accessible to the authenticated user based on permissions. Supports filtering, sorting, and pagination.

**Required Permissions:** `Employees.view`

**Query Parameters:**
- `page` (integer, optional): Page number (default: 1)
- `per_page` (integer, optional): Items per page (default: 50, max: 200)
- `status` (string, optional): Filter by status (ACTIVE, ON_LEAVE, TERMINATED, SUSPENDED)
- `department_id` (string, optional): Filter by department
- `location` (string, optional): Filter by work location
- `grade_id` (string, optional): Filter by grade
- `manager_id` (string, optional): Filter by manager
- `employment_type` (string, optional): Filter by employment type
- `search` (string, optional): Search by name or email
- `sort_by` (string, optional): Sort field (default: lastName)
- `sort_order` (string, optional): Sort direction (asc, desc; default: asc)

**Request Example:**

```
GET /employees?page=1&per_page=50&department_id=DEPT001&status=ACTIVE&sort_by=dateOfJoining&sort_order=desc
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": [
    {
      "employeeId": "EMP001",
      "firstName": "John",
      "lastName": "Doe",
      "email": "john.doe@company.com",
      "designation": "Senior Engineer",
      "department": {
        "departmentId": "DEPT001",
        "name": "Engineering"
      },
      "manager": {
        "employeeId": "EMP000",
        "name": "Jane Manager"
      },
      "status": "ACTIVE",
      "dateOfJoining": "2024-01-01"
    },
    {
      "employeeId": "EMP002",
      "firstName": "Jane",
      "lastName": "Smith",
      "email": "jane.smith@company.com",
      "designation": "Engineer",
      "department": {
        "departmentId": "DEPT001",
        "name": "Engineering"
      },
      "manager": {
        "employeeId": "EMP000",
        "name": "Jane Manager"
      },
      "status": "ACTIVE",
      "dateOfJoining": "2024-02-15"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total_pages": 3,
    "total_count": 127,
    "has_next": true,
    "has_prev": false
  },
  "metadata": {
    "timestamp": "2024-11-06T10:40:00Z",
    "request_id": "req_list_emp_001",
    "applied_filters": {
      "department_id": "DEPT001",
      "status": "ACTIVE"
    }
  }
}
```

**Related DB Tables:**
- **MasterDataTable GSI1**: PK=TENANT#T001#USER, SK begins_with ACTIVE
- **Access Pattern**: AP2 (Get all employees in tenant)
- **GSI2**: For department filtering
- **GSI7**: For location filtering

**Notes:**
- Results filtered based on user's view permissions
- Search is case-insensitive partial match
- Large result sets may require cursor-based pagination

---

#### 1.5 Terminate Employee

Terminates an employee's employment.

**Endpoint:** `POST /employees/{employeeId}/terminate`

**HTTP Method:** POST

**Description:** Terminates employee's active employment, marks record as TERMINATED, and triggers offboarding workflow.

**Required Permissions:** `Employees.terminate`

**Path Parameters:**
- `employeeId` (string, required): Unique employee identifier

**Request Body:**

```json
{
  "terminationDate": "2024-12-31",
  "terminationType": "VOLUNTARY",
  "reason": "Career opportunity elsewhere",
  "lastWorkingDay": "2024-12-31",
  "exitInterviewCompleted": true,
  "assetReturnCompleted": false,
  "clearancePending": ["IT", "Finance"],
  "severanceEligible": true,
  "eligibleForRehire": true,
  "notes": "Employee leaving on good terms. Exit interview scheduled for Dec 30."
}
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "employeeId": "EMP001",
    "status": "TERMINATED",
    "terminationDate": "2024-12-31",
    "terminationType": "VOLUNTARY",
    "lastWorkingDay": "2024-12-31",
    "offboardingWorkflowId": "OB_WF_001",
    "offboardingTasks": [
      {
        "taskId": "TASK_001",
        "title": "IT Asset Return",
        "assignedTo": "IT_TEAM",
        "status": "PENDING",
        "dueDate": "2024-12-30"
      },
      {
        "taskId": "TASK_002",
        "title": "Final Payroll Processing",
        "assignedTo": "FINANCE_TEAM",
        "status": "PENDING",
        "dueDate": "2024-12-31"
      },
      {
        "taskId": "TASK_003",
        "title": "Exit Interview",
        "assignedTo": "HR_TEAM",
        "status": "COMPLETED",
        "completedDate": "2024-11-06"
      }
    ],
    "updatedAt": "2024-11-06T10:45:00Z"
  },
  "metadata": {
    "timestamp": "2024-11-06T10:45:00Z",
    "request_id": "req_term_emp_001"
  }
}
```

**Validation Rules:**
- Termination date cannot be in the past beyond 30 days
- Last working day must be <= termination date
- Cannot terminate already terminated employee
- Requires manager and HR approval for non-voluntary terminations

**Related DB Tables:**
- **MasterDataTable**: Updates status to TERMINATED with effectiveTo date
- **AuditLogTable**: Complete audit trail of termination

**Notes:**
- Automatically revokes all system access on termination date
- Triggers offboarding workflow with checklist
- Sends notifications to manager, HR, IT, and Finance
- Employee record preserved for compliance (not deleted)
- Leave balances calculated for final settlement
- Attendance records frozen

---

### 2. Organizational Structure

#### 2.1 Create Department

Creates a new department in the organizational hierarchy.

**Endpoint:** `POST /departments`

**HTTP Method:** POST

**Description:** Creates a new department with hierarchical relationship to parent department.

**Required Permissions:** `Organization.modify`

**Request Body:**

```json
{
  "departmentId": "DEPT002",
  "name": "Backend Engineering",
  "code": "BE",
  "parentDepartmentId": "DEPT001",
  "headId": "EMP010",
  "costCenter": "CC_BE_001",
  "location": "San Francisco",
  "description": "Backend engineering team responsible for APIs and services",
  "effectiveFrom": "2024-12-01"
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "departmentId": "DEPT002",
    "name": "Backend Engineering",
    "code": "BE",
    "parentDepartmentId": "DEPT001",
    "level": 2,
    "headId": "EMP010",
    "costCenter": "CC_BE_001",
    "status": "ACTIVE",
    "createdAt": "2024-11-06T10:50:00Z",
    "effectiveFrom": "2024-12-01"
  },
  "metadata": {
    "timestamp": "2024-11-06T10:50:00Z",
    "request_id": "req_create_dept_001"
  }
}
```

**Related DB Tables:**
- **MasterDataTable**: PK=TENANT#T001#ORG#DEPT002, SK=METADATA
- **GSI2**: Hierarchy index (PK=TENANT#T001#PARENT#DEPT001)

**Validation Rules:**
- Department code must be unique within tenant
- Parent department must exist and be active
- Head must be an active employee
- Cannot create circular department hierarchy

**Notes:**
- Automatically creates cost center if not provided
- Level calculated from parent department level + 1
- Triggers notification to department head
- Updates organizational chart

---

#### 2.2 Get Department Hierarchy

Retrieves complete department hierarchy tree.

**Endpoint:** `GET /departments/hierarchy`

**HTTP Method:** GET

**Description:** Returns the complete organizational department structure as a hierarchical tree starting from root departments.

**Required Permissions:** `Organization.view`

**Query Parameters:**
- `root_department_id` (string, optional): Start from specific department (default: all roots)
- `depth` (integer, optional): Maximum depth level (default: unlimited)
- `include_headcount` (boolean, optional): Include employee counts (default: true)
- `include_inactive` (boolean, optional): Include inactive departments (default: false)

**Request Example:**

```
GET /departments/hierarchy?root_department_id=DEPT001&depth=3&include_headcount=true
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "hierarchy": [
      {
        "departmentId": "DEPT001",
        "name": "Engineering",
        "code": "ENG",
        "level": 0,
        "headId": "EMP000",
        "headName": "Jane Manager",
        "headcount": 45,
        "activeEmployees": 42,
        "children": [
          {
            "departmentId": "DEPT002",
            "name": "Backend Engineering",
            "code": "BE",
            "level": 1,
            "parentDepartmentId": "DEPT001",
            "headId": "EMP010",
            "headName": "John Lead",
            "headcount": 20,
            "activeEmployees": 19,
            "children": [
              {
                "departmentId": "DEPT005",
                "name": "Platform Team",
                "code": "PLAT",
                "level": 2,
                "parentDepartmentId": "DEPT002",
                "headId": "EMP020",
                "headName": "Alice Senior",
                "headcount": 8,
                "activeEmployees": 8,
                "children": []
              },
              {
                "departmentId": "DEPT006",
                "name": "Infrastructure Team",
                "code": "INFRA",
                "level": 2,
                "parentDepartmentId": "DEPT002",
                "headId": "EMP021",
                "headName": "Bob Senior",
                "headcount": 12,
                "activeEmployees": 11,
                "children": []
              }
            ]
          },
          {
            "departmentId": "DEPT003",
            "name": "Frontend Engineering",
            "code": "FE",
            "level": 1,
            "parentDepartmentId": "DEPT001",
            "headId": "EMP011",
            "headName": "Sarah Lead",
            "headcount": 15,
            "activeEmployees": 14,
            "children": []
          },
          {
            "departmentId": "DEPT004",
            "name": "QA Engineering",
            "code": "QA",
            "level": 1,
            "parentDepartmentId": "DEPT001",
            "headId": "EMP012",
            "headName": "Mike Lead",
            "headcount": 10,
            "activeEmployees": 9,
            "children": []
          }
        ]
      }
    ],
    "totalDepartments": 6,
    "maxDepth": 2,
    "totalEmployees": 45
  },
  "metadata": {
    "timestamp": "2024-11-06T11:00:00Z",
    "request_id": "req_dept_hierarchy_001"
  }
}
```

**Related DB Tables:**
- **MasterDataTable GSI2**: Recursive queries for parent-child relationships
- **Access Pattern**: AP7 (Get org hierarchy tree)

**Notes:**
- Response cached for 5 minutes for performance
- Large hierarchies may require pagination
- Headcount includes all levels recursively

---

#### 2.3 Transfer Employee to Department

Transfers an employee to a different department.

**Endpoint:** `POST /employees/{employeeId}/transfer`

**HTTP Method:** POST

**Description:** Transfers employee to new department with effective date and maintains complete audit trail.

**Required Permissions:** `Employees.modify`

**Path Parameters:**
- `employeeId` (string, required): Employee to transfer

**Request Body:**

```json
{
  "newDepartmentId": "DEPT003",
  "newManagerId": "EMP011",
  "newDesignation": "Senior Frontend Engineer",
  "effectiveDate": "2024-12-01",
  "reason": "Team restructuring - focus shift to frontend",
  "transferType": "INTERNAL",
  "maintainCurrentGrade": true
}
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "employeeId": "EMP001",
    "transferId": "TRANS_001",
    "from": {
      "departmentId": "DEPT001",
      "departmentName": "Engineering",
      "managerId": "EMP000"
    },
    "to": {
      "departmentId": "DEPT003",
      "departmentName": "Frontend Engineering",
      "managerId": "EMP011"
    },
    "effectiveDate": "2024-12-01",
    "status": "PENDING_APPROVAL",
    "approvalRequired": true,
    "pendingApprovers": ["EMP000", "EMP011", "HR001"]
  },
  "metadata": {
    "timestamp": "2024-11-06T11:05:00Z",
    "request_id": "req_transfer_001"
  }
}
```

**Validation Rules:**
- Effective date must be in the future
- New department must exist and be active
- New manager must be in the target department
- Cannot transfer to same department
- Requires approval from both old and new managers + HR

**Related DB Tables:**
- **MasterDataTable**: Creates new record with new SK for effective date
- **GSI2**: Updates parent relationships
- **GSI3**: Updates manager relationships

**Notes:**
- Previous assignment preserved with effectiveTo date
- Triggers approval workflow
- Updates reporting hierarchy automatically
- May impact leave balances if location changes
- Access permissions updated based on new department

---

### 3. Locations & Work Sites

#### 3.1 List Locations

Retrieves all work locations.

**Endpoint:** `GET /locations`

**HTTP Method:** GET

**Description:** Lists all organizational work locations with geofencing and attendance configuration.

**Required Permissions:** `Organization.view`

**Query Parameters:**
- `status` (string, optional): Filter by status (ACTIVE, INACTIVE)
- `type` (string, optional): Filter by type (OFFICE, REMOTE, CLIENT_SITE)
- `country` (string, optional): Filter by country
- `include_config` (boolean, optional): Include attendance rules (default: true)

**Request Example:**

```
GET /locations?status=ACTIVE&type=OFFICE&include_config=true
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": [
    {
      "locationId": "LOC_SF",
      "locationName": "San Francisco Office",
      "locationCode": "SF",
      "locationType": "OFFICE",
      "status": "ACTIVE",
      "address": {
        "street": "123 Market Street",
        "city": "San Francisco",
        "state": "CA",
        "zipCode": "94102",
        "country": "USA"
      },
      "timezone": "America/Los_Angeles",
      "geoCoordinates": {
        "latitude": 37.7749,
        "longitude": -122.4194,
        "geofenceRadius": 100
      },
      "regionalCalendarIds": ["REGIONAL_CA_2025", "US_FEDERAL_2025"],
      "workingHours": {
        "weekdays": {
          "start": "09:00",
          "end": "18:00"
        },
        "weekends": ["Saturday", "Sunday"]
      },
      "attendanceRules": {
        "checkInRequired": true,
        "gpsValidationRequired": true,
        "lateArrivalGrace": 15,
        "earlyDepartureThreshold": 30
      },
      "capacity": 200,
      "currentOccupancy": 145
    },
    {
      "locationId": "LOC_MUM",
      "locationName": "Mumbai Office",
      "locationCode": "MUM",
      "locationType": "OFFICE",
      "status": "ACTIVE",
      "address": {
        "street": "Bandra Kurla Complex",
        "city": "Mumbai",
        "state": "Maharashtra",
        "zipCode": "400051",
        "country": "India"
      },
      "timezone": "Asia/Kolkata",
      "geoCoordinates": {
        "latitude": 19.0760,
        "longitude": 72.8777,
        "geofenceRadius": 100
      },
      "regionalCalendarIds": ["REGIONAL_MH_2025", "INDIA_NATIONAL_2025"],
      "workingHours": {
        "weekdays": {
          "start": "10:00",
          "end": "19:00"
        },
        "weekends": ["Saturday", "Sunday"]
      },
      "attendanceRules": {
        "checkInRequired": true,
        "gpsValidationRequired": true,
        "lateArrivalGrace": 15,
        "earlyDepartureThreshold": 30
      },
      "capacity": 150,
      "currentOccupancy": 98
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total_count": 2
  },
  "metadata": {
    "timestamp": "2024-11-06T11:10:00Z",
    "request_id": "req_locations_001"
  }
}
```

**Related DB Tables:**
- **MasterDataTable**: PK=TENANT#T001#LOCATION#<location_id>
- **GSI7**: Location index for employee queries

**Notes:**
- Geofence radius in meters
- Used for attendance GPS validation
- Regional calendars determine applicable holidays

---

### 4. Roles & Permissions

#### 4.1 List Available Roles

Retrieves all roles available in the tenant.

**Endpoint:** `GET /roles`

**HTTP Method:** GET

**Description:** Lists all role definitions with their permissions and metadata.

**Required Permissions:** `Roles.view`

**Query Parameters:**
- `status` (string, optional): Filter by status (active, inactive, archived)
- `category` (string, optional): Filter by category (HR, Finance, Operations, etc.)
- `system_roles_only` (boolean, optional): Show only system roles (default: false)
- `include_policies` (boolean, optional): Include full policy definitions (default: false)

**Request Example:**

```
GET /roles?status=active&include_policies=true
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": [
    {
      "roleId": "ROLE_HR_MGR_001",
      "roleName": "HRManager",
      "roleDisplayName": "HR Manager",
      "roleDescription": "Human Resources Manager with full access to employee data and leave approvals",
      "status": "active",
      "roleType": "CUSTOM",
      "isSystemRole": false,
      "category": "HR",
      "tags": ["hr", "manager", "leave-approval"],
      "requiresApproval": true,
      "maxAssignments": 5,
      "currentAssignments": 3,
      "inheritPolicies": false,
      "roleLevel": 0,
      "policies": {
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
        }
      },
      "createdAt": "2024-11-01T00:00:00Z",
      "updatedAt": "2024-11-01T00:00:00Z",
      "createdBy": "Admin User"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total_count": 1
  },
  "metadata": {
    "timestamp": "2024-11-06T11:15:00Z",
    "request_id": "req_roles_001"
  }
}
```

**Related DB Tables:**
- **Roles Table**: Primary role definitions
- **GSI2**: Tenant roles index (PK=TENANT#T001#ROLES)

---

#### 4.2 Assign Role to User

Assigns a role to a user.

**Endpoint:** `POST /users/{userId}/roles`

**HTTP Method:** POST

**Description:** Assigns one or more roles to a user with optional context and expiration.

**Required Permissions:** `Roles.assign`

**Path Parameters:**
- `userId` (string, required): User to assign role to

**Request Body:**

```json
{
  "roleName": "HRManager",
  "context": {
    "contextType": "MODULE",
    "module": "Leave"
  },
  "expiresAt": "2025-12-31T23:59:59Z",
  "reason": "Temporary HR manager coverage",
  "requiresApproval": true
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "assignmentId": "ASSIGN_001",
    "userId": "EMP002",
    "roleName": "HRManager",
    "roleId": "ROLE_HR_MGR_001",
    "status": "PENDING_APPROVAL",
    "context": {
      "contextType": "MODULE",
      "module": "Leave"
    },
    "expiresAt": "2025-12-31T23:59:59Z",
    "assignedBy": "ADMIN001",
    "assignedAt": "2024-11-06T11:20:00Z",
    "approvalRequired": true,
    "pendingApprovers": ["HR_DIRECTOR_001"]
  },
  "metadata": {
    "timestamp": "2024-11-06T11:20:00Z",
    "request_id": "req_assign_role_001"
  }
}
```

**Validation Rules:**
- Role must exist and be active
- User cannot have duplicate role assignments
- Role maxAssignments limit enforced
- Temporary assignments must have expiration date

**Related DB Tables:**
- **RoleAssignments Table**: Creates assignment record
- **GSI2**: Role index for listing users with role

**Notes:**
- Sends notification to user
- Triggers approval workflow if required
- Updates user permissions immediately upon approval
- Scheduled cleanup job removes expired assignments

---

## <!-- Checkpoint: Line 1000 approximately -->

---

## Attendance APIs

### 1. Check-In / Check-Out

#### 1.1 Employee Check-In

Records employee check-in with location validation.

**Endpoint:** `POST /attendance/checkin`

**HTTP Method:** POST

**Description:** Records employee's check-in time with GPS coordinates and location validation. Validates geofencing rules and attendance policies.

**Required Permissions:** `Attendance.checkin` (self)

**Request Body:**

```json
{
  "employeeId": "EMP001",
  "timestamp": "2024-11-06T09:05:00Z",
  "workLocationType": "OFFICE",
  "workLocation": {
    "locationId": "LOC_SF",
    "locationName": "San Francisco Office",
    "latitude": 37.7749,
    "longitude": -122.4194,
    "address": "123 Market Street, San Francisco"
  },
  "device": {
    "type": "MOBILE",
    "id": "DEVICE123",
    "os": "iOS 17.0",
    "appVersion": "2.3.1"
  },
  "shiftId": "SHIFT_GENERAL"
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "attendanceId": "ATT_20241106_EMP001_001",
    "employeeId": "EMP001",
    "checkInTime": "2024-11-06T09:05:00Z",
    "status": "CHECKED_IN",
    "workLocationType": "OFFICE",
    "location": {
      "locationId": "LOC_SF",
      "locationName": "San Francisco Office",
      "gpsValidated": true,
      "withinGeofence": true,
      "distance": 45
    },
    "shift": {
      "shiftId": "SHIFT_GENERAL",
      "startTime": "09:00:00",
      "endTime": "18:00:00"
    },
    "lateBy": 5,
    "isLate": false,
    "warnings": [],
    "createdAt": "2024-11-06T09:05:00Z"
  },
  "metadata": {
    "timestamp": "2024-11-06T09:05:00Z",
    "request_id": "req_checkin_001"
  }
}
```

**Error Responses:**

```json
{
  "success": false,
  "error": {
    "code": "GPS_VALIDATION_FAILED",
    "message": "Check-in location is outside allowed geofence",
    "details": {
      "required_location": "LOC_SF",
      "geofence_radius": 100,
      "actual_distance": 250,
      "latitude": 37.7800,
      "longitude": -122.4250
    }
  }
}
```

```json
{
  "success": false,
  "error": {
    "code": "ALREADY_CHECKED_IN",
    "message": "Employee already checked in today",
    "details": {
      "existing_checkin": "2024-11-06T08:50:00Z",
      "attendance_id": "ATT_20241106_EMP001_001"
    }
  }
}
```

**Related DB Tables:**
- **AttendanceTable**: PK=TENANT#T001#EMP#EMP001#202411, SK=ATT#20241106#CHECK_IN#<timestamp>
- **GSI1**: Date range query index
- **GSI6**: Work location index
- **GSI9**: Late arrivals index (sparse - only if late)

**Validation Rules:**
- GPS coordinates required for OFFICE location type
- Location must be within geofence radius
- Cannot check-in twice without checkout
- Cannot check-in if on approved leave
- Cannot check-in if marked as holiday
- Late arrival calculated based on shift start time

**Notes:**
- Grace period of 15 minutes for late arrival
- Automatically detects shift based on schedule
- Triggers notification if GPS validation fails
- Late check-in flagged for manager review if > 30 min
- WFH check-ins don't require GPS validation

---

#### 1.2 Employee Check-Out

Records employee check-out time.

**Endpoint:** `POST /attendance/checkout`

**HTTP Method:** POST

**Description:** Records employee's check-out time and calculates total work hours for the day.

**Required Permissions:** `Attendance.checkout` (self)

**Request Body:**

```json
{
  "employeeId": "EMP001",
  "timestamp": "2024-11-06T18:35:00Z",
  "workLocation": {
    "locationId": "LOC_SF",
    "latitude": 37.7749,
    "longitude": -122.4194
  },
  "device": {
    "type": "MOBILE",
    "id": "DEVICE123"
  }
}
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "attendanceId": "ATT_20241106_EMP001_001",
    "employeeId": "EMP001",
    "checkInTime": "2024-11-06T09:05:00Z",
    "checkOutTime": "2024-11-06T18:35:00Z",
    "status": "PRESENT",
    "workHours": {
      "totalHours": 9.5,
      "regularHours": 9.0,
      "overtimeHours": 0.5,
      "breakDuration": 0
    },
    "shift": {
      "shiftId": "SHIFT_GENERAL",
      "expectedHours": 9.0,
      "startTime": "09:00:00",
      "endTime": "18:00:00"
    },
    "earlyExit": 0,
    "lateBy": 5,
    "attendancePercentage": 100,
    "updatedAt": "2024-11-06T18:35:00Z"
  },
  "metadata": {
    "timestamp": "2024-11-06T18:35:00Z",
    "request_id": "req_checkout_001"
  }
}
```

**Validation Rules:**
- Must have checked in before checkout
- Checkout time must be after check-in time
- Early exit flagged if < expected shift hours
- Overtime calculated if > expected shift hours

**Related DB Tables:**
- **AttendanceTable**: Updates daily summary record
- **GSI1**: Date query index
- **Access Pattern**: AP2 (Get employee attendance for specific date)

**Notes:**
- Automatically calculates work hours
- Break duration deducted if logged
- Status determined by work hours percentage
  - PRESENT: >= 80% of expected hours
  - HALF_DAY: 40-80% of expected hours
  - ABSENT: < 40% of expected hours
- Triggers notification if early exit

---

#### 1.3 Get Daily Attendance

Retrieves attendance for a specific date.

**Endpoint:** `GET /attendance/daily`

**HTTP Method:** GET

**Description:** Retrieves attendance records for all employees for a specific date with filtering options.

**Required Permissions:** `Attendance.view`

**Query Parameters:**
- `date` (string, required): Date in YYYY-MM-DD format
- `department_id` (string, optional): Filter by department
- `status` (string, optional): Filter by status (PRESENT, ABSENT, HALF_DAY, ON_LEAVE, WFH)
- `work_location_type` (string, optional): Filter by location type
- `show_absent_only` (boolean, optional): Show only absent employees

**Request Example:**

```
GET /attendance/daily?date=2024-11-06&department_id=DEPT001&status=PRESENT
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "date": "2024-11-06",
    "summary": {
      "totalEmployees": 150,
      "present": 140,
      "absent": 5,
      "halfDay": 3,
      "onLeave": 2,
      "workFromHome": 45,
      "inOffice": 95,
      "attendancePercentage": 93.3,
      "lateArrivals": 12
    },
    "records": [
      {
        "employeeId": "EMP001",
        "employeeName": "John Doe",
        "department": "Engineering",
        "status": "PRESENT",
        "checkInTime": "2024-11-06T09:05:00Z",
        "checkOutTime": "2024-11-06T18:35:00Z",
        "workHours": 9.5,
        "workLocationType": "OFFICE",
        "location": "San Francisco Office",
        "lateBy": 5,
        "earlyExit": 0
      },
      {
        "employeeId": "EMP002",
        "employeeName": "Jane Smith",
        "department": "Engineering",
        "status": "PRESENT",
        "checkInTime": "2024-11-06T10:15:00Z",
        "checkOutTime": "2024-11-06T19:00:00Z",
        "workHours": 8.75,
        "workLocationType": "WFH",
        "location": "Work From Home",
        "lateBy": 75,
        "earlyExit": 0
      }
    ]
  },
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total_count": 140
  },
  "metadata": {
    "timestamp": "2024-11-06T19:00:00Z",
    "request_id": "req_daily_att_001"
  }
}
```

**Related DB Tables:**
- **AttendanceTable GSI1**: PK=TENANT#T001#DATE#20241106
- **Access Pattern**: AP3 (Get all attendance for a date)
- **GSI2**: Department filter

**Notes:**
- Cached for 5 minutes during working hours
- Real-time data after working hours
- Large datasets paginated
- Export to Excel available

---

### 2. Attendance Regularization

#### 2.1 Submit Regularization Request

Requests correction to attendance record.

**Endpoint:** `POST /attendance/regularization`

**HTTP Method:** POST

**Description:** Submits a request to correct or regularize an attendance record with reason and supporting evidence.

**Required Permissions:** `Attendance.regularize` (self)

**Request Body:**

```json
{
  "employeeId": "EMP001",
  "attendanceDate": "2024-11-05",
  "regularizationType": "MISSING_CHECKOUT",
  "currentStatus": "ABSENT",
  "requestedStatus": "PRESENT",
  "reason": "Forgot to check out - was in office until 18:30",
  "requestedCheckIn": "2024-11-05T09:00:00Z",
  "requestedCheckOut": "2024-11-05T18:30:00Z",
  "supportingDocuments": [
    {
      "documentType": "MANAGER_EMAIL",
      "documentUrl": "https://storage.example.com/docs/evidence_001.pdf",
      "description": "Email from manager confirming presence"
    }
  ],
  "approverId": "EMP100"
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "regularizationId": "REG_20241106_001",
    "employeeId": "EMP001",
    "attendanceDate": "2024-11-05",
    "status": "PENDING",
    "regularizationType": "MISSING_CHECKOUT",
    "currentRecord": {
      "checkIn": "2024-11-05T09:00:00Z",
      "checkOut": null,
      "status": "ABSENT"
    },
    "requestedRecord": {
      "checkIn": "2024-11-05T09:00:00Z",
      "checkOut": "2024-11-05T18:30:00Z",
      "status": "PRESENT"
    },
    "reason": "Forgot to check out - was in office until 18:30",
    "approverId": "EMP100",
    "requestedAt": "2024-11-06T09:00:00Z",
    "approvalDeadline": "2024-11-08T23:59:59Z"
  },
  "metadata": {
    "timestamp": "2024-11-06T09:00:00Z",
    "request_id": "req_reg_001"
  }
}
```

**Validation Rules:**
- Can only regularize past dates (not future)
- Cannot regularize beyond 30 days
- Maximum 5 regularization requests per month
- Cannot regularize already processed payroll periods
- Supporting documents required for certain types

**Related DB Tables:**
- **AttendanceTable**: Creates regularization record
- **GSI4**: Regularization index (PK=TENANT#T001#REG#PENDING)
- **GSI5**: Manager approval queue

**Notes:**
- Sends notification to manager for approval
- Deadline for approval: 2 days
- Auto-escalates if not actioned within deadline
- Audit trail maintained for compliance

---

#### 2.2 Approve/Reject Regularization

Manager approval of regularization request.

**Endpoint:** `POST /attendance/regularization/{regularizationId}/action`

**HTTP Method:** POST

**Description:** Approves or rejects an employee's regularization request with comments.

**Required Permissions:** `Attendance.approve`

**Path Parameters:**
- `regularizationId` (string, required): Regularization request ID

**Request Body:**

```json
{
  "action": "APPROVE",
  "comments": "Confirmed with security logs. Approved.",
  "approverId": "EMP100"
}
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "regularizationId": "REG_20241106_001",
    "status": "APPROVED",
    "approvedBy": "EMP100",
    "approvedAt": "2024-11-06T10:00:00Z",
    "comments": "Confirmed with security logs. Approved.",
    "attendanceUpdated": true,
    "updatedAttendance": {
      "attendanceDate": "2024-11-05",
      "status": "PRESENT",
      "checkInTime": "2024-11-05T09:00:00Z",
      "checkOutTime": "2024-11-05T18:30:00Z",
      "totalHours": 9.5,
      "regularized": true,
      "regularizedBy": "EMP100"
    }
  },
  "metadata": {
    "timestamp": "2024-11-06T10:00:00Z",
    "request_id": "req_reg_approve_001"
  }
}
```

**Related DB Tables:**
- **AttendanceTable**: Updates attendance ledger with regularized data
- **AuditLogTable**: Complete audit trail

**Notes:**
- Sends notification to employee
- Updates attendance summary automatically
- Original timestamps preserved in audit log
- Regularization flag set on attendance record

---

### 3. Shift Management

#### 3.1 Create Shift Pattern

Defines a new shift pattern.

**Endpoint:** `POST /attendance/shifts`

**HTTP Method:** POST

**Description:** Creates a new shift pattern definition for shift-based work schedules.

**Required Permissions:** `Attendance.admin`

**Request Body:**

```json
{
  "shiftId": "SHIFT_MORNING",
  "shiftName": "Morning Shift",
  "shiftType": "FIXED",
  "startTime": "06:00:00",
  "endTime": "14:00:00",
  "breakDuration": 30,
  "expectedHours": 7.5,
  "nightShift": false,
  "applicableLocations": ["LOC_MUM", "LOC_BLR"],
  "weekDays": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
  "gracePeriod": 15,
  "overtimeThreshold": 8.0
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "shiftId": "SHIFT_MORNING",
    "shiftName": "Morning Shift",
    "shiftType": "FIXED",
    "startTime": "06:00:00",
    "endTime": "14:00:00",
    "expectedHours": 7.5,
    "status": "ACTIVE",
    "createdAt": "2024-11-06T10:30:00Z"
  },
  "metadata": {
    "timestamp": "2024-11-06T10:30:00Z",
    "request_id": "req_shift_create_001"
  }
}
```

**Notes:**
- Shift patterns reusable across employees
- Night shift attracts different policies (comp-off, allowances)
- Break duration excluded from work hours calculation

---

#### 3.2 Assign Shift to Employee

Assigns a shift schedule to an employee.

**Endpoint:** `POST /employees/{employeeId}/shifts`

**HTTP Method:** POST

**Description:** Assigns a shift pattern to an employee with rotation configuration.

**Required Permissions:** `Attendance.admin`

**Path Parameters:**
- `employeeId` (string, required): Employee to assign shift

**Request Body:**

```json
{
  "shiftId": "SHIFT_MORNING",
  "assignmentType": "ROTATING",
  "effectiveFrom": "2024-12-01",
  "effectiveTo": null,
  "rotationConfig": {
    "pattern": "WEEKLY",
    "rotationCycle": [
      {
        "week": 1,
        "shiftId": "SHIFT_MORNING"
      },
      {
        "week": 2,
        "shiftId": "SHIFT_EVENING"
      },
      {
        "week": 3,
        "shiftId": "SHIFT_NIGHT"
      }
    ]
  }
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "shiftAssignmentId": "SA_001",
    "employeeId": "EMP001",
    "shiftId": "SHIFT_MORNING",
    "assignmentType": "ROTATING",
    "effectiveFrom": "2024-12-01",
    "status": "ACTIVE",
    "nextRotationDate": "2024-12-08",
    "upcomingShifts": [
      {
        "date": "2024-12-01",
        "shiftId": "SHIFT_MORNING",
        "startTime": "06:00:00",
        "endTime": "14:00:00"
      },
      {
        "date": "2024-12-02",
        "shiftId": "SHIFT_MORNING",
        "startTime": "06:00:00",
        "endTime": "14:00:00"
      }
    ]
  },
  "metadata": {
    "timestamp": "2024-11-06T11:00:00Z",
    "request_id": "req_shift_assign_001"
  }
}
```

**Related DB Tables:**
- **AttendanceTable**: Shift assignment records
- **GSI3**: Shift roster index

**Notes:**
- Employee notified 2 weeks in advance of shift schedule
- Rotation pattern auto-generates weekly shifts
- Manager can override specific shift assignments

---

### 4. Remote Work Management

#### 4.1 Request Remote Work

Submits a remote work request.

**Endpoint:** `POST /attendance/remote-work/request`

**HTTP Method:** POST

**Description:** Submits a request to work remotely (WFH or from other location) for specific dates.

**Required Permissions:** `Attendance.remoteWork` (self)

**Request Body:**

```json
{
  "employeeId": "EMP001",
  "requestType": "AD_HOC",
  "startDate": "2024-11-15",
  "endDate": "2024-11-15",
  "workLocationType": "WFH",
  "reason": "Child's school event, need to work from home",
  "workFromLocation": {
    "locationType": "HOME",
    "address": "123 Home Street, San Francisco, CA 94102",
    "timezone": "America/Los_Angeles"
  },
  "fullDay": true,
  "halfDayPeriod": null
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "remoteWorkRequestId": "RWR_001",
    "employeeId": "EMP001",
    "requestType": "AD_HOC",
    "startDate": "2024-11-15",
    "endDate": "2024-11-15",
    "workLocationType": "WFH",
    "status": "PENDING_APPROVAL",
    "reason": "Child's school event, need to work from home",
    "requestedAt": "2024-11-06T11:30:00Z",
    "approverId": "EMP100",
    "validations": {
      "policyCheck": "PASSED",
      "teamCoverageCheck": "PASSED",
      "blackoutDateCheck": "PASSED",
      "usageLimitCheck": "PASSED",
      "currentMonthUsage": 3,
      "maxAllowedPerMonth": 8
    }
  },
  "metadata": {
    "timestamp": "2024-11-06T11:30:00Z",
    "request_id": "req_remote_work_001"
  }
}
```

**Validation Rules:**
- Check hybrid work policy eligibility
- Verify no blackout dates (e.g., mandatory office days)
- Ensure team coverage minimums maintained
- Check monthly remote work limit
- Equipment availability check (laptop, VPN access)

**Related DB Tables:**
- **AttendanceTable**: Remote work request record
- **GSI7**: Remote work request index

**Notes:**
- Requires manager approval
- Automatically approved if within policy limits
- Updates work location for attendance tracking
- May require compliance check for extended remote work

---

#### 4.2 Get Hybrid Work Schedule

Retrieves employee's hybrid work schedule.

**Endpoint:** `GET /employees/{employeeId}/hybrid-schedule`

**HTTP Method:** GET

**Description:** Retrieves employee's scheduled office and remote work days.

**Required Permissions:** `Attendance.view` (self or manager)

**Path Parameters:**
- `employeeId` (string, required): Employee ID

**Query Parameters:**
- `start_date` (string, optional): Start date (default: today)
- `end_date` (string, optional): End date (default: +2 weeks)
- `week_view` (boolean, optional): Group by week (default: true)

**Request Example:**

```
GET /employees/EMP001/hybrid-schedule?start_date=2024-11-06&end_date=2024-11-20
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "employeeId": "EMP001",
    "employeeName": "John Doe",
    "hybridPolicy": {
      "type": "FLEXIBLE",
      "minOfficeDaysPerWeek": 3,
      "maxRemoteDaysPerWeek": 2
    },
    "schedule": [
      {
        "week": "2024-W45",
        "startDate": "2024-11-06",
        "endDate": "2024-11-12",
        "officeDays": 3,
        "remoteDays": 2,
        "days": [
          {
            "date": "2024-11-06",
            "dayOfWeek": "Monday",
            "workLocationType": "OFFICE",
            "location": "San Francisco Office",
            "status": "SCHEDULED"
          },
          {
            "date": "2024-11-07",
            "dayOfWeek": "Tuesday",
            "workLocationType": "WFH",
            "location": "Work From Home",
            "status": "APPROVED"
          },
          {
            "date": "2024-11-08",
            "dayOfWeek": "Wednesday",
            "workLocationType": "OFFICE",
            "location": "San Francisco Office",
            "status": "SCHEDULED"
          },
          {
            "date": "2024-11-09",
            "dayOfWeek": "Thursday",
            "workLocationType": "WFH",
            "location": "Work From Home",
            "status": "APPROVED"
          },
          {
            "date": "2024-11-10",
            "dayOfWeek": "Friday",
            "workLocationType": "OFFICE",
            "location": "San Francisco Office",
            "status": "SCHEDULED"
          }
        ],
        "complianceStatus": "COMPLIANT"
      },
      {
        "week": "2024-W46",
        "startDate": "2024-11-13",
        "endDate": "2024-11-19",
        "officeDays": 4,
        "remoteDays": 1,
        "days": [...],
        "complianceStatus": "COMPLIANT"
      }
    ]
  },
  "metadata": {
    "timestamp": "2024-11-06T12:00:00Z",
    "request_id": "req_hybrid_schedule_001"
  }
}
```

**Notes:**
- Schedule syncs with calendar applications (optional)
- Team view available for managers to see team presence
- Automated reminders sent day before office days
- Policy compliance tracked weekly

---

## <!-- Checkpoint: Line 2000 approximately -->

---

## Leave Management APIs

### 1. Leave Balances

#### 1.1 Get Employee Leave Balance

Retrieves current leave balances for an employee.

**Endpoint:** `GET /leave/balance/{employeeId}`

**HTTP Method:** GET

**Description:** Returns current leave balances for all leave types including accruals, used, pending, and available days.

**Required Permissions:** `Leave.view` (self or manager or HR)

**Path Parameters:**
- `employeeId` (string, required): Employee ID

**Query Parameters:**
- `year` (integer, optional): Year for balance (default: current year)
- `leave_type` (string, optional): Filter by leave type
- `include_history` (boolean, optional): Include historical transactions (default: false)

**Request Example:**

```
GET /leave/balance/EMP001?year=2024&include_history=true
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "employeeId": "EMP001",
    "year": 2024,
    "balances": [
      {
        "leaveType": "ANNUAL",
        "leaveTypeName": "Annual Leave",
        "opening": 20.0,
        "carryForward": 5.0,
        "accrued": 18.0,
        "granted": 0.0,
        "taken": 12.0,
        "pending": 3.0,
        "available": 28.0,
        "encashed": 0.0,
        "lapsed": 0.0,
        "closing": 31.0,
        "accrualPolicy": {
          "type": "MONTHLY",
          "rate": 1.5,
          "maxAccrual": 30.0,
          "accrualFrequency": "MONTHLY",
          "lastAccrualDate": "2024-11-01"
        },
        "carryForwardPolicy": {
          "maxCarryForward": 10.0,
          "expiryDate": "2025-03-31"
        },
        "unit": "DAYS"
      },
      {
        "leaveType": "SICK",
        "leaveTypeName": "Sick Leave",
        "opening": 12.0,
        "carryForward": 0.0,
        "accrued": 0.0,
        "granted": 12.0,
        "taken": 3.0,
        "pending": 0.0,
        "available": 9.0,
        "encashed": 0.0,
        "lapsed": 0.0,
        "closing": 9.0,
        "accrualPolicy": {
          "type": "ANNUAL",
          "rate": 12.0,
          "maxAccrual": 12.0
        },
        "carryForwardPolicy": {
          "maxCarryForward": 0.0,
          "carryForwardAllowed": false
        },
        "unit": "DAYS"
      },
      {
        "leaveType": "COMP_OFF",
        "leaveTypeName": "Compensatory Off",
        "opening": 0.0,
        "carryForward": 0.0,
        "accrued": 0.0,
        "granted": 0.0,
        "earned": 2.0,
        "taken": 1.0,
        "pending": 0.0,
        "available": 1.0,
        "expired": 0.0,
        "closing": 1.0,
        "compOffDetails": {
          "totalEarned": 2.0,
          "used": 1.0,
          "expiringSoon": [
            {
              "compOffId": "CO_001",
              "earnedOn": "2024-10-01",
              "earnedFor": "2024-09-30",
              "expiryDate": "2024-12-29",
              "daysRemaining": 1.0,
              "daysUntilExpiry": 53
            }
          ]
        },
        "unit": "DAYS"
      }
    ],
    "history": [
      {
        "date": "2024-11-01",
        "transactionType": "ACCRUAL",
        "leaveType": "ANNUAL",
        "amount": 1.5,
        "balance": 28.0,
        "remarks": "Monthly accrual"
      },
      {
        "date": "2024-10-15",
        "transactionType": "TAKEN",
        "leaveType": "ANNUAL",
        "amount": -3.0,
        "balance": 26.5,
        "leaveRequestId": "LV_001",
        "remarks": "Vacation leave approved"
      }
    ],
    "lastUpdated": "2024-11-01T00:00:00Z"
  },
  "metadata": {
    "timestamp": "2024-11-06T12:30:00Z",
    "request_id": "req_leave_balance_001"
  }
}
```

**Related DB Tables:**
- **LeaveManagementTable**: PK=TENANT#T001#EMP#EMP001#2024, SK=BALANCE#ANNUAL
- **Access Pattern**: AP2 (Get employee leave balance)

**Notes:**
- Balances updated real-time on leave approval/rejection
- Accruals run monthly via scheduled job
- Carry-forward processed automatically on year-end
- Comp-off expiry tracked with 90-day validity

---

#### 1.2 Get Comp-Off Expiry Report

Retrieves comp-offs expiring soon for employee.

**Endpoint:** `GET /leave/comp-off/expiring`

**HTTP Method:** GET

**Description:** Returns list of comp-off credits that are expiring within specified days.

**Required Permissions:** `Leave.view` (self or HR)

**Query Parameters:**
- `employee_id` (string, optional): Specific employee (omit for all)
- `days` (integer, optional): Days until expiry (default: 30)
- `department_id` (string, optional): Filter by department

**Request Example:**

```
GET /leave/comp-off/expiring?employee_id=EMP001&days=7
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "expiryThreshold": 7,
    "totalCompOffs": 3,
    "totalDays": 3.0,
    "expiringCompOffs": [
      {
        "compOffId": "CO_001",
        "employeeId": "EMP001",
        "employeeName": "John Doe",
        "earnedOn": "2024-08-10",
        "earnedFor": "2024-08-09",
        "earnedReason": "Worked on weekend for product launch",
        "daysEarned": 1.0,
        "daysRemaining": 1.0,
        "daysUsed": 0.0,
        "expiryDate": "2024-11-08",
        "daysUntilExpiry": 2,
        "status": "ACTIVE",
        "urgent": true
      },
      {
        "compOffId": "CO_002",
        "employeeId": "EMP001",
        "employeeName": "John Doe",
        "earnedOn": "2024-08-15",
        "earnedFor": "2024-08-14",
        "earnedReason": "Worked on holiday (Independence Day)",
        "daysEarned": 1.0,
        "daysRemaining": 1.0,
        "daysUsed": 0.0,
        "expiryDate": "2024-11-13",
        "daysUntilExpiry": 7,
        "status": "ACTIVE",
        "urgent": false
      }
    ]
  },
  "metadata": {
    "timestamp": "2024-11-06T13:00:00Z",
    "request_id": "req_compoff_expiry_001"
  }
}
```

**Related DB Tables:**
- **LeaveManagementTable GSI6**: PK=TENANT#T001#COMP_OFF_EXPIRY, SK BETWEEN dates
- **Access Pattern**: AP11 (Get comp-offs expiring in 7 days)

**Notes:**
- Automated email notifications sent 7 days before expiry
- Final reminder sent 2 days before expiry
- Expired comp-offs cannot be used
- HR can extend expiry in exceptional cases

---

### 2. Leave Requests

#### 2.1 Create Leave Request

Submits a new leave request.

**Endpoint:** `POST /leave/requests`

**HTTP Method:** POST

**Description:** Creates a new leave request with validation against balances, calendars, and policies.

**Required Permissions:** `Leave.create` (self)

**Request Body:**

```json
{
  "employeeId": "EMP001",
  "leaveType": "ANNUAL",
  "startDate": "2024-12-20",
  "endDate": "2024-12-24",
  "durationType": "MULTIPLE_DAYS",
  "numberOfDays": 5.0,
  "reason": "Year-end vacation with family",
  "emergencyContact": {
    "name": "Jane Doe",
    "phone": "+1234567891",
    "relationship": "Spouse"
  },
  "attachments": []
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "leaveRequestId": "LV_REQ_001",
    "employeeId": "EMP001",
    "leaveType": "ANNUAL",
    "startDate": "2024-12-20",
    "endDate": "2024-12-24",
    "numberOfDays": 5.0,
    "status": "PENDING",
    "appliedDate": "2024-11-06",
    "approverId": "EMP100",
    "validations": {
      "balanceCheck": {
        "passed": true,
        "currentBalance": 28.0,
        "requiredBalance": 5.0,
        "remainingBalance": 23.0
      },
      "overlapCheck": {
        "passed": true,
        "overlappingRequests": []
      },
      "noticeRequirementMet": {
        "passed": true,
        "requiredNoticeDays": 7,
        "actualNoticeDays": 44
      },
      "blackoutDateConflict": {
        "passed": true,
        "blackoutDates": []
      },
      "weekendHolidayIncluded": {
        "weekends": 0,
        "holidays": 1,
        "workingDays": 4
      },
      "maxConsecutiveDaysExceeded": {
        "passed": true,
        "maxAllowed": 15,
        "requested": 5
      }
    },
    "calendarInfo": {
      "totalDaysSpanned": 5,
      "workingDaysCount": 4,
      "holidaysCount": 1,
      "weekendsCount": 0,
      "holidays": [
        {
          "date": "2024-12-25",
          "name": "Christmas Day"
        }
      ]
    },
    "approvalWorkflow": {
      "currentStage": "MANAGER_APPROVAL",
      "requiresMultiLevelApproval": false,
      "approvalChain": [
        {
          "approverId": "EMP100",
          "approverName": "Jane Manager",
          "level": 1,
          "status": "PENDING",
          "actionDate": null
        }
      ]
    }
  },
  "metadata": {
    "timestamp": "2024-11-06T13:30:00Z",
    "request_id": "req_leave_create_001"
  }
}
```

**Error Responses:**

```json
{
  "success": false,
  "error": {
    "code": "INSUFFICIENT_BALANCE",
    "message": "Insufficient leave balance for requested leave",
    "details": {
      "leave_type": "ANNUAL",
      "requested_days": 10.0,
      "available_balance": 5.0,
      "shortfall": 5.0
    }
  }
}
```

```json
{
  "success": false,
  "error": {
    "code": "BLACKOUT_DATE_CONFLICT",
    "message": "Leave request conflicts with blackout dates",
    "details": {
      "conflicting_dates": [
        {
          "date": "2024-03-31",
          "reason": "End of financial year - mandatory presence"
        }
      ]
    }
  }
}
```

**Validation Rules:**
- Balance check: Sufficient balance for requested days
- Overlap check: No overlapping leave requests
- Notice period: Advance notice required (e.g., 7 days for annual leave)
- Blackout dates: Not allowed during company blackout periods
- Consecutive days: Within policy limits (e.g., max 15 days)
- Weekend/holiday handling: Excluded from leave count based on policy

**Related DB Tables:**
- **LeaveManagementTable**: PK=TENANT#T001#EMP#EMP001#2024, SK=LEAVE#ANNUAL#20241220#LV_REQ_001
- **GSI1**: Leave type index
- **GSI2**: Approval queue index
- **GSI3**: Date range index

**Notes:**
- Sick leave can be applied retroactively with medical certificate
- Annual leave must be future-dated
- Half-day leave: specify AM or PM period
- Automatic calendar update upon approval
- Notifications sent to employee and manager

---

#### 2.2 Get Leave Request Details

Retrieves details of a specific leave request.

**Endpoint:** `GET /leave/requests/{leaveRequestId}`

**HTTP Method:** GET

**Description:** Returns complete details of a leave request including approval history and status.

**Required Permissions:** `Leave.view` (self or manager or HR)

**Path Parameters:**
- `leaveRequestId` (string, required): Leave request ID

**Request Example:**

```
GET /leave/requests/LV_REQ_001
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "leaveRequestId": "LV_REQ_001",
    "employeeId": "EMP001",
    "employeeName": "John Doe",
    "department": "Engineering",
    "leaveType": "ANNUAL",
    "leaveTypeName": "Annual Leave",
    "startDate": "2024-12-20",
    "endDate": "2024-12-24",
    "numberOfDays": 5.0,
    "durationType": "MULTIPLE_DAYS",
    "status": "APPROVED",
    "reason": "Year-end vacation with family",
    "appliedDate": "2024-11-06",
    "approvedDate": "2024-11-07T10:00:00Z",
    "emergencyContact": {
      "name": "Jane Doe",
      "phone": "+1234567891",
      "relationship": "Spouse"
    },
    "attachments": [],
    "approvalWorkflow": {
      "currentStage": "COMPLETED",
      "requiresMultiLevelApproval": false,
      "approvalChain": [
        {
          "approverId": "EMP100",
          "approverName": "Jane Manager",
          "level": 1,
          "status": "APPROVED",
          "actionDate": "2024-11-07T10:00:00Z",
          "comments": "Approved. Have a great vacation!"
        }
      ]
    },
    "balanceImpact": {
      "leaveType": "ANNUAL",
      "balanceBefore": 28.0,
      "balanceAfter": 23.0,
      "deducted": 5.0
    },
    "calendarInfo": {
      "totalDaysSpanned": 5,
      "workingDaysCount": 4,
      "holidaysCount": 1,
      "weekendsCount": 0
    },
    "cancellationAllowed": true,
    "cancellationDeadline": "2024-12-18T23:59:59Z",
    "createdAt": "2024-11-06T13:30:00Z",
    "updatedAt": "2024-11-07T10:00:00Z"
  },
  "metadata": {
    "timestamp": "2024-11-06T14:00:00Z",
    "request_id": "req_leave_detail_001"
  }
}
```

**Notes:**
- Full approval chain visible to HR and managers
- Employee sees only final status
- Cancellation allowed up to 2 days before start date
- Audit trail maintained for compliance

---

#### 2.3 Cancel Leave Request

Cancels an approved leave request.

**Endpoint:** `POST /leave/requests/{leaveRequestId}/cancel`

**HTTP Method:** POST

**Description:** Cancels an approved leave request and restores leave balance.

**Required Permissions:** `Leave.modify` (self if before start date)

**Path Parameters:**
- `leaveRequestId` (string, required): Leave request ID

**Request Body:**

```json
{
    "reason": "Plans changed - no longer traveling",
  "cancellationDate": "2024-11-10"
}
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "leaveRequestId": "LV_REQ_001",
    "status": "CANCELLED",
    "cancelledAt": "2024-11-10T10:00:00Z",
    "cancelledBy": "EMP001",
    "reason": "Plans changed - no longer traveling",
    "balanceRestored": true,
    "restoredBalance": {
      "leaveType": "ANNUAL",
      "balanceBefore": 23.0,
      "balanceAfter": 28.0,
      "restored": 5.0
    }
  },
  "metadata": {
    "timestamp": "2024-11-10T10:00:00Z",
    "request_id": "req_leave_cancel_001"
  }
}
```

**Validation Rules:**
- Can only cancel approved leaves
- Cannot cancel if leave has already started
- Must provide cancellation reason
- Typically allowed up to 2 days before start date

**Related DB Tables:**
- **LeaveManagementTable**: Updates status to CANCELLED
- **LeaveManagementTable**: Credits balance back

**Notes:**
- Balance automatically restored on cancellation
- Manager notified of cancellation
- Calendar updated to remove leave dates
- Too-late cancellations may require HR approval

---

#### 2.4 Approve/Reject Leave Request

Manager approves or rejects employee leave request.

**Endpoint:** `POST /leave/requests/{leaveRequestId}/action`

**HTTP Method:** POST

**Description:** Manager approves or rejects leave request with comments and updates workflow.

**Required Permissions:** `Leave.approve`

**Path Parameters:**
- `leaveRequestId` (string, required): Leave request ID

**Request Body:**

```json
{
  "action": "APPROVE",
  "comments": "Approved. Enjoy your vacation!",
  "approverId": "EMP100"
}
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "leaveRequestId": "LV_REQ_001",
    "status": "APPROVED",
    "approvedBy": "EMP100",
    "approvedAt": "2024-11-07T10:00:00Z",
    "comments": "Approved. Enjoy your vacation!",
    "balanceUpdated": true,
    "balanceImpact": {
      "leaveType": "ANNUAL",
      "balanceBefore": 28.0,
      "balanceAfter": 23.0,
      "deducted": 5.0
    },
    "calendarUpdated": true,
    "notificationsSent": ["EMP001"]
  },
  "metadata": {
    "timestamp": "2024-11-07T10:00:00Z",
    "request_id": "req_leave_approve_001"
  }
}
```

**Validation Rules:**
- Only manager or authorized approver can approve
- Cannot approve already-approved/rejected requests
- Comments mandatory for rejections
- Multi-level approval may be required for long leaves

**Related DB Tables:**
- **LeaveManagementTable**: Updates approval status
- **GSI2**: Manager approval queue (removes from pending)

**Notes:**
- Approval updates leave balance immediately
- Calendar automatically updated with leave dates
- Notification sent to employee
- Attendance ledger auto-populated for leave dates

---

### 3. Comp-Off Management

#### 3.1 Credit Comp-Off

Credits compensatory off to employee for working on holiday.

**Endpoint:** `POST /leave/comp-off/credit`

**HTTP Method:** POST

**Description:** Credits comp-off days to employee who worked on a holiday or weekend.

**Required Permissions:** `Leave.admin` (HR or Manager)

**Request Body:**

```json
{
  "employeeId": "EMP001",
  "earnedFor": "2024-11-01",
  "earnedOn": "2024-11-02",
  "daysEarned": 1.0,
  "reason": "Worked on holiday (Diwali) for project deadline",
  "validityDays": 90,
  "approvedBy": "MGR001"
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "compOffId": "CO_001",
    "employeeId": "EMP001",
    "earnedFor": "2024-11-01",
    "earnedOn": "2024-11-02",
    "daysEarned": 1.0,
    "daysRemaining": 1.0,
    "expiryDate": "2024-01-30",
    "status": "ACTIVE",
    "reason": "Worked on holiday (Diwali) for project deadline",
    "approvedBy": "MGR001",
    "createdAt": "2024-11-02T10:00:00Z"
  },
  "metadata": {
    "timestamp": "2024-11-02T10:00:00Z",
    "request_id": "req_compoff_credit_001"
  }
}
```

**Related DB Tables:**
- **LeaveManagementTable**: Creates comp-off record
- **GSI6**: Comp-off expiry index

**Validation Rules:**
- Earned date must be a holiday or weekend
- Attendance record must show PRESENT on that date
- Cannot credit comp-off twice for same date
- Validity period typically 90 days

**Notes:**
- Automated comp-off crediting via attendance system
- Notifications sent 7 days before expiry
- Unused comp-offs lapse after expiry date
- HR can extend expiry in exceptional cases

---

## Performance Management APIs

### 1. Appraisal Management

#### 1.1 Create Appraisal Cycle

Initiates a new performance appraisal cycle.

**Endpoint:** `POST /performance/cycles`

**HTTP Method:** POST

**Description:** Creates a new appraisal cycle with timeline and workflow stages.

**Required Permissions:** `Performance.admin`

**Request Body:**

```json
{
  "cycleId": "CYCLE_2024_ANNUAL",
  "cycleName": "Annual Performance Review 2024",
  "cycleType": "ANNUAL",
  "fiscalYear": 2024,
  "startDate": "2024-11-01",
  "endDate": "2024-12-15",
  "timeline": {
    "selfAppraisal": {
      "startDate": "2024-11-01",
      "endDate": "2024-11-15"
    },
    "hrReview": {
      "startDate": "2024-11-16",
      "endDate": "2024-11-25"
    },
    "managerReview": {
      "startDate": "2024-11-26",
      "endDate": "2024-12-10"
    },
    "finalization": {
      "startDate": "2024-12-11",
      "endDate": "2024-12-15"
    }
  },
  "applicableDepartments": ["Engineering", "Sales", "Marketing"],
  "excludeEmployees": [],
  "ratingScale": {
    "scale": "1-5",
    "labels": {
      "5": "Exceeds Expectations",
      "4": "Meets Expectations",
      "3": "Partially Meets Expectations",
      "2": "Needs Improvement",
      "1": "Unsatisfactory"
    }
  }
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "cycleId": "CYCLE_2024_ANNUAL",
    "cycleName": "Annual Performance Review 2024",
    "status": "ACTIVE",
    "startDate": "2024-11-01",
    "endDate": "2024-12-15",
    "currentStage": "selfAppraisal",
    "totalEmployees": 450,
    "participatingEmployees": 445,
    "excludedEmployees": 5,
    "createdAt": "2024-10-15T00:00:00Z"
  },
  "metadata": {
    "timestamp": "2024-10-15T00:00:00Z",
    "request_id": "req_cycle_create_001"
  }
}
```

**Related DB Tables:**
- **PerformanceTable**: PK=TENANT#T001#CYCLE#CYCLE_2024_ANNUAL

**Notes:**
- Automatically creates appraisal records for all eligible employees
- Sends notifications to employees at each stage
- Progress tracking dashboard for HR
- Automated reminders for pending submissions

---

#### 1.2 Submit Self-Appraisal

Employee submits self-appraisal form.

**Endpoint:** `POST /performance/appraisals/{appraisalId}/self-appraisal`

**HTTP Method:** POST

**Description:** Employee submits self-evaluation for performance review cycle.

**Required Permissions:** `Performance.submit` (self)

**Path Parameters:**
- `appraisalId` (string, required): Appraisal ID

**Request Body:**

```json
{
  "employeeId": "EMP001",
  "cycleId": "CYCLE_2024_ANNUAL",
  "achievements": [
    "Led the migration of legacy system to microservices architecture",
    "Mentored 3 junior developers",
    "Reduced API response time by 40%"
  ],
  "challenges": [
    "Balancing technical debt with new feature development",
    "Managing cross-team dependencies"
  ],
  "initiatives": [
    "Introduced automated testing framework",
    "Started weekly knowledge-sharing sessions"
  ],
  "learnings": [
    "Completed AWS Solutions Architect certification",
    "Attended DevOps best practices workshop"
  ],
  "goals": {
    "achieved": [
      "Migrate 5 services to cloud (Target: 5, Actual: 7)",
      "Reduce bug count by 30% (Target: 30%, Actual: 42%)"
    ],
    "inProgress": [
      "Implement CI/CD pipeline for all services (70% complete)"
    ]
  },
  "selfRating": 4,
  "comments": "Strong year with significant technical contributions and team growth"
}
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "appraisalId": "APR_2024_EMP001",
    "cycleId": "CYCLE_2024_ANNUAL",
    "employeeId": "EMP001",
    "status": "SUBMITTED",
    "submittedAt": "2024-11-10T14:30:00Z",
    "currentStage": "HR_REVIEW",
    "nextReviewer": "HR001",
    "nextDeadline": "2024-11-25T23:59:59Z"
  },
  "metadata": {
    "timestamp": "2024-11-10T14:30:00Z",
    "request_id": "req_appraisal_submit_001"
  }
}
```

**Validation Rules:**
- Must submit within self-appraisal window
- All mandatory fields required
- Cannot re-submit once HR review starts

**Related DB Tables:**
- **PerformanceTable**: Updates appraisal record
- **GSI1**: Submitted appraisals index

---

#### 1.3 HR Review Appraisal

HR reviews and validates employee self-appraisal.

**Endpoint:** `POST /performance/appraisals/{appraisalId}/hr-review`

**HTTP Method:** POST

**Description:** HR validates completeness and adds remarks before forwarding to manager.

**Required Permissions:** `Performance.hr_review`

**Path Parameters:**
- `appraisalId` (string, required): Appraisal ID

**Request Body:**

```json
{
  "hrReviewerId": "HR001",
  "validation": {
    "formComplete": true,
    "alignmentCheck": true,
    "complianceCheck": true
  },
  "hrRemarks": "Well-documented achievements. Alignment with department goals confirmed.",
  "flagsForManager": [],
  "action": "APPROVE_TO_MANAGER"
}
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "appraisalId": "APR_2024_EMP001",
    "status": "HR_REVIEWED",
    "hrReviewer": "HR001",
    "hrReviewedAt": "2024-11-18T10:00:00Z",
    "currentStage": "MANAGER_REVIEW",
    "nextReviewer": "MGR001",
    "nextDeadline": "2024-12-10T23:59:59Z"
  },
  "metadata": {
    "timestamp": "2024-11-18T10:00:00Z",
    "request_id": "req_hr_review_001"
  }
}
```

**Notes:**
- HR can request clarification from employee
- Flags/concerns visible to manager
- Automated workflow progression

---

#### 1.4 Manager Review Appraisal

Manager reviews employee and submits final rating.

**Endpoint:** `POST /performance/appraisals/{appraisalId}/manager-review`

**HTTP Method:** POST

**Description:** Manager reviews employee performance, adds feedback, and submits final rating.

**Required Permissions:** `Performance.review`

**Path Parameters:**
- `appraisalId` (string, required): Appraisal ID

**Request Body:**

```json
{
  "managerReviewerId": "MGR001",
  "performanceObservations": "Excellent technical skills and strong team collaboration throughout the year.",
  "strengths": [
    "Problem-solving ability",
    "Code quality and best practices",
    "Mentoring junior team members",
    "Proactive communication"
  ],
  "areasOfImprovement": [
    "Time management for large projects",
    "Documentation completeness",
    "Stakeholder presentation skills"
  ],
  "behavioralFeedback": "Demonstrates strong leadership qualities and team spirit. Consistently goes above and beyond.",
  "collaborationRating": "EXCELLENT",
  "overallRating": "EXCEEDS_EXPECTATIONS",
  "ratingJustification": "Consistently delivered high-quality work, exceeded all quarterly goals, and demonstrated strong leadership.",
  "recommendedActions": [
    "Promotion to Senior Engineer",
    "Leadership training program",
    "Public recognition award"
  ],
  "promotionRecommended": true,
  "trainingRecommended": [
    "Advanced System Design",
    "Leadership Essentials"
  ],
  "recognitionType": "PERFORMANCE_BONUS"
}
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "appraisalId": "APR_2024_EMP001",
    "status": "FINALIZED",
    "managerReviewer": "MGR001",
    "managerReviewedAt": "2024-12-05T14:00:00Z",
    "overallRating": "EXCEEDS_EXPECTATIONS",
    "finalizedAt": "2024-12-05T14:00:00Z",
    "nextActions": {
      "promotionWorkflow": "PROM_WF_001",
      "trainingEnrollments": ["CRS_SYS_DESIGN", "CRS_LEADERSHIP"],
      "recognitionProcessed": true
    }
  },
  "metadata": {
    "timestamp": "2024-12-05T14:00:00Z",
    "request_id": "req_mgr_review_001"
  }
}
```

**Validation Rules:**
- Manager must be employee's direct manager
- HR review must be completed before manager review
- All mandatory fields required
- Rating must match rating scale defined in cycle

**Related DB Tables:**
- **PerformanceTable**: Updates appraisal with manager feedback and rating
- **GSI3**: Removes from manager's pending queue
- **GSI5**: Updates rating distribution

**Notes:**
- Triggers promotion workflow if promotionRecommended = true
- Auto-enrolls employee in recommended training courses
- Processes recognition and rewards
- Sends final notification to employee
- Updates performance history

---

### 2. Goal Management

#### 2.1 Set Performance Goals

Set or update performance goals for employee.

**Endpoint:** `POST /performance/goals`

**HTTP Method:** POST

**Description:** Manager or employee sets performance goals for current cycle.

**Required Permissions:** `Performance.goals_manage`

**Request Body:**

```json
{
  "employeeId": "EMP001",
  "cycleId": "CYCLE_2025_ANNUAL",
  "goals": [
    {
      "goalTitle": "Improve system performance by 40%",
      "description": "Optimize database queries, implement caching strategies, and reduce API response times",
      "category": "TECHNICAL",
      "priority": "HIGH",
      "targetDate": "2025-06-30",
      "measurableKPIs": [
        {
          "name": "Average Response Time",
          "currentValue": 350,
          "targetValue": 210,
          "unit": "milliseconds"
        },
        {
          "name": "Database Query Efficiency",
          "currentValue": 65,
          "targetValue": 90,
          "unit": "percentage"
        }
      ],
      "milestones": [
        {
          "title": "Complete performance audit",
          "dueDate": "2025-02-28"
        },
        {
          "title": "Implement caching layer",
          "dueDate": "2025-04-30"
        },
        {
          "title": "Optimize top 20 slow queries",
          "dueDate": "2025-06-15"
        }
      ]
    },
    {
      "goalTitle": "Mentor 3 junior developers",
      "description": "Provide guidance and knowledge transfer to junior team members",
      "category": "LEADERSHIP",
      "priority": "MEDIUM",
      "targetDate": "2025-12-31",
      "measurableKPIs": [
        {
          "name": "Mentees Onboarded",
          "currentValue": 0,
          "targetValue": 3,
          "unit": "count"
        },
        {
          "name": "Knowledge Transfer Sessions",
          "currentValue": 0,
          "targetValue": 24,
          "unit": "sessions"
        }
      ]
    }
  ]
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "employeeId": "EMP001",
    "cycleId": "CYCLE_2025_ANNUAL",
    "goalsSet": 2,
    "goals": [
      {
        "goalId": "GOAL_001",
        "goalTitle": "Improve system performance by 40%",
        "status": "IN_PROGRESS",
        "progress": 0,
        "createdAt": "2025-01-15T10:00:00Z"
      },
      {
        "goalId": "GOAL_002",
        "goalTitle": "Mentor 3 junior developers",
        "status": "IN_PROGRESS",
        "progress": 0,
        "createdAt": "2025-01-15T10:00:00Z"
      }
    ]
  },
  "metadata": {
    "timestamp": "2025-01-15T10:00:00Z",
    "request_id": "req_goals_set_001"
  }
}
```

**Related DB Tables:**
- **PerformanceTable**: PK=TENANT#T1#EMP#E123#CYCLE, SK=PERF#GOAL#<timestamp>#<goal_id>

**Notes:**
- Goals aligned with department objectives
- Manager can set goals or employee can propose
- Requires approval if employee-proposed
- Progress tracked throughout cycle

---

## Learning & Development APIs

### 1. Course Management

#### 1.1 List Available Courses

Retrieves catalog of available courses.

**Endpoint:** `GET /learning/courses`

**HTTP Method:** GET

**Description:** Lists all available training courses with filtering and search options.

**Required Permissions:** `Learning.view`

**Query Parameters:**
- `page` (integer, optional): Page number (default: 1)
- `per_page` (integer, optional): Items per page (default: 50, max: 100)
- `category` (string, optional): Filter by category (TECHNICAL, LEADERSHIP, COMPLIANCE, SOFT_SKILLS)
- `level` (string, optional): Filter by level (BEGINNER, INTERMEDIATE, ADVANCED)
- `format` (string, optional): Filter by format (ONLINE, CLASSROOM, HYBRID)
- `provider` (string, optional): Filter by provider
- `status` (string, optional): Filter by status (ACTIVE, DRAFT, ARCHIVED)
- `search` (string, optional): Search by title or description
- `mandatory_only` (boolean, optional): Show only mandatory courses

**Request Example:**

```
GET /learning/courses?category=TECHNICAL&level=ADVANCED&format=ONLINE&page=1
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": [
    {
      "courseId": "CRS_AWS_SA_PRO",
      "courseTitle": "AWS Solutions Architect Professional",
      "category": "TECHNICAL",
      "subcategory": "CLOUD",
      "provider": "AWS Training",
      "format": "ONLINE",
      "level": "ADVANCED",
      "duration": 40,
      "credits": 10,
      "description": "Advanced AWS architecture patterns, migration strategies, and cost optimization",
      "learningObjectives": [
        "Design multi-tier architectures",
        "Implement disaster recovery solutions",
        "Optimize costs and performance"
      ],
      "prerequisites": ["CRS_AWS_SA_ASSOCIATE"],
      "isMandatory": false,
      "enrollmentStatus": "OPEN",
      "capacity": 50,
      "enrolledCount": 32,
      "availableSeats": 18,
      "startDate": "2025-02-01",
      "endDate": "2025-03-15",
      "instructorName": "Jane Expert",
      "rating": 4.7,
      "reviewCount": 156,
      "estimatedCompletionTime": "6 weeks",
      "certificateOffered": true,
      "cost": 299.00,
      "currency": "USD"
    },
    {
      "courseId": "CRS_SEC_COMPLIANCE",
      "courseTitle": "Information Security & Compliance Training",
      "category": "COMPLIANCE",
      "subcategory": "SECURITY",
      "provider": "Internal",
      "format": "ONLINE",
      "level": "BEGINNER",
      "duration": 2,
      "credits": 2,
      "description": "Annual mandatory security awareness and compliance training",
      "isMandatory": true,
      "enrollmentStatus": "OPEN",
      "dueDate": "2025-03-31",
      "completionRate": 78,
      "cost": 0,
      "certificateOffered": true,
      "renewalRequired": true,
      "renewalPeriod": 12,
      "renewalUnit": "MONTHS"
    }
  ],
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total_count": 127,
    "total_pages": 3
  },
  "metadata": {
    "timestamp": "2025-01-15T11:00:00Z",
    "request_id": "req_courses_list_001"
  }
}
```

**Related DB Tables:**
- **LearningTable**: PK=TENANT#T1#COURSE#<course_id>
- **GSI1**: Course catalog index

---

#### 1.2 Get Course Details

Retrieves detailed information about a specific course.

**Endpoint:** `GET /learning/courses/{courseId}`

**HTTP Method:** GET

**Description:** Returns complete course details including syllabus, schedule, and enrollment information.

**Required Permissions:** `Learning.view`

**Path Parameters:**
- `courseId` (string, required): Course identifier

**Request Example:**

```
GET /learning/courses/CRS_AWS_SA_PRO
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "courseId": "CRS_AWS_SA_PRO",
    "courseTitle": "AWS Solutions Architect Professional",
    "category": "TECHNICAL",
    "provider": "AWS Training",
    "format": "ONLINE",
    "level": "ADVANCED",
    "duration": 40,
    "description": "Comprehensive AWS architecture training covering advanced patterns and best practices",
    "syllabus": [
      {
        "module": 1,
        "title": "Advanced Networking",
        "topics": ["VPC Design", "Hybrid Connectivity", "Network Security"],
        "duration": 8
      },
      {
        "module": 2,
        "title": "High Availability Architecture",
        "topics": ["Multi-Region", "Disaster Recovery", "Resilience"],
        "duration": 10
      },
      {
        "module": 3,
        "title": "Cost Optimization",
        "topics": ["Reserved Instances", "Spot Instances", "Cost Monitoring"],
        "duration": 6
      }
    ],
    "schedule": [
      {
        "sessionId": "SESSION_001",
        "date": "2025-02-01",
        "startTime": "10:00:00",
        "endTime": "12:00:00",
        "type": "LIVE",
        "location": "Virtual - Zoom",
        "instructor": "Jane Expert"
      }
    ],
    "assessments": [
      {
        "assessmentId": "ASSESS_001",
        "title": "Mid-term Assessment",
        "type": "QUIZ",
        "passingScore": 70,
        "availableFrom": "2025-02-15",
        "dueDate": "2025-02-22"
      },
      {
        "assessmentId": "ASSESS_002",
        "title": "Final Project",
        "type": "PROJECT",
        "passingScore": 80,
        "availableFrom": "2025-03-01",
        "dueDate": "2025-03-15"
      }
    ],
    "enrollmentInfo": {
      "capacity": 50,
      "enrolledCount": 32,
      "waitlistCount": 5,
      "enrollmentDeadline": "2025-01-25",
      "withdrawalDeadline": "2025-02-10"
    },
    "certificateInfo": {
      "offered": true,
      "requirements": "Complete all modules, pass all assessments with 70%+",
      "validityPeriod": 36,
      "renewalRequired": false
    },
    "resources": [
      {
        "title": "Course Handbook",
        "type": "PDF",
        "url": "https://storage.example.com/courses/aws-pro/handbook.pdf"
      },
      {
        "title": "Lab Environment Access",
        "type": "LINK",
        "url": "https://labs.aws.com/access"
      }
    ]
  },
  "metadata": {
    "timestamp": "2025-01-15T11:05:00Z",
    "request_id": "req_course_detail_001"
  }
}
```

---

### 2. Course Enrollment

#### 2.1 Enroll in Course

Submit enrollment request for a course.

**Endpoint:** `POST /learning/courses/{courseId}/enroll`

**HTTP Method:** POST

**Description:** Enrolls employee in a course with approval workflow if required.

**Required Permissions:** `Learning.enroll` (self)

**Path Parameters:**
- `courseId` (string, required): Course to enroll in

**Request Body:**

```json
{
  "employeeId": "EMP001",
  "enrollmentType": "SELF",
  "reason": "Required for upcoming cloud migration project",
  "priorityLevel": "HIGH",
  "managerApprovalRequired": true
}
```

**Response:** `201 Created`

```json
{
  "success": true,
  "data": {
    "enrollmentId": "ENR_20250115_001",
    "courseId": "CRS_AWS_SA_PRO",
    "employeeId": "EMP001",
    "status": "PENDING_APPROVAL",
    "enrollmentDate": "2025-01-15",
    "approvalRequired": true,
    "approverId": "MGR001",
    "validations": {
      "prerequisitesMet": true,
      "capacityAvailable": true,
      "budgetApproved": false,
      "scheduleConflict": false
    },
    "estimatedApprovalDate": "2025-01-17",
    "startDate": "2025-02-01"
  },
  "metadata": {
    "timestamp": "2025-01-15T11:30:00Z",
    "request_id": "req_enroll_001"
  }
}
```

**Error Responses:**

```json
{
  "success": false,
  "error": {
    "code": "COURSE_CAPACITY_FULL",
    "message": "Course is at full capacity",
    "details": {
      "courseId": "CRS_AWS_SA_PRO",
      "capacity": 50,
      "enrolled": 50,
      "waitlistAvailable": true,
      "waitlistPosition": 6
    }
  }
}
```

**Validation Rules:**
- Prerequisites must be completed
- Course capacity available or waitlist option
- Budget approval for paid courses
- No schedule conflicts with mandatory training

**Related DB Tables:**
- **LearningTable**: Creates enrollment record
- **GSI2**: Employee learning index

**Notes:**
- Manager approval required for paid courses
- Automatic enrollment for mandatory courses
- Waitlist management if capacity full
- Calendar invitation sent upon approval

---

#### 2.2 Get Employee Learning History

Retrieves complete learning history for employee.

**Endpoint:** `GET /learning/employees/{employeeId}/history`

**HTTP Method:** GET

**Description:** Returns all courses, certifications, and learning activities for employee.

**Required Permissions:** `Learning.view` (self or manager or HR)

**Path Parameters:**
- `employeeId` (string, required): Employee ID

**Query Parameters:**
- `include_completed` (boolean, optional): Include completed courses (default: true)
- `include_in_progress` (boolean, optional): Include in-progress courses (default: true)
- `include_certifications` (boolean, optional): Include certifications (default: true)
- `year` (integer, optional): Filter by year

**Request Example:**

```
GET /learning/employees/EMP001/history?include_completed=true&include_certifications=true
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "employeeId": "EMP001",
    "employeeName": "John Doe",
    "department": "Engineering",
    "totalCourses": 12,
    "completedCourses": 10,
    "inProgressCourses": 2,
    "totalLearningHours": 156,
    "certifications": 3,
    "courses": [
      {
        "enrollmentId": "ENR_001",
        "courseId": "CRS_AWS_SA_PRO",
        "courseTitle": "AWS Solutions Architect Professional",
        "enrolledDate": "2024-11-01",
        "startDate": "2024-11-15",
        "completionDate": "2024-12-30",
        "status": "COMPLETED",
        "progress": 100,
        "finalScore": 92,
        "grade": "A",
        "certificateUrl": "https://certs.example.com/EMP001_AWS_SA_PRO.pdf",
        "learningHours": 40
      },
      {
        "enrollmentId": "ENR_002",
        "courseId": "CRS_LEADERSHIP",
        "courseTitle": "Leadership Essentials",
        "enrolledDate": "2025-01-05",
        "startDate": "2025-01-10",
        "status": "IN_PROGRESS",
        "progress": 35,
        "currentScore": 78,
        "expectedCompletionDate": "2025-02-28",
        "learningHours": 12
      }
    ],
    "certifications": [
      {
        "certificationId": "CERT_001",
        "certificationName": "AWS Certified Solutions Architect - Professional",
        "issuedBy": "Amazon Web Services",
        "issuedDate": "2025-01-05",
        "expiryDate": "2028-01-05",
        "credentialId": "AWS-PRO-12345",
        "verificationUrl": "https://aws.amazon.com/verification/12345",
        "status": "ACTIVE",
        "daysUntilExpiry": 1095
      },
      {
        "certificationId": "CERT_002",
        "certificationName": "Certified Scrum Master",
        "issuedBy": "Scrum Alliance",
        "issuedDate": "2023-06-15",
        "expiryDate": "2025-06-15",
        "credentialId": "CSM-67890",
        "status": "ACTIVE",
        "daysUntilExpiry": 151,
        "renewalRequired": true
      }
    ],
    "learningStats": {
      "totalHoursThisYear": 52,
      "coursesCompletedThisYear": 3,
      "certificationsEarnedThisYear": 1,
      "averageScore": 87,
      "complianceTrainingComplete": true
    }
  },
  "metadata": {
    "timestamp": "2025-01-15T12:00:00Z",
    "request_id": "req_learning_history_001"
  }
}
```

**Related DB Tables:**
- **LearningTable GSI2**: PK=TENANT#T1#EMP#E123#LEARNING

---

### 3. Mandatory Course Compliance

#### 3.1 Get Mandatory Course Compliance Status

Retrieve employee's mandatory training compliance status.

**Endpoint:** `GET /learning/compliance/mandatory`

**HTTP Method:** GET

**Description:** Returns completion status for all mandatory courses.

**Required Permissions:** `Learning.view` (self or manager or HR)

**Query Parameters:**
- `employee_id` (string, optional): Specific employee (omit for self)
- `department_id` (string, optional): All employees in department
- `status` (string, optional): Filter by status (COMPLIANT, NON_COMPLIANT, PENDING)

**Request Example:**

```
GET /learning/compliance/mandatory?employee_id=EMP001
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "employeeId": "EMP001",
    "employeeName": "John Doe",
    "overallCompliance": "COMPLIANT",
    "compliancePercentage": 100,
    "lastReviewDate": "2025-01-15",
    "mandatoryCourses": [
      {
        "courseId": "CRS_SEC_001",
        "courseTitle": "Security Awareness Training",
        "category": "COMPLIANCE",
        "mandatory": true,
        "assignedDate": "2024-01-01",
        "dueDate": "2024-03-31",
        "completedDate": "2024-02-15",
        "status": "COMPLETED",
        "certificateUrl": "https://certs.example.com/EMP001_SEC.pdf",
        "nextRenewalDate": "2026-02-15",
        "daysUntilRenewal": 396
      },
      {
        "courseId": "CRS_ETHICS_001",
        "courseTitle": "Code of Conduct & Ethics",
        "category": "COMPLIANCE",
        "mandatory": true,
        "assignedDate": "2024-01-01",
        "dueDate": "2024-02-28",
        "completedDate": "2024-01-20",
        "status": "COMPLETED",
        "certificateUrl": "https://certs.example.com/EMP001_ETHICS.pdf",
        "nextRenewalDate": "2025-01-20"
      },
      {
        "courseId": "CRS_SAFETY_001",
        "courseTitle": "Workplace Safety",
        "category": "COMPLIANCE",
        "mandatory": true,
        "assignedDate": "2024-01-01",
        "dueDate": "2024-03-31",
        "completedDate": "2024-03-10",
        "status": "COMPLETED"
      }
    ],
    "upcomingRenewals": [
      {
        "courseId": "CRS_ETHICS_001",
        "courseTitle": "Code of Conduct & Ethics",
        "renewalDate": "2025-01-20",
        "daysUntil": 5,
        "status": "URGENT"
      }
    ]
  },
  "metadata": {
    "timestamp": "2025-01-15T12:15:00Z",
    "request_id": "req_compliance_001"
  }
}
```

**Related DB Tables:**
- **LearningTable GSI5**: Mandatory compliance index (sparse)

---

## Holiday Calendar APIs

### 1. Organization Calendars

#### 1.1 Get Holiday Calendar

Retrieves organization-wide or regional holiday calendar.

**Endpoint:** `GET /calendars/holidays`

**HTTP Method:** GET

**Description:** Returns holiday calendar with filters for location and year.

**Required Permissions:** `Calendar.view`

**Query Parameters:**
- `year` (integer, required): Calendar year
- `location` (string, optional): Location code (for regional calendars)
- `calendar_type` (string, optional): ORG or REGIONAL
- `include_optional` (boolean, optional): Include optional holidays (default: true)

**Request Example:**

```
GET /calendars/holidays?year=2025&location=LOC_MUM&include_optional=true
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "year": 2025,
    "calendars": [
      {
        "calendarId": "ORG_2025",
        "calendarName": "Company Holidays 2025",
        "calendarType": "ORG",
        "applicableLocations": ["ALL"],
        "totalHolidays": 12,
        "holidays": [
          {
            "holidayId": "HOL_001",
            "date": "2025-01-01",
            "name": "New Year's Day",
            "description": "New Year celebration",
            "type": "FIXED",
            "dayOfWeek": "Wednesday",
            "recurring": true,
            "optional": false,
            "workOnHolidayPolicy": {
              "allowWork": true,
              "compensation": "COMP_OFF"
            }
          },
          {
            "holidayId": "HOL_002",
            "date": "2025-01-26",
            "name": "Republic Day",
            "description": "India Republic Day",
            "type": "FIXED",
            "dayOfWeek": "Sunday",
            "recurring": true,
            "optional": false
          },
          {
            "holidayId": "HOL_003",
            "date": "2025-03-14",
            "name": "Holi",
            "description": "Festival of Colors",
            "type": "FLOATING",
            "dayOfWeek": "Friday",
            "recurring": true,
            "optional": false,
            "workOnHolidayPolicy": {
              "allowWork": true,
              "compensation": "COMP_OFF"
            }
          }
        ]
      },
      {
        "calendarId": "REGIONAL_MH_2025",
        "calendarName": "Maharashtra Holidays 2025",
        "calendarType": "REGIONAL",
        "applicableLocations": ["LOC_MUM", "LOC_PUNE"],
        "totalHolidays": 5,
        "holidays": [
          {
            "holidayId": "HOL_REG_001",
            "date": "2025-05-01",
            "name": "Maharashtra Day",
            "description": "State formation day",
            "type": "FIXED",
            "dayOfWeek": "Thursday",
            "recurring": true,
            "optional": false
          },
          {
            "holidayId": "HOL_REG_002",
            "date": "2025-08-15",
            "name": "Parsi New Year",
            "description": "Regional festival",
            "type": "FLOATING",
            "dayOfWeek": "Friday",
            "optional": true
          }
        ]
      }
    ],
    "summary": {
      "totalHolidays": 17,
      "mandatoryHolidays": 14,
      "optionalHolidays": 3,
      "longWeekends": [
        {
          "startDate": "2025-03-13",
          "endDate": "2025-03-16",
          "totalDays": 4,
          "holidays": ["HOL_003"]
        },
        {
          "startDate": "2025-08-14",
          "endDate": "2025-08-17",
          "totalDays": 4,
          "holidays": ["HOL_010"]
        }
      ],
      "totalWorkingDays": 248,
      "totalWeekends": 104
    }
  },
  "metadata": {
    "timestamp": "2025-01-15T13:00:00Z",
    "request_id": "req_calendar_001"
  }
}
```

**Related DB Tables:**
- **MasterDataTable**: Holiday calendar records
- **GSI9**: Calendar location index
- **GSI10**: Holiday date index

**Notes:**
- Employee inherits: Org Calendar + Regional Calendar(s) for their location
- Holiday date index enables O(1) lookup for "Is today a holiday?"
- Used for leave validation and attendance calculations

---

#### 1.2 Check Holiday for Specific Date

Check if a specific date is a holiday.

**Endpoint:** `GET /calendars/holidays/check`

**HTTP Method:** GET

**Description:** Quick lookup to determine if a date is a holiday for employee's location.

**Required Permissions:** `Calendar.view`

**Query Parameters:**
- `date` (string, required): Date in YYYY-MM-DD format
- `location` (string, optional): Location code (default: user's location)
- `employee_id` (string, optional): Check for specific employee

**Request Example:**

```
GET /calendars/holidays/check?date=2025-03-14&location=LOC_MUM
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "date": "2025-03-14",
    "isHoliday": true,
    "isWeekend": false,
    "isWorkingDay": false,
    "holidays": [
      {
        "holidayId": "HOL_003",
        "name": "Holi",
        "type": "FIXED",
        "calendarType": "ORG",
        "calendarName": "Company Holidays 2025",
        "optional": false,
        "workOnHolidayPolicy": {
          "allowWork": true,
          "compensation": "COMP_OFF"
        }
      }
    ],
    "applicableCalendars": ["ORG_2025", "REGIONAL_MH_2025"]
  },
  "metadata": {
    "timestamp": "2025-01-15T13:10:00Z",
    "request_id": "req_holiday_check_001"
  }
}
```

**Related DB Tables:**
- **MasterDataTable GSI10**: O(1) holiday date lookup

**Notes:**
- Real-time validation for attendance and leave requests
- If multiple calendars mark same date, treated as single holiday
- Used by attendance system for automatic status setting

---

## Reporting & Analytics APIs

### 1. Dashboard APIs

#### 1.1 Get Manager Dashboard

Retrieve manager's team dashboard metrics.

**Endpoint:** `GET /analytics/dashboard/manager`

**HTTP Method:** GET

**Description:** Returns real-time metrics and pending actions for manager's team.

**Required Permissions:** `Analytics.view` (manager)

**Query Parameters:**
- `manager_id` (string, optional): Manager ID (default: current user)
- `date_range` (string, optional): DATE_RANGE (TODAY, THIS_WEEK, THIS_MONTH)

**Request Example:**

```
GET /analytics/dashboard/manager?date_range=THIS_WEEK
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "managerId": "MGR001",
    "managerName": "Jane Manager",
    "department": "Engineering",
    "dateRange": "THIS_WEEK",
    "periodStart": "2025-01-13",
    "periodEnd": "2025-01-19",
    "teamOverview": {
      "totalTeamSize": 12,
      "directReports": 12,
      "activeEmployees": 11,
      "onLeaveToday": 1,
      "workFromHomeToday": 4,
      "inOfficeToday": 7
    },
    "pendingActions": {
      "leaveApprovals": 3,
      "attendanceRegularizations": 2,
      "performanceReviews": 1,
      "totalPending": 6,
      "urgentActions": 1
    },
    "attendanceSummary": {
      "weekToDate": {
        "averageAttendance": 95.8,
        "present": 58,
        "absent": 2,
        "halfDay": 1,
        "onLeave": 3,
        "lateArrivals": 5
      },
      "trends": {
        "comparedToLastWeek": 2.3,
        "trendDirection": "UP"
      }
    },
    "leaveOverview": {
      "pendingApprovals": [
        {
          "leaveRequestId": "LV_REQ_001",
          "employeeId": "EMP001",
          "employeeName": "John Doe",
          "leaveType": "ANNUAL",
          "startDate": "2025-01-25",
          "endDate": "2025-01-29",
          "numberOfDays": 5,
          "appliedDate": "2025-01-10",
          "daysWaiting": 5,
          "priority": "NORMAL"
        }
      ],
      "upcomingLeaves": [
        {
          "employeeId": "EMP002",
          "employeeName": "Jane Smith",
          "leaveType": "SICK",
          "startDate": "2025-01-16",
          "endDate": "2025-01-16",
          "numberOfDays": 1,
          "status": "APPROVED"
        }
      ],
      "teamAvailabilityNextWeek": {
        "totalAvailable": 11,
        "onLeave": 1,
        "availabilityPercentage": 91.7
      }
    },
    "performanceTracking": {
      "appraisalCycleStatus": {
        "cycleId": "CYCLE_2025_Q1",
        "submitted": 8,
        "pendingSubmission": 4,
        "completionPercentage": 66.7
      },
      "goalsStatus": {
        "onTrack": 30,
        "atRisk": 5,
        "overdue": 2
      }
    },
    "learningStatus": {
      "mandatoryTrainingCompliance": 91.7,
      "coursesInProgress": 6,
      "certificationsExpiring": 1
    },
    "alerts": [
      {
        "type": "ATTENDANCE",
        "severity": "HIGH",
        "message": "EMP005 has 3 consecutive absences",
        "actionRequired": true
      },
      {
        "type": "COMPLIANCE",
        "severity": "MEDIUM",
        "message": "EMP007 mandatory training due in 7 days",
        "actionRequired": true
      }
    ]
  },
  "metadata": {
    "timestamp": "2025-01-15T14:00:00Z",
    "request_id": "req_mgr_dashboard_001",
    "refreshedAt": "2025-01-15T14:00:00Z",
    "cacheExpiry": "2025-01-15T14:05:00Z"
  }
}
```

**Related DB Tables:**
- **AnalyticsTable GSI3**: Manager dashboard index
- Real-time aggregation from multiple tables

---

#### 1.2 Get HR Dashboard

Retrieve organization-wide HR metrics.

**Endpoint:** `GET /analytics/dashboard/hr`

**HTTP Method:** GET

**Description:** Returns comprehensive HR metrics across organization.

**Required Permissions:** `Analytics.view` (HR)

**Query Parameters:**
- `date_range` (string, optional): Date range (TODAY, THIS_WEEK, THIS_MONTH, THIS_QUARTER)
- `department_id` (string, optional): Filter by department
- `location` (string, optional): Filter by location

**Request Example:**

```
GET /analytics/dashboard/hr?date_range=THIS_MONTH&department_id=DEPT001
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "organizationMetrics": {
      "totalHeadcount": 487,
      "activeEmployees": 475,
      "onLeave": 8,
      "onProbation": 12,
      "newHiresThisMonth": 5,
      "terminationsThisMonth": 2,
      "attritionRate": 0.41
    },
    "attendanceMetrics": {
      "organizationWideAttendance": 94.2,
      "presentToday": 445,
      "absentToday": 12,
      "onLeaveToday": 8,
      "workFromHomeToday": 178,
      "inOfficeToday": 267,
      "lateArrivalsToday": 23,
      "trends": {
        "last7Days": [
          {"date": "2025-01-13", "attendance": 93.8},
          {"date": "2025-01-14", "attendance": 94.5},
          {"date": "2025-01-15", "attendance": 94.2}
        ]
      }
    },
    "leaveMetrics": {
      "pendingApprovals": 47,
      "averageApprovalTime": "1.8 days",
      "leaveUtilizationRate": 68.5,
      "compOffExpiringSoon": 23,
      "negativeBalances": 3
    },
    "performanceMetrics": {
      "appraisalCycleCompletion": 78.5,
      "pendingSelfAppraisals": 56,
      "pendingHRReviews": 23,
      "pendingManagerReviews": 12,
      "overdueAppraisals": 8
    },
    "learningMetrics": {
      "mandatoryTrainingCompliance": 89.3,
      "employeesNonCompliant": 52,
      "coursesInProgress": 134,
      "certificationsExpiring": 18,
      "totalLearningHoursThisMonth": 1847
    },
    "complianceAlerts": [
      {
        "alertId": "ALERT_001",
        "type": "NEGATIVE_LEAVE_BALANCE",
        "severity": "HIGH",
        "count": 3,
        "description": "3 employees with negative leave balances",
        "actionRequired": true
      },
      {
        "alertId": "ALERT_002",
        "type": "EXPIRED_CERTIFICATION",
        "severity": "HIGH",
        "count": 7,
        "description": "7 employees with expired mandatory certifications",
        "actionRequired": true
      },
      {
        "alertId": "ALERT_003",
        "type": "ATTENDANCE_PATTERN",
        "severity": "MEDIUM",
        "count": 12,
        "description": "12 employees with unusual attendance patterns",
        "actionRequired": false
      }
    ],
    "departmentBreakdown": [
      {
        "departmentId": "DEPT001",
        "departmentName": "Engineering",
        "headcount": 150,
        "attendanceRate": 95.2,
        "leaveUtilization": 72.3,
        "appraisalCompletion": 82.0
      },
      {
        "departmentId": "DEPT002",
        "departmentName": "Sales",
        "headcount": 85,
        "attendanceRate": 93.8,
        "leaveUtilization": 65.1,
        "appraisalCompletion": 76.5
      }
    ]
  },
  "metadata": {
    "timestamp": "2025-01-15T14:15:00Z",
    "request_id": "req_hr_dashboard_001"
  }
}
```

**Related DB Tables:**
- **AnalyticsTable**: Pre-aggregated metrics
- **GSI2**: Department dashboard index

---

### 2. Report Generation

#### 2.1 Generate Custom Report

Generate custom report with flexible filters.

**Endpoint:** `POST /analytics/reports/generate`

**HTTP Method:** POST

**Description:** Generates on-demand report with custom parameters and filters.

**Required Permissions:** `Analytics.export`

**Request Body:**

```json
{
  "reportType": "ATTENDANCE_SUMMARY",
  "reportName": "Engineering Attendance - January 2025",
  "format": "EXCEL",
  "filters": {
    "startDate": "2025-01-01",
    "endDate": "2025-01-31",
    "departmentIds": ["DEPT001"],
    "locationIds": ["LOC_SF", "LOC_NYC"],
    "employeeIds": [],
    "statuses": ["ACTIVE"]
  },
  "groupBy": ["DEPARTMENT", "LOCATION"],
  "metrics": [
    "TOTAL_WORKING_DAYS",
    "PRESENT_DAYS",
    "ABSENT_DAYS",
    "LEAVE_DAYS",
    "WFH_DAYS",
    "LATE_ARRIVALS",
    "EARLY_EXITS",
    "ATTENDANCE_PERCENTAGE"
  ],
  "includeCharts": true,
  "sendEmail": true,
  "emailRecipients": ["hr@company.com", "manager@company.com"]
}
```

**Response:** `202 Accepted`

```json
{
  "success": true,
  "data": {
    "reportId": "RPT_20250115_001",
    "reportName": "Engineering Attendance - January 2025",
    "status": "GENERATING",
    "estimatedCompletionTime": "2-3 minutes",
    "format": "EXCEL",
    "filters": {
      "startDate": "2025-01-01",
      "endDate": "2025-01-31",
      "departments": ["Engineering"],
      "locations": ["San Francisco Office", "New York Office"]
    },
    "statusCheckUrl": "/analytics/reports/RPT_20250115_001/status",
    "notificationMethod": "EMAIL"
  },
  "metadata": {
    "timestamp": "2025-01-15T14:30:00Z",
    "request_id": "req_report_gen_001"
  }
}
```

**Available Report Types:**
- `ATTENDANCE_SUMMARY`: Daily/Monthly attendance aggregation
- `LEAVE_UTILIZATION`: Leave balance and usage analysis
- `PERFORMANCE_DISTRIBUTION`: Appraisal ratings distribution
- `LEARNING_COMPLIANCE`: Training completion and compliance
- `HEADCOUNT_REPORT`: Organization headcount with breakdowns
- `ATTRITION_ANALYSIS`: Turnover and retention metrics
- `CUSTOM`: Fully customizable report

**Export Formats:**
- `EXCEL`: Multi-sheet workbook with charts
- `PDF`: Formatted document with tables and visualizations
- `CSV`: Raw data export
- `JSON`: API-consumable format

---

#### 2.2 Check Report Status

Check generation status of report.

**Endpoint:** `GET /analytics/reports/{reportId}/status`

**HTTP Method:** GET

**Description:** Returns current status and download URL for generated report.

**Required Permissions:** `Analytics.view`

**Path Parameters:**
- `reportId` (string, required): Report identifier

**Request Example:**

```
GET /analytics/reports/RPT_20250115_001/status
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response:** `200 OK`

```json
{
  "success": true,
  "data": {
    "reportId": "RPT_20250115_001",
    "reportName": "Engineering Attendance - January 2025",
    "status": "COMPLETED",
    "progress": 100,
    "generatedAt": "2025-01-15T14:32:45Z",
    "fileSize": "2.3 MB",
    "format": "EXCEL",
    "downloadUrl": "https://storage.example.com/reports/RPT_20250115_001.xlsx",
    "downloadExpiry": "2025-01-22T14:32:45Z",
    "emailSent": true,
    "recordCount": 1847,
    "sheets": [
      {
        "name": "Summary",
        "recordCount": 12
      },
      {
        "name": "Department Breakdown",
        "recordCount": 150
      },
      {
        "name": "Daily Details",
        "recordCount": 1685
      }
    ]
  },
  "metadata": {
    "timestamp": "2025-01-15T14:33:00Z",
    "request_id": "req_report_status_001"
  }
}
```

**Status Values:**
- `QUEUED`: Report generation queued
- `GENERATING`: Report being generated
- `COMPLETED`: Report ready for download
- `FAILED`: Generation failed
- `EXPIRED`: Download link expired

---

## Data Models

### Employee Data Model

Complete employee entity structure.

```json
{
  "employeeId": "EMP001",
  "userId": "USR_abc123",
  "personalInfo": {
    "firstName": "John",
    "lastName": "Doe",
    "fullName": "John Doe",
    "email": "john.doe@company.com",
    "phoneNumber": "+1234567890",
    "dateOfBirth": "1990-01-01",
    "gender": "Male",
    "nationality": "American",
    "address": {
      "street": "123 Main St",
      "city": "San Francisco",
      "state": "CA",
      "zipCode": "94102",
      "country": "USA"
    },
    "emergencyContact": {
      "name": "Jane Doe",
      "relationship": "Spouse",
      "phone": "+1234567891",
      "email": "jane.doe@email.com"
    }
  },
  "employmentInfo": {
    "status": "ACTIVE",
    "dateOfJoining": "2024-01-01",
    "dateOfTermination": null,
    "employmentType": "FULL_TIME",
    "probationPeriodMonths": 3,
    "probationEndDate": "2024-04-01",
    "workLocation": "San Francisco Office",
    "locationId": "LOC_SF"
  },
  "organizationalInfo": {
    "departmentId": "DEPT001",
    "departmentName": "Engineering",
    "designation": "Senior Engineer",
    "gradeId": "GRADE_L5",
    "gradeName": "Level 5",
    "bandId": "BAND_E3",
    "bandName": "Engineering Band 3",
    "jobProfile": "Software Engineer",
    "costCenter": "CC_ENG_001",
    "managerId": "EMP100",
    "managerName": "Jane Manager"
  },
  "metadata": {
    "createdAt": "2024-01-01T00:00:00Z",
    "updatedAt": "2024-11-06T10:30:00Z",
    "createdBy": "ADMIN001",
    "updatedBy": "ADMIN001",
    "effectiveFrom": "2024-01-01",
    "effectiveTo": null,
    "version": 3
  }
}
```

---

### Attendance Record Data Model

Daily attendance record structure.

```json
{
  "attendanceId": "ATT_20250115_EMP001_001",
  "employeeId": "EMP001",
  "attendanceDate": "2025-01-15",
  "status": "PRESENT",
  "workLocationType": "OFFICE",
  "workLocation": {
    "locationId": "LOC_SF",
    "locationName": "San Francisco Office",
    "latitude": 37.7749,
    "longitude": -122.4194,
    "address": "123 Market Street, San Francisco",
    "gpsValidated": true,
    "withinGeofence": true,
    "distance": 45
  },    #######
  "shift": {
    "shiftId": "SHIFT_GENERAL",
    "shiftName": "General Shift",
    "shiftStart": "09:00:00",
    "shiftEnd": "18:00:00",
    "graceTime": 15
  },
  "checkIn": {
    "timestamp": "2025-01-15T09:05:00Z",
    "gpsCoordinates": {
      "latitude": 37.7749,
      "longitude": -122.4194
    },
    "deviceInfo": {
      "deviceId": "MOB_12345",
      "deviceType": "MOBILE",
      "ipAddress": "192.168.1.100"
    },
    "validationStatus": "VALIDATED",
    "late": true,
    "lateBy": 5
  },
  "checkOut": {
    "timestamp": "2025-01-15T18:30:00Z",
    "gpsCoordinates": {
      "latitude": 37.7749,
      "longitude": -122.4194
    },
    "deviceInfo": {
      "deviceId": "MOB_12345",
      "deviceType": "MOBILE",
      "ipAddress": "192.168.1.100"
    },
    "validationStatus": "VALIDATED",
    "earlyExit": false
  },
  "workingHours": {
    "regularHours": 9.42,
    "overtimeHours": 0.42,
    "breakDuration": 1.0,
    "netWorkingHours": 8.42
  },
  "metadata": {
    "createdAt": "2025-01-15T09:05:00Z",
    "updatedAt": "2025-01-15T18:30:00Z",
    "calculatedAt": "2025-01-15T18:30:05Z"
  }
}
```

---

### Leave Request Data Model

Leave request entity structure.

```json
{
  "leaveRequestId": "LV_REQ_001",
  "employeeId": "EMP001",
  "employeeName": "John Doe",
  "department": "Engineering",
  "leaveType": "ANNUAL",
  "leaveTypeName": "Annual Leave",
  "startDate": "2025-12-20",
  "endDate": "2025-12-24",
  "durationType": "MULTIPLE_DAYS",
  "numberOfDays": 5.0,
  "halfDayPeriod": null,
  "status": "APPROVED",
  "reason": "Year-end vacation with family",
  "appliedDate": "2024-11-06",
  "approvedDate": "2024-11-07T10:00:00Z",
  "emergencyContact": {
    "name": "Jane Doe",
    "phone": "+1234567891",
    "relationship": "Spouse"
  },
  "attachments": [],
  "approvalWorkflow": {
    "currentStage": "COMPLETED",
    "requiresMultiLevelApproval": false,
    "approvalChain": [
      {
        "approverId": "EMP100",
        "approverName": "Jane Manager",
        "approverRole": "MANAGER",
        "level": 1,
        "status": "APPROVED",
        "actionDate": "2024-11-07T10:00:00Z",
        "comments": "Approved. Have a great vacation!"
      }
    ]
  },
  "balanceImpact": {
    "leaveType": "ANNUAL",
    "balanceBefore": 28.0,
    "balanceAfter": 23.0,
    "deducted": 5.0
  },
  "calendarInfo": {
    "totalDaysSpanned": 5,
    "workingDaysCount": 4,
    "holidaysCount": 1,
    "weekendsCount": 0,
    "holidays": [
      {
        "date": "2024-12-25",
        "name": "Christmas Day"
      }
    ]
  },
  "metadata": {
    "createdAt": "2024-11-06T13:30:00Z",
    "updatedAt": "2024-11-07T10:00:00Z",
    "createdBy": "EMP001",
    "lastModifiedBy": "EMP100"
  }
}
```

---

### Leave Balance Data Model

Employee leave balance structure.

```json
{
  "employeeId": "EMP001",
  "year": 2024,
  "leaveType": "ANNUAL",
  "leaveTypeName": "Annual Leave",
  "opening": 20.0,
  "carryForward": 5.0,
  "accrued": 18.0,
  "granted": 0.0,
  "taken": 12.0,
  "pending": 3.0,
  "available": 28.0,
  "encashed": 0.0,
  "lapsed": 0.0,
  "closing": 31.0,
  "unit": "DAYS",
  "accrualPolicy": {
    "type": "MONTHLY",
    "rate": 1.5,
    "maxAccrual": 30.0,
    "accrualFrequency": "MONTHLY",
    "lastAccrualDate": "2024-11-01",
    "nextAccrualDate": "2024-12-01"
  },
  "carryForwardPolicy": {
    "maxCarryForward": 10.0,
    "carryForwardAllowed": true,
    "expiryDate": "2025-03-31",
    "autoExpiry": true
  },
  "lastUpdated": "2024-11-07T10:00:00Z",
  "metadata": {
    "lastTransactionId": "TRX_LV_001",
    "lastTransactionType": "TAKEN",
    "lastTransactionDate": "2024-11-07"
  }
}
```

---

### Performance Appraisal Data Model

Appraisal record structure.

```json
{
  "appraisalId": "APR_2024_EMP001",
  "cycleId": "CYCLE_2024_ANNUAL",
  "cycleName": "Annual Performance Review 2024",
  "employeeId": "EMP001",
  "employeeName": "John Doe",
  "department": "Engineering",
  "managerId": "MGR001",
  "managerName": "Jane Manager",
  "status": "FINALIZED",
  "currentStage": "COMPLETED",
  "selfAppraisal": {
    "submittedAt": "2024-11-10T14:30:00Z",
    "achievements": [
      "Led the migration of legacy system to microservices architecture",
      "Mentored 3 junior developers",
      "Reduced API response time by 40%"
    ],
    "challenges": [
      "Balancing technical debt with new feature development",
      "Managing cross-team dependencies"
    ],
    "initiatives": [
      "Introduced automated testing framework",
      "Started weekly knowledge-sharing sessions"
    ],
    "learnings": [
      "Completed AWS Solutions Architect certification",
      "Attended DevOps best practices workshop"
    ],
    "goals": {
      "achieved": [
        "Migrate 5 services to cloud (Target: 5, Actual: 7)",
        "Reduce bug count by 30% (Target: 30%, Actual: 42%)"
      ],
      "inProgress": [
        "Implement CI/CD pipeline for all services (70% complete)"
      ]
    },
    "selfRating": 4,
    "comments": "Strong year with significant technical contributions and team growth"
  },
  "hrReview": {
    "reviewerId": "HR001",
    "reviewerName": "HR Manager",
    "reviewedAt": "2024-11-18T10:00:00Z",
    "validation": {
      "formComplete": true,
      "alignmentCheck": true,
      "complianceCheck": true
    },
    "remarks": "Well-documented achievements. Alignment with department goals confirmed.",
    "flagsForManager": []
  },
  "managerReview": {
    "reviewerId": "MGR001",
    "reviewerName": "Jane Manager",
    "reviewedAt": "2024-12-05T14:00:00Z",
    "performanceObservations": "Excellent technical skills and strong team collaboration throughout the year.",
    "strengths": [
      "Problem-solving ability",
      "Code quality and best practices",
      "Mentoring junior team members",
      "Proactive communication"
    ],
    "areasOfImprovement": [
      "Time management for large projects",
      "Documentation completeness",
      "Stakeholder presentation skills"
    ],
    "behavioralFeedback": "Demonstrates strong leadership qualities and team spirit. Consistently goes above and beyond.",
    "collaborationRating": "EXCELLENT",
    "overallRating": "EXCEEDS_EXPECTATIONS",
    "ratingJustification": "Consistently delivered high-quality work, exceeded all quarterly goals, and demonstrated strong leadership.",
    "recommendedActions": [
      "Promotion to Senior Engineer",
      "Leadership training program",
      "Public recognition award"
    ],
    "promotionRecommended": true,
    "trainingRecommended": ["Advanced System Design", "Leadership Essentials"],
    "recognitionType": "PERFORMANCE_BONUS"
  },
  "finalizedAt": "2024-12-05T14:00:00Z",
  "metadata": {
    "createdAt": "2024-11-01T00:00:00Z",
    "updatedAt": "2024-12-05T14:00:00Z"
  }
}
```

---

### Learning Enrollment Data Model

Course enrollment structure.

```json
{
  "enrollmentId": "ENR_20250115_001",
  "courseId": "CRS_AWS_SA_PRO",
  "courseTitle": "AWS Solutions Architect Professional",
  "category": "TECHNICAL",
  "employeeId": "EMP001",
  "employeeName": "John Doe",
  "department": "Engineering",
  "enrollmentType": "SELF",
  "enrollmentDate": "2025-01-15",
  "status": "IN_PROGRESS",
  "startDate": "2025-02-01",
  "expectedCompletionDate": "2025-03-15",
  "completionDate": null,
  "progress": 35,
  "approvalRequired": true,
  "approvedBy": "MGR001",
  "approvalDate": "2025-01-17",
  "assessmentResults": [
    {
      "assessmentId": "ASSESS_001",
      "assessmentName": "Mid-term Assessment",
      "attemptDate": "2025-02-18",
      "score": 78,
      "maxScore": 100,
      "passed": true,
      "passingScore": 70
    }
  ],
  "attendance": {
    "totalSessions": 12,
    "attendedSessions": 8,
    "missedSessions": 0,
    "attendancePercentage": 66.7
  },
  "certificateInfo": {
    "earned": false,
    "certificateId": null,
    "issueDate": null,
    "expiryDate": null
  },
  "metadata": {
    "createdAt": "2025-01-15T11:30:00Z",
    "updatedAt": "2025-02-20T10:00:00Z"
  }
}
```

---

### Certification Data Model

Professional certification structure.

```json
{
  "certificationId": "CERT_001",
  "employeeId": "EMP001",
  "certificationName": "AWS Certified Solutions Architect - Professional",
  "certificationProvider": "Amazon Web Services",
  "category": "TECHNICAL",
  "credentialId": "AWS-PRO-12345",
  "issuedDate": "2025-01-05",
  "expiryDate": "2028-01-05",
  "status": "ACTIVE",
  "validityPeriod": 36,
  "validityUnit": "MONTHS",
  "verificationUrl": "https://aws.amazon.com/verification/12345",
  "certificateUrl": "https://certs.example.com/EMP001_AWS_SA_PRO.pdf",
  "renewalRequired": false,
  "renewalDate": null,
  "daysUntilExpiry": 1095,
  "metadata": {
    "uploadedAt": "2025-01-05T10:00:00Z",
    "verifiedBy": "HR001",
    "verifiedAt": "2025-01-06T09:00:00Z"
  }
}
```

---

## Error Codes Reference

### Standard HTTP Status Codes

| Status Code | Meaning | Usage |
|------------|---------|-------|
| **200** | OK | Successful GET, PUT, PATCH requests |
| **201** | Created | Successful POST requests creating new resources |
| **204** | No Content | Successful DELETE requests |
| **400** | Bad Request | Invalid request syntax or parameters |
| **401** | Unauthorized | Missing or invalid authentication token |
| **403** | Forbidden | Insufficient permissions for the requested action |
| **404** | Not Found | Resource not found |
| **409** | Conflict | Resource conflict (e.g., duplicate entry) |
| **422** | Unprocessable Entity | Valid syntax but semantic validation errors |
| **429** | Too Many Requests | Rate limit exceeded |
| **500** | Internal Server Error | Unexpected server error |
| **503** | Service Unavailable | Temporary service unavailability |

---

### Application Error Codes

#### Authentication & Authorization Errors

| Error Code | HTTP Status | Description | Resolution |
|-----------|-------------|-------------|-----------|
| `AUTH_TOKEN_MISSING` | 401 | Authorization token not provided | Include Bearer token in Authorization header |
| `AUTH_TOKEN_INVALID` | 401 | Invalid or malformed token | Re-authenticate to get valid token |
| `AUTH_TOKEN_EXPIRED` | 401 | Token has expired | Refresh token or re-authenticate |
| `AUTH_INSUFFICIENT_PERMISSIONS` | 403 | User lacks required permissions | Contact administrator for access |
| `AUTH_TENANT_MISMATCH` | 403 | Token tenant doesn't match requested tenant | Use correct tenant token |

#### Validation Errors

| Error Code | HTTP Status | Description | Resolution |
|-----------|-------------|-------------|-----------|
| `VALIDATION_REQUIRED_FIELD` | 422 | Required field missing | Provide all required fields |
| `VALIDATION_INVALID_FORMAT` | 422 | Field format invalid (e.g., date, email) | Use correct format |
| `VALIDATION_INVALID_VALUE` | 422 | Field value out of acceptable range | Provide valid value within range |
| `VALIDATION_DUPLICATE_ENTRY` | 409 | Duplicate record exists | Use unique identifier or update existing |
| `VALIDATION_REFERENCE_NOT_FOUND` | 422 | Referenced entity doesn't exist | Verify referenced IDs exist |
| `VALIDATION_BUSINESS_RULE` | 422 | Business rule validation failed | Review business logic constraints |

#### Attendance Errors

| Error Code | HTTP Status | Description | Resolution |
|-----------|-------------|-------------|-----------|
| `ATT_ALREADY_CHECKED_IN` | 409 | Employee already checked in | Use check-out endpoint |
| `ATT_NOT_CHECKED_IN` | 400 | Cannot check-out without check-in | Check-in first before check-out |
| `ATT_GPS_VALIDATION_FAILED` | 422 | GPS coordinates outside geofence | Verify location or request override |
| `ATT_DUPLICATE_ATTENDANCE` | 409 | Attendance record already exists | Update existing record |
| `ATT_PAST_DATE_NOT_ALLOWED` | 422 | Cannot mark attendance for past dates | Use regularization for past dates |
| `ATT_FUTURE_DATE_NOT_ALLOWED` | 422 | Cannot mark attendance for future dates | Provide valid current or past date |
| `ATT_SHIFT_NOT_ASSIGNED` | 422 | No shift assigned to employee | Assign shift before attendance |

#### Regularization Errors

| Error Code | HTTP Status | Description | Resolution |
|-----------|-------------|-------------|-----------|
| `REG_DUPLICATE_REQUEST` | 409 | Regularization request already exists | Update existing request |
| `REG_OUTSIDE_WINDOW` | 422 | Request outside allowed time window | Submit within allowed window |
| `REG_MAX_REQUESTS_EXCEEDED` | 422 | Maximum monthly requests exceeded | Wait for next month or contact HR |
| `REG_INVALID_REASON` | 422 | Reason doesn't match request type | Provide valid reason for type |
| `REG_APPROVAL_EXPIRED` | 422 | Request expired without action | Resubmit request |

#### Leave Management Errors

| Error Code | HTTP Status | Description | Resolution |
|-----------|-------------|-------------|-----------|
| `LEAVE_INSUFFICIENT_BALANCE` | 422 | Insufficient leave balance | Adjust dates or use different leave type |
| `LEAVE_BLACKOUT_DATE` | 422 | Leave conflicts with blackout dates | Choose different dates |
| `LEAVE_OVERLAP` | 409 | Overlapping leave requests exist | Cancel existing or adjust dates |
| `LEAVE_NOTICE_PERIOD` | 422 | Insufficient advance notice | Submit earlier (e.g., 7 days for annual leave) |
| `LEAVE_MAX_CONSECUTIVE_DAYS` | 422 | Exceeds maximum consecutive days limit | Split leave into multiple requests |
| `LEAVE_ALREADY_STARTED` | 422 | Cannot cancel leave that has started | Contact HR for retroactive cancellation |
| `LEAVE_CANCEL_DEADLINE_PASSED` | 422 | Cancellation deadline passed | Contact manager or HR |
| `LEAVE_APPROVAL_REQUIRED` | 403 | Cannot approve own leave | Manager or HR must approve |
| `LEAVE_NEGATIVE_BALANCE` | 422 | Operation would result in negative balance | Check balance or use leave advance |

#### Comp-Off Errors

| Error Code | HTTP Status | Description | Resolution |
|-----------|-------------|-------------|-----------|
| `COMPOFF_ALREADY_CREDITED` | 409 | Comp-off already credited for this date | Cannot credit twice for same date |
| `COMPOFF_INVALID_DATE` | 422 | Date is not a holiday or weekend | Only holidays/weekends eligible |
| `COMPOFF_NO_ATTENDANCE` | 422 | No attendance record for that date | Mark attendance before crediting |
| `COMPOFF_EXPIRED` | 422 | Comp-off has expired | Cannot use expired comp-off |
| `COMPOFF_INSUFFICIENT_BALANCE` | 422 | Insufficient comp-off balance | Check available comp-off days |

#### Performance Management Errors

| Error Code | HTTP Status | Description | Resolution |
|-----------|-------------|-------------|-----------|
| `PERF_CYCLE_NOT_ACTIVE` | 422 | Appraisal cycle not currently active | Wait for cycle to start |
| `PERF_OUTSIDE_SUBMISSION_WINDOW` | 422 | Submission outside allowed window | Submit within cycle dates |
| `PERF_ALREADY_SUBMITTED` | 409 | Appraisal already submitted | Contact HR to reopen |
| `PERF_INCOMPLETE_FORM` | 422 | Required sections not completed | Complete all mandatory sections |
| `PERF_INVALID_RATING` | 422 | Rating outside defined scale | Use valid rating from scale |
| `PERF_PREREQUISITE_NOT_MET` | 422 | Previous stage not completed | Complete previous stage first |
| `PERF_NOT_AUTHORIZED_REVIEWER` | 403 | Not authorized to review this appraisal | Only assigned reviewer can review |

#### Learning & Development Errors

| Error Code | HTTP Status | Description | Resolution |
|-----------|-------------|-------------|-----------|
| `LRN_COURSE_CAPACITY_FULL` | 409 | Course at full capacity | Join waitlist or choose different course |
| `LRN_ENROLLMENT_CLOSED` | 422 | Enrollment period closed | Choose course with open enrollment |
| `LRN_PREREQUISITES_NOT_MET` | 422 | Prerequisites not completed | Complete prerequisite courses first |
| `LRN_ALREADY_ENROLLED` | 409 | Already enrolled in this course | View existing enrollment |
| `LRN_SCHEDULE_CONFLICT` | 422 | Course conflicts with existing enrollment | Adjust schedule or choose different session |
| `LRN_BUDGET_APPROVAL_REQUIRED` | 422 | Budget approval needed for paid course | Get manager approval |
| `LRN_WITHDRAWAL_DEADLINE_PASSED` | 422 | Cannot withdraw after deadline | Contact training coordinator |
| `LRN_MANDATORY_COURSE_OVERDUE` | 422 | Mandatory course completion overdue | Complete immediately - compliance risk |

#### Report & Analytics Errors

| Error Code | HTTP Status | Description | Resolution |
|-----------|-------------|-------------|-----------|
| `RPT_INVALID_DATE_RANGE` | 422 | Date range invalid or too large | Use valid date range (max 1 year) |
| `RPT_NO_DATA` | 404 | No data found for specified filters | Adjust filters |
| `RPT_GENERATION_FAILED` | 500 | Report generation failed | Retry or contact support |
| `RPT_FORMAT_NOT_SUPPORTED` | 422 | Requested format not supported | Use EXCEL, PDF, CSV, or JSON |
| `RPT_DOWNLOAD_EXPIRED` | 404 | Report download link expired | Regenerate report |

---

### Error Response Format

All error responses follow this structure:

```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": {
      "field_name": "Additional context",
      "suggestion": "How to fix"
    }
  },
  "metadata": {
    "timestamp": "2025-01-15T15:00:00Z",
    "request_id": "req_error_001",
    "trace_id": "trace_abc123"
  }
}
```

**Validation Error with Multiple Fields:**

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "errors": [
      {
        "field": "startDate",
        "message": "Start date must be in future",
        "code": "VALIDATION_INVALID_VALUE"
      },
      {
        "field": "leaveType",
        "message": "Leave type is required",
        "code": "VALIDATION_REQUIRED_FIELD"
      }
    ]
  },
  "metadata": {
    "timestamp": "2025-01-15T15:00:00Z",
    "request_id": "req_validation_001"
  }
}
```

---

## Usage Examples

### Example 1: Employee Onboarding Flow

Complete workflow for onboarding a new employee.

**Step 1: Create User Account**

```http
POST /users
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "username": "john.doe",
  "email": "john.doe@company.com",
  "firstName": "John",
  "lastName": "Doe",
  "password": "SecureP@ssw0rd!",
  "phoneNumber": "+1234567890",
  "status": "ACTIVE"
}
```

**Step 2: Create Employee Profile**

```http
POST /employees
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "userId": "USR_abc123",
  "employeeCode": "EMP001",
  "personalInfo": {
    "firstName": "John",
    "lastName": "Doe",
    "email": "john.doe@company.com",
    "phoneNumber": "+1234567890",
    "dateOfBirth": "1990-01-01"
  },
  "employmentInfo": {
    "dateOfJoining": "2025-02-01",
    "employmentType": "FULL_TIME",
    "probationPeriodMonths": 3
  },
  "organizationalInfo": {
    "departmentId": "DEPT001",
    "designation": "Software Engineer",
    "gradeId": "GRADE_L3",
    "managerId": "EMP100",
    "workLocation": "LOC_SF"
  }
}
```

**Step 3: Assign Role**

```http
POST /users/USR_abc123/roles
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "roleId": "ROLE_EMPLOYEE",
  "effectiveFrom": "2025-02-01",
  "context": "GLOBAL"
}
```

**Step 4: Initialize Leave Balances**

```http
POST /leave/balance/initialize
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "employeeId": "EMP001",
  "year": 2025,
  "balances": [
    {
      "leaveType": "ANNUAL",
      "opening": 20.0,
      "accrualPolicy": {
        "type": "MONTHLY",
        "rate": 1.67
      }
    },
    {
      "leaveType": "SICK",
      "opening": 12.0
    }
  ]
}
```

**Step 5: Assign Shift**

```http
POST /employees/EMP001/shifts
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "shiftId": "SHIFT_GENERAL",
  "effectiveFrom": "2025-02-01",
  "rotationType": "FIXED"
}
```

**Step 6: Enroll in Mandatory Training**

```http
POST /learning/courses/CRS_SEC_001/enroll
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "employeeId": "EMP001",
  "enrollmentType": "MANDATORY",
  "dueDate": "2025-03-01"
}
```

---

### Example 2: Daily Attendance Workflow

**Step 1: Check-In (Morning)**

```http
POST /attendance/checkin
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "employeeId": "EMP001",
  "checkInTime": "2025-01-15T09:05:00Z",
  "workLocationType": "OFFICE",
  "gpsCoordinates": {
    "latitude": 37.7749,
    "longitude": -122.4194
  },
  "deviceInfo": {
    "deviceId": "MOB_12345",
    "deviceType": "MOBILE"
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "attendanceId": "ATT_20250115_EMP001_001",
    "status": "CHECKED_IN",
    "checkInTime": "2025-01-15T09:05:00Z",
    "gpsValidation": "PASSED",
    "lateArrival": true,
    "lateBy": 5,
    "message": "Checked in successfully. You are 5 minutes late."
  }
}
```

**Step 2: Check-Out (Evening)**

```http
POST /attendance/checkout
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "employeeId": "EMP001",
  "checkOutTime": "2025-01-15T18:30:00Z",
  "gpsCoordinates": {
    "latitude": 37.7749,
    "longitude": -122.4194
  },
  "deviceInfo": {
    "deviceId": "MOB_12345",
    "deviceType": "MOBILE"
  }
}
```

**Response:**
```json
{
  "success": true,
  "data": {
    "attendanceId": "ATT_20250115_EMP001_001",
    "status": "CHECKED_OUT",
    "checkOutTime": "2025-01-15T18:30:00Z",
    "totalWorkingHours": 8.42,
    "overtimeHours": 0.42,
    "message": "Checked out successfully. Total working hours: 8.42"
  }
}
```

---

### Example 3: Leave Request & Approval Workflow

**Step 1: Check Leave Balance**

```http
GET /leave/balance/EMP001?year=2025
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Step 2: Submit Leave Request**

```http
POST /leave/requests
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "employeeId": "EMP001",
  "leaveType": "ANNUAL",
  "startDate": "2025-03-10",
  "endDate": "2025-03-14",
  "numberOfDays": 5.0,
  "reason": "Family vacation",
  "emergencyContact": {
    "name": "Jane Doe",
    "phone": "+1234567891"
  }
}
```

**Step 3: Manager Approves Leave** (Manager logs in)

```http
POST /leave/requests/LV_REQ_001/action
Authorization: Bearer {manager_access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "action": "APPROVE",
  "comments": "Approved. Enjoy your vacation!",
  "approverId": "MGR001"
}
```

**Step 4: Employee Views Updated Balance**

```http
GET /leave/balance/EMP001?year=2025
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Response shows updated balance:**
```json
{
  "success": true,
  "data": {
    "leaveType": "ANNUAL",
    "available": 15.0,
    "taken": 5.0,
    "pending": 0.0
  }
}
```

---

### Example 4: Performance Appraisal Cycle

**Step 1: Employee Submits Self-Appraisal**

```http
POST /performance/appraisals/APR_2025_EMP001/self-appraisal
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "employeeId": "EMP001",
  "cycleId": "CYCLE_2025_Q1",
  "achievements": [
    "Delivered 3 major features ahead of schedule",
    "Improved code coverage to 85%"
  ],
  "challenges": [
    "Managing priorities across multiple projects"
  ],
  "selfRating": 4,
  "comments": "Strong quarter with significant deliverables"
}
```

**Step 2: HR Reviews Submission**

```http
POST /performance/appraisals/APR_2025_EMP001/hr-review
Authorization: Bearer {hr_access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "hrReviewerId": "HR001",
  "validation": {
    "formComplete": true,
    "alignmentCheck": true
  },
  "hrRemarks": "Well-documented. Forwarding to manager.",
  "action": "APPROVE_TO_MANAGER"
}
```

**Step 3: Manager Completes Final Review**

```http
POST /performance/appraisals/APR_2025_EMP001/manager-review
Authorization: Bearer {manager_access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "managerReviewerId": "MGR001",
  "performanceObservations": "Consistent high performer with strong technical skills",
  "strengths": [
    "Technical excellence",
    "Team collaboration"
  ],
  "areasOfImprovement": [
    "Time management"
  ],
  "overallRating": "EXCEEDS_EXPECTATIONS",
  "ratingJustification": "Delivered exceptional results exceeding quarterly goals"
}
```

---

### Example 5: Course Enrollment & Completion

**Step 1: Browse Courses**

```http
GET /learning/courses?category=TECHNICAL&level=INTERMEDIATE
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Step 2: View Course Details**

```http
GET /learning/courses/CRS_AWS_SA_PRO
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Step 3: Enroll in Course**

```http
POST /learning/courses/CRS_AWS_SA_PRO/enroll
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "employeeId": "EMP001",
  "enrollmentType": "SELF",
  "reason": "Required for upcoming cloud project",
  "priorityLevel": "HIGH"
}
```

**Step 4: Manager Approves Enrollment**

```http
POST /learning/enrollments/ENR_001/approve
Authorization: Bearer {manager_access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "approverId": "MGR001",
  "comments": "Approved. Relevant for current project.",
  "budgetApproved": true
}
```

**Step 5: Track Progress**

```http
GET /learning/enrollments/ENR_001/progress
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Step 6: Complete Course & Get Certificate**

```http
POST /learning/enrollments/ENR_001/complete
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "completionDate": "2025-03-15",
  "finalScore": 92,
  "feedback": "Excellent course content and delivery"
}
```

**Step 7: View Certificate**

```http
GET /learning/enrollments/ENR_001/certificate
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

---

### Example 6: Hybrid Work Request

**Step 1: Request Work From Home**

```http
POST /attendance/remote-work/request
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "employeeId": "EMP001",
  "requestType": "AD_HOC",
  "startDate": "2025-01-20",
  "endDate": "2025-01-20",
  "workLocationType": "WFH",
  "reason": "Home internet installation appointment",
  "fullDay": true
}
```

**Step 2: Manager Approves**

```http
POST /attendance/remote-work/RWR_001/action
Authorization: Bearer {manager_access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "action": "APPROVE",
  "approverId": "MGR001",
  "comments": "Approved"
}
```

**Step 3: Employee Checks WFH Schedule**

```http
GET /employees/EMP001/hybrid-schedule?start_date=2025-01-20&end_date=2025-01-26
Authorization: Bearer {access_token}
X-Tenant-ID: T001
```

**Step 4: Check-In From Home**

```http
POST /attendance/checkin
Authorization: Bearer {access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "employeeId": "EMP001",
  "checkInTime": "2025-01-20T09:00:00Z",
  "workLocationType": "WFH",
  "gpsCoordinates": {
    "latitude": 37.7849,
    "longitude": -122.4294
  }
}
```

---

### Example 7: Manager Team Dashboard & Report

**Step 1: View Team Dashboard**

```http
GET /analytics/dashboard/manager?date_range=THIS_WEEK
Authorization: Bearer {manager_access_token}
X-Tenant-ID: T001
```

**Step 2: Generate Team Attendance Report**

```http
POST /analytics/reports/generate
Authorization: Bearer {manager_access_token}
X-Tenant-ID: T001
Content-Type: application/json

{
  "reportType": "ATTENDANCE_SUMMARY",
  "reportName": "Team Attendance - January 2025",
  "format": "EXCEL",
  "filters": {
    "startDate": "2025-01-01",
    "endDate": "2025-01-31",
    "managerId": "MGR001"
  },
  "groupBy": ["EMPLOYEE"],
  "metrics": [
    "PRESENT_DAYS",
    "ABSENT_DAYS",
    "LEAVE_DAYS",
    "ATTENDANCE_PERCENTAGE"
  ]
}
```

**Step 3: Check Report Status**

```http
GET /analytics/reports/RPT_001/status
Authorization: Bearer {manager_access_token}
X-Tenant-ID: T001
```

**Step 4: Download Report**

```http
GET {downloadUrl from status response}
Authorization: Bearer {manager_access_token}
```

---

## API Versioning & Deprecation

### Current Version

- **Current API Version**: `v1`
- **Base URLs**: 
  - Production: `https://api.inexus.io/v1/`
  - Staging: `https://api-staging.inexus.io/v1/`

### Version Header

Include API version in request headers:

```http
API-Version: v1
```

### Deprecation Policy

- **Deprecation Notice Period**: Minimum 6 months
- **Support Window**: 12 months after deprecation announcement
- **Migration Guide**: Provided for all breaking changes

### Backward Compatibility

- Minor version updates maintain backward compatibility
- Major version changes may include breaking changes
- Deprecated endpoints return `Deprecated` header:

```http
Deprecated: true
Sunset: Sun, 01 Jun 2025 23:59:59 GMT
Link: <https://api.inexus.io/v2/endpoint>; rel="successor-version"
```

---

## Appendix

### A. Timezone Handling

All timestamps in API responses are in **UTC (ISO 8601 format)**.

**Format**: `YYYY-MM-DDTHH:mm:ss.sssZ`

**Example**: `2025-01-15T14:30:00.000Z`

**Timezone Conversion**: Client applications should convert UTC to local timezone for display.

### B. Pagination Standards

All list endpoints support pagination with consistent parameters:

**Request Parameters**:
- `page` (integer): Page number (1-indexed, default: 1)
- `per_page` (integer): Items per page (default: 50, max: 100)

**Response Format**:
```json
{
  "data": [...],
  "pagination": {
    "page": 1,
    "per_page": 50,
    "total_count": 487,
    "total_pages": 10,
    "has_next": true,
    "has_previous": false,
    "next_page": 2,
    "previous_page": null
  }
}
```

### C. Filtering & Sorting

**Filtering**: Use query parameters matching field names

```http
GET /employees?status=ACTIVE&department=Engineering
```

**Sorting**: Use `sort_by` and `sort_order` parameters

```http
GET /employees?sort_by=dateOfJoining&sort_order=DESC
```

### D. Search

**Full-text Search**: Use `search` or `q` parameter

```http
GET /employees?search=John+Doe
```

**Field-specific Search**: Use field prefix

```http
GET /employees?email=*@company.com
```

### E. Bulk Operations

Batch endpoints accept arrays for bulk operations:

```http
POST /employees/bulk-update
Content-Type: application/json

{
  "updates": [
    {"employeeId": "EMP001", "department": "DEPT002"},
    {"employeeId": "EMP002", "designation": "Senior Engineer"}
  ]
}
```

**Response includes success/failure for each item**:
```json
{
  "success": true,
  "data": {
    "totalProcessed": 2,
    "successful": 2,
    "failed": 0,
    "results": [
      {"employeeId": "EMP001", "status": "SUCCESS"},
      {"employeeId": "EMP002", "status": "SUCCESS"}
    ]
  }
}
```

### F. Webhooks (Future)

Webhook support for real-time event notifications (planned for v1.1):

**Supported Events**:
- `employee.created`
- `employee.updated`
- `attendance.checkin`
- `leave.requested`
- `leave.approved`
- `appraisal.completed`

### G. SDK & Client Libraries

Official SDKs available for:
- **JavaScript/TypeScript**: `npm install @inexus/ipersonnel-sdk`
- **Python**: `pip install inexus-ipersonnel`
- **Java**: Maven/Gradle dependency
- **.NET**: NuGet package

### H. Support & Resources

- **API Documentation**: https://docs.inexus.io/ipersonnel
- **Developer Portal**: https://developer.inexus.io
- **Support Email**: api-support@inexus.io
- **Status Page**: https://status.inexus.io
- **Changelog**: https://docs.inexus.io/changelog

---

**Document Version**: 1.0  
**Last Updated**: November 6, 2024  
**Maintained By**: iNexus Engineering Team

---

*End of API Documentation*