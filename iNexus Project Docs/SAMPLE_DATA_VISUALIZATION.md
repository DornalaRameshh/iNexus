# iPersonnel DynamoDB - Sample Data Visualization

## 📊 Data Visualization - How Data Looks in Each Table

---

## Table 1: MasterDataTable

### Employee Profile Records

| PK | SK | TenantId | EntityType | EntityId | Status | Data (JSON) | GSI1PK | GSI1SK |
|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#EMP#EMP001` | `PROFILE` | T001 | EMPLOYEE | EMP001 | ACTIVE | `{"employeeCode":"EMP001","firstName":"John","lastName":"Doe","email":"john.doe@company.com","designation":"Senior Software Engineer","department":"DEPT001","grade":"E3","location":"LOC001","joiningDate":"2020-01-15"}` | `TENANT#T001#ENTITY` | `EMPLOYEE#ACTIVE#E3#2020-01-15#EMP001` |
| `TENANT#T001#EMP#EMP002` | `PROFILE` | T001 | EMPLOYEE | EMP002 | ACTIVE | `{"employeeCode":"EMP002","firstName":"Jane","lastName":"Smith","email":"jane.smith@company.com","designation":"Engineering Manager","department":"DEPT001","grade":"E4","location":"LOC001","joiningDate":"2018-06-20"}` | `TENANT#T001#ENTITY` | `EMPLOYEE#ACTIVE#E4#2018-06-20#EMP002` |
| `TENANT#T001#EMP#EMP003` | `PROFILE` | T001 | EMPLOYEE | EMP003 | INACTIVE | `{"employeeCode":"EMP003","firstName":"Bob","lastName":"Johnson","email":"bob.johnson@company.com","designation":"Software Engineer","department":"DEPT002","grade":"E2","location":"LOC002","joiningDate":"2022-03-10","terminationDate":"2024-10-31"}` | `TENANT#T001#ENTITY` | `EMPLOYEE#INACTIVE#E2#2022-03-10#EMP003` |

### Department Records

| PK | SK | TenantId | EntityType | EntityId | Status | Data (JSON) | GSI1PK | GSI1SK |
|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#DEPT#DEPT001` | `METADATA` | T001 | DEPARTMENT | DEPT001 | ACTIVE | `{"departmentCode":"DEPT001","departmentName":"Engineering","headOfDepartment":"EMP002","parentDepartment":null,"location":"LOC001","headcount":45}` | `TENANT#T001#ENTITY` | `DEPARTMENT#ACTIVE##2018-01-01#DEPT001` |
| `TENANT#T001#DEPT#DEPT002` | `METADATA` | T001 | DEPARTMENT | DEPT002 | ACTIVE | `{"departmentCode":"DEPT002","departmentName":"Product Management","headOfDepartment":"EMP015","parentDepartment":"DEPT001","location":"LOC002","headcount":12}` | `TENANT#T001#ENTITY` | `DEPARTMENT#ACTIVE##2019-05-15#DEPT002` |

### Location Records

| PK | SK | TenantId | EntityType | EntityId | Status | Data (JSON) | GSI1PK | GSI1SK |
|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#LOC#LOC001` | `METADATA` | T001 | LOCATION | LOC001 | ACTIVE | `{"locationCode":"LOC001","locationName":"New York Office","address":"123 Broadway, New York, NY 10004","timezone":"America/New_York","capacity":200,"coordinates":{"lat":40.7128,"lng":-74.0060}}` | `TENANT#T001#ENTITY` | `LOCATION#ACTIVE##2018-01-01#LOC001` |

### Holiday Calendar

| PK | SK | TenantId | EntityType | EntityId | Status | Data (JSON) | GSI3PK | GSI3SK |
|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#HOLIDAY#2024` | `HOLIDAY#2024-12-25` | T001 | HOLIDAY | HOL001 | ACTIVE | `{"holidayDate":"2024-12-25","holidayName":"Christmas Day","type":"PUBLIC","locations":["LOC001","LOC002"],"isOptional":false}` | `TENANT#T001#HOLIDAY_DATE` | `2024-12-25` |
| `TENANT#T001#HOLIDAY#2024` | `HOLIDAY#2024-11-28` | T001 | HOLIDAY | HOL002 | ACTIVE | `{"holidayDate":"2024-11-28","holidayName":"Thanksgiving","type":"PUBLIC","locations":["LOC001"],"isOptional":false}` | `TENANT#T001#HOLIDAY_DATE` | `2024-11-28` |

---

## Table 2: AttendanceTable

### Daily Attendance Records

| PK | SK | TenantId | EntityType | EntityId | EmployeeId | Date | Status | Data (JSON) | GSI1PK | GSI1SK |
|----|----|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#DATE#2024-11-07` | `ATTENDANCE#EMP001#2024-11-07T09:15:00Z` | T001 | ATTENDANCE | ATT001 | EMP001 | 2024-11-07 | PRESENT | `{"checkInTime":"2024-11-07T09:15:00Z","checkInLocation":{"lat":40.7128,"lng":-74.0060},"checkOutTime":"2024-11-07T18:30:00Z","workMode":"IN_OFFICE","totalHours":9.25,"isLateArrival":true,"lateBy":15}` | `TENANT#T001#ATTENDANCE` | `2024-11-07#IN_OFFICE#PRESENT#EMP001` |
| `TENANT#T001#DATE#2024-11-07` | `ATTENDANCE#EMP002#2024-11-07T08:55:00Z` | T001 | ATTENDANCE | ATT002 | EMP002 | 2024-11-07 | PRESENT | `{"checkInTime":"2024-11-07T08:55:00Z","checkInLocation":{"lat":40.7128,"lng":-74.0060},"checkOutTime":"2024-11-07T17:45:00Z","workMode":"IN_OFFICE","totalHours":8.83,"isLateArrival":false}` | `TENANT#T001#ATTENDANCE` | `2024-11-07#IN_OFFICE#PRESENT#EMP002` |
| `TENANT#T001#DATE#2024-11-07` | `ATTENDANCE#EMP003#2024-11-07T09:30:00Z` | T001 | ATTENDANCE | ATT003 | EMP003 | 2024-11-07 | PRESENT | `{"checkInTime":"2024-11-07T09:30:00Z","checkInLocation":{"lat":34.0522,"lng":-118.2437},"checkOutTime":"2024-11-07T18:00:00Z","workMode":"WORK_FROM_HOME","totalHours":8.5,"isLateArrival":true,"lateBy":30}` | `TENANT#T001#ATTENDANCE` | `2024-11-07#WORK_FROM_HOME#PRESENT#EMP003` |
| `TENANT#T001#DATE#2024-11-07` | `ATTENDANCE#EMP004` | T001 | ATTENDANCE | ATT004 | EMP004 | 2024-11-07 | ABSENT | `{"reason":"SICK_LEAVE","isPlanned":false}` | `TENANT#T001#ATTENDANCE` | `2024-11-07##ABSENT#EMP004` |

### Attendance Requests (Regularization)

| PK | SK | TenantId | EntityType | EntityId | EmployeeId | Status | Data (JSON) | GSI2PK | GSI2SK |
|----|----|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#EMP#EMP001` | `REQUEST#REG#REQ001#2024-11-06T14:00:00Z` | T001 | REGULARIZATION_REQUEST | REQ001 | EMP001 | PENDING | `{"requestType":"REGULARIZATION","date":"2024-11-05","reason":"Forgot to check-in","requestedCheckIn":"2024-11-05T09:00:00Z","requestedCheckOut":"2024-11-05T18:00:00Z","submittedOn":"2024-11-06T14:00:00Z"}` | `TENANT#T001#REQUEST` | `REGULARIZATION#PENDING#2024-11-06#EMP001#REQ001` |
| `TENANT#T001#EMP#EMP003` | `REQUEST#REMOTE#REQ002#2024-11-01T10:00:00Z` | T001 | REMOTE_WORK_REQUEST | REQ002 | EMP003 | APPROVED | `{"requestType":"REMOTE_WORK","startDate":"2024-11-07","endDate":"2024-11-09","reason":"Home renovation work","approvedBy":"EMP002","approvedOn":"2024-11-01T15:30:00Z"}` | `TENANT#T001#REQUEST` | `REMOTE_WORK#APPROVED#2024-11-01#EMP003#REQ002` |

### Late Arrivals (Sparse GSI4)

| PK | SK | TenantId | EntityType | EntityId | EmployeeId | Data (JSON) | GSI4PK | GSI4SK |
|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#DATE#2024-11-07` | `ATTENDANCE#EMP001#2024-11-07T09:15:00Z` | T001 | ATTENDANCE | ATT001 | EMP001 | `{"lateBy":15,"reason":"Traffic"}` | `TENANT#T001#EXCEPTION` | `LATE_ARRIVAL#2024-11-07#EMP001` |
| `TENANT#T001#DATE#2024-11-07` | `ATTENDANCE#EMP003#2024-11-07T09:30:00Z` | T001 | ATTENDANCE | ATT003 | EMP003 | `{"lateBy":30}` | `TENANT#T001#EXCEPTION` | `LATE_ARRIVAL#2024-11-07#EMP003` |

---

## Table 3: LeaveManagementTable

### Leave Requests

| PK | SK | TenantId | EntityType | EntityId | EmployeeId | Status | Data (JSON) | GSI1PK | GSI1SK |
|----|----|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#EMP#EMP001` | `LEAVE#LV001#2024-11-01T10:00:00Z` | T001 | LEAVE_REQUEST | LV001 | EMP001 | APPROVED | `{"leaveType":"CASUAL_LEAVE","startDate":"2024-11-10","endDate":"2024-11-12","numberOfDays":3,"reason":"Family vacation","appliedOn":"2024-11-01T10:00:00Z","approvedBy":"EMP002","approvedOn":"2024-11-01T14:30:00Z"}` | `TENANT#T001#LEAVE` | `APPROVED#CASUAL_LEAVE#2024-11-01#LV001` |
| `TENANT#T001#EMP#EMP002` | `LEAVE#LV002#2024-10-15T09:00:00Z` | T001 | LEAVE_REQUEST | LV002 | EMP002 | APPROVED | `{"leaveType":"SICK_LEAVE","startDate":"2024-10-20","endDate":"2024-10-22","numberOfDays":3,"reason":"Medical treatment","appliedOn":"2024-10-15T09:00:00Z","approvedBy":"EMP010","approvedOn":"2024-10-15T11:00:00Z","medicalCertificate":true}` | `TENANT#T001#LEAVE` | `APPROVED#SICK_LEAVE#2024-10-15#LV002` |
| `TENANT#T001#EMP#EMP003` | `LEAVE#LV003#2024-11-07T14:00:00Z` | T001 | LEAVE_REQUEST | LV003 | EMP003 | PENDING | `{"leaveType":"CASUAL_LEAVE","startDate":"2024-11-15","endDate":"2024-11-15","numberOfDays":1,"reason":"Personal work","appliedOn":"2024-11-07T14:00:00Z","status":"PENDING_APPROVAL"}` | `TENANT#T001#LEAVE` | `PENDING#CASUAL_LEAVE#2024-11-07#LV003` |

### Leave Balance

| PK | SK | TenantId | EntityType | EntityId | EmployeeId | Data (JSON) | GSI2PK | GSI2SK |
|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#EMP#EMP001` | `BALANCE#2024` | T001 | LEAVE_BALANCE | BAL001 | EMP001 | `{"year":2024,"casualLeave":{"total":12,"used":3,"balance":9},"sickLeave":{"total":10,"used":2,"balance":8},"earnedLeave":{"total":15,"used":5,"balance":10},"compOffBalance":{"total":3,"used":0,"balance":3,"expiring":[{"date":"2024-12-31","days":2}]}}` | `TENANT#T001#BALANCE` | `2024#EMP001` |
| `TENANT#T001#EMP#EMP002` | `BALANCE#2024` | T001 | LEAVE_BALANCE | BAL002 | EMP002 | `{"year":2024,"casualLeave":{"total":12,"used":1,"balance":11},"sickLeave":{"total":10,"used":3,"balance":7},"earnedLeave":{"total":15,"used":8,"balance":7},"compOffBalance":{"total":1,"used":0,"balance":1}}` | `TENANT#T001#BALANCE` | `2024#EMP002` |

### Comp-Off Expiry (Sparse GSI3)

| PK | SK | TenantId | EntityType | EntityId | EmployeeId | Data (JSON) | GSI3PK | GSI3SK |
|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#EMP#EMP001` | `BALANCE#2024` | T001 | LEAVE_BALANCE | BAL001 | EMP001 | `{"compOffBalance":{"balance":3,"expiring":[{"date":"2024-12-31","days":2}]}}` | `TENANT#T001#ALERT` | `COMP_OFF_EXPIRY#HIGH#2024-12-31#EMP001` |

---

## Table 4: PerformanceTable

### Appraisal Records

| PK | SK | TenantId | EntityType | EntityId | EmployeeId | Status | Data (JSON) | GSI1PK | GSI1SK |
|----|----|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#EMP#EMP001` | `APPRAISAL#APR001#2024-Q2` | T001 | APPRAISAL | APR001 | EMP001 | COMPLETED | `{"appraisalPeriod":"2024-Q2","stage":"COMPLETED","rating":"EXCEEDS_EXPECTATIONS","overallScore":4.5,"goals":[{"title":"Deliver Project X","achievement":95}],"completedOn":"2024-07-15","reviewedBy":"EMP002"}` | `TENANT#T001#APPRAISAL` | `COMPLETED#COMPLETED#DEPT001#EXCEEDS_EXPECTATIONS#EMP001` |
| `TENANT#T001#EMP#EMP002` | `APPRAISAL#APR002#2024-Q2` | T001 | APPRAISAL | APR002 | EMP002 | IN_PROGRESS | `{"appraisalPeriod":"2024-Q2","stage":"MANAGER_REVIEW","rating":null,"selfRating":"MEETS_EXPECTATIONS","dueDate":"2024-11-15","startedOn":"2024-10-01"}` | `TENANT#T001#APPRAISAL` | `IN_PROGRESS#MANAGER_REVIEW#DEPT001##EMP002` |

### Goal Records

| PK | SK | TenantId | EntityType | EntityId | EmployeeId | Data (JSON) |
|----|----|----|----|----|----|----| 
| `TENANT#T001#EMP#EMP001` | `GOAL#GOAL001#2024-Q3` | T001 | GOAL | GOAL001 | EMP001 | `{"title":"Reduce API latency by 30%","description":"Optimize database queries","targetDate":"2024-09-30","status":"IN_PROGRESS","progress":65,"kpis":[{"metric":"API P95 latency","target":"<200ms","current":"250ms"}]}` |

### Talent Management (Sparse GSI3)

| PK | SK | TenantId | EntityType | EntityId | EmployeeId | Data (JSON) | GSI3PK | GSI3SK |
|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#EMP#EMP001` | `APPRAISAL#APR001#2024-Q2` | T001 | APPRAISAL | APR001 | EMP001 | `{"rating":"EXCEEDS_EXPECTATIONS","promotionEligible":true}` | `TENANT#T001#TALENT` | `PROMOTION#ELIGIBLE#2024-07-15#EMP001` |

---

## Table 5: LearningTable

### Course Catalog

| PK | SK | TenantId | EntityType | EntityId | Status | Data (JSON) | GSI1PK | GSI1SK |
|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#COURSE#CRS001` | `METADATA` | T001 | COURSE | CRS001 | ACTIVE | `{"courseCode":"CRS001","courseName":"AWS Solutions Architect Professional","category":"CLOUD","duration":40,"instructor":"John Smith","maxSeats":30,"isMandatory":false}` | `TENANT#T001#LEARNING` | `COURSE#CLOUD#ACTIVE##CRS001` |
| `TENANT#T001#COURSE#CRS_SEC_001` | `METADATA` | T001 | COURSE | CRS_SEC_001 | ACTIVE | `{"courseCode":"CRS_SEC_001","courseName":"Security Compliance Training","category":"COMPLIANCE","duration":2,"isMandatory":true,"validityPeriod":365}` | `TENANT#T001#LEARNING` | `COURSE#COMPLIANCE#ACTIVE##CRS_SEC_001` |

### Course Enrollments

| PK | SK | TenantId | EntityType | EntityId | EmployeeId | Status | Data (JSON) | GSI1PK | GSI1SK |
|----|----|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#COURSE#CRS001` | `ENROLLMENT#EMP001#2024-01-15T00:00:00Z` | T001 | ENROLLMENT | ENR001 | EMP001 | IN_PROGRESS | `{"courseId":"CRS001","employeeId":"EMP001","enrolledDate":"2024-01-15","startDate":"2024-01-20","progress":65,"score":null}` | `TENANT#T001#LEARNING` | `ENROLLMENT##IN_PROGRESS#2024-01-15#ENR001` |
| `TENANT#T001#COURSE#CRS_SEC_001` | `ENROLLMENT#EMP002#2024-01-10T00:00:00Z` | T001 | ENROLLMENT | ENR002 | EMP002 | COMPLETED | `{"courseId":"CRS_SEC_001","employeeId":"EMP002","enrolledDate":"2024-01-10","completedDate":"2024-01-12","progress":100,"score":92}` | `TENANT#T001#LEARNING` | `ENROLLMENT##COMPLETED#2024-01-10#ENR002` |

### Employee Skills & Certifications

| PK | SK | TenantId | EntityType | EntityId | EmployeeId | Data (JSON) | GSI2PK | GSI2SK |
|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#EMP#EMP001` | `CERTIFICATION#CERT001#2024-01-01T00:00:00Z` | T001 | CERTIFICATION | CERT001 | EMP001 | `{"certificationName":"AWS Certified Solutions Architect - Professional","issuedBy":"Amazon Web Services","issuedDate":"2024-01-01","expiryDate":"2027-01-01","credentialId":"AWS-SAP-123456"}` | `TENANT#T001#SKILL_CERT` | `CERT#AWS_SOLUTIONS_ARCHITECT#20270101#EMP001` |
| `TENANT#T001#EMP#EMP001` | `SKILL#Python#2024-11-01T00:00:00Z` | T001 | SKILL | SKL001 | EMP001 | `{"skillName":"Python","proficiencyLevel":"EXPERT","yearsOfExperience":8,"lastAssessedOn":"2024-11-01","assessedBy":"EMP002"}` | `TENANT#T001#SKILL_CERT` | `SKILL#Python#99999999#EMP001` |

### Mandatory Course Compliance (Sparse GSI3)

| PK | SK | TenantId | EntityType | EntityId | EmployeeId | Data (JSON) | GSI3PK | GSI3SK |
|----|----|----|----|----|----|----|----|----|
| `TENANT#T001#COURSE#CRS_SEC_001` | `MANDATORY#EMP003#2024-01-10T00:00:00Z` | T001 | MANDATORY_ASSIGNMENT | MAND001 | EMP003 | `{"courseId":"CRS_SEC_001","employeeName":"Bob Johnson","department":"DEPT002","status":"PENDING","assignedDate":"2024-01-10","dueDate":"2024-02-10"}` | `TENANT#T001#LEARNING_ALERT` | `MANDATORY_PENDING#HIGH#2024-02-10#EMP003#CRS_SEC_001` |

---

## Table 6: AuditLogTable

### Audit Records (Write-Sharded)

| PK | SK | TenantId | EventId | Timestamp | UserId | Action | Resource | Status | GSI1PK | GSI1SK |
|----|----|----|----|----|----|----|----|----|----|----| 
| `TENANT#T001#20241107#2` | `AUDIT#2024-11-07T10:30:45.123Z#EVT001` | T001 | EVT001 | 2024-11-07T10:30:45.123Z | EMP001 | UPDATE | USER | SUCCESS | `TENANT#T001#USER#EMP001` | `20241107#2024-11-07T10:30:45.123Z` |
| `TENANT#T001#20241107#5` | `AUDIT#2024-11-07T10:31:12.456Z#EVT002` | T001 | EVT002 | 2024-11-07T10:31:12.456Z | EMP002 | LOGIN | SYSTEM | SUCCESS | `TENANT#T001#USER#EMP002` | `20241107#2024-11-07T10:31:12.456Z` |
| `TENANT#T001#20241107#7` | `AUDIT#2024-11-07T10:32:05.789Z#EVT003` | T001 | EVT003 | 2024-11-07T10:32:05.789Z | EMP003 | LOGIN | SYSTEM | FAILURE | `TENANT#T001#USER#EMP003` | `20241107#2024-11-07T10:32:05.789Z` |

### Resource & Action Audit (GSI2)

| PK | SK | TenantId | EventId | Action | Resource | Status | GSI2PK | GSI2SK |
|----|----|----|----|----|----|----|----|----| 
| `TENANT#T001#20241107#2` | `AUDIT#2024-11-07T10:30:45.123Z#EVT001` | T001 | EVT001 | UPDATE | USER | SUCCESS | `TENANT#T001#AUDIT` | `RESOURCE#USER#EMP002#UPDATE#SUCCESS#20241107#2024-11-07T10:30:45.123Z` |
| `TENANT#T001#20241107#5` | `AUDIT#2024-11-07T10:31:12.456Z#EVT002` | T001 | EVT002 | LOGIN | SYSTEM | SUCCESS | `TENANT#T001#AUDIT` | `ACTION#LOGIN##SUCCESS#20241107#2024-11-07T10:31:12.456Z` |

### Security Investigation (Sparse GSI3)

| PK | SK | TenantId | EventId | Data (JSON) | GSI3PK | GSI3SK |
|----|----|----|----|----|----|----|
| `TENANT#T001#20241107#7` | `AUDIT#2024-11-07T10:32:05.789Z#EVT003` | T001 | EVT003 | `{"action":"LOGIN","status":"FAILURE","ipAddress":"192.168.1.100","attempts":3}` | `TENANT#T001#SECURITY` | `IP#192.168.1.100#20241107#2024-11-07T10:32:05.789Z` |

---

## Table 7: AnalyticsTable

### Daily Metrics

| PK | SK | TenantId | MetricType | ScopeType | ScopeId | Date | Granularity | Metrics (JSON) | GSI1PK | GSI1SK |
|----|----|----|----|----|----|----|----|----|----|----| 
| `TENANT#T001#METRIC#ATTENDANCE#DEPT001` | `DATE#20241107#DAILY` | T001 | ATTENDANCE | DEPARTMENT | DEPT001 | 2024-11-07 | DAILY | `{"totalHeadcount":150,"totalPresent":140,"totalAbsent":5,"totalHalfDay":3,"onLeave":2,"attendancePercentage":93.3,"avgLateArrivals":12,"workFromHome":45,"inOffice":95}` | `TENANT#T001#DASHBOARD` | `DEPARTMENT#DEPT001#ATTENDANCE#20241107` |
| `TENANT#T001#METRIC#ATTENDANCE#ORG001` | `DATE#20241107#DAILY` | T001 | ATTENDANCE | ORG | ORG001 | 2024-11-07 | DAILY | `{"totalHeadcount":500,"totalPresent":465,"totalAbsent":20,"totalHalfDay":10,"onLeave":5,"attendancePercentage":93.0,"avgLateArrivals":38}` | `TENANT#T001#DASHBOARD` | `ORG#ORG001#ATTENDANCE#20241107` |

### Monthly Aggregates

| PK | SK | TenantId | MetricType | ScopeType | ScopeId | Date | Granularity | Metrics (JSON) | GSI1PK | GSI1SK |
|----|----|----|----|----|----|----|----|----|----|----| 
| `TENANT#T001#METRIC#LEAVE#ORG001` | `DATE#20241031#MONTHLY` | T001 | LEAVE | ORG | ORG001 | 2024-10-31 | MONTHLY | `{"leaveRequests":145,"leavePending":8,"leaveApproved":130,"leaveRejected":7,"avgLeaveBalance":8.5,"leaveUtilizationRate":42.3}` | `TENANT#T001#DASHBOARD` | `ORG#ORG001#LEAVE#20241031` |

### Compliance Alerts (Sparse GSI2)

| PK | SK | TenantId | MetricType | Data (JSON) | GSI2PK | GSI2SK |
|----|----|----|----|----|----|----|
| `TENANT#T001#METRIC#ATTENDANCE#DEPT002` | `DATE#20241107#DAILY` | T001 | ATTENDANCE | `{"totalHeadcount":50,"attendancePercentage":78.0,"atRiskEmployees":["EMP045","EMP089"]}` | `TENANT#T001#ALERT` | `LOW_ATTENDANCE#HIGH#20241107` |

---

## 📊 Visual Representation

### MasterDataTable Data Flow
```
Tenant T001
├── Employees (100 records)
│   ├── EMP001 (ACTIVE, Grade E3, Dept DEPT001)
│   ├── EMP002 (ACTIVE, Grade E4, Dept DEPT001)
│   └── EMP003 (INACTIVE, Grade E2, Dept DEPT002)
├── Departments (10 records)
│   ├── DEPT001 (Engineering, 45 employees)
│   └── DEPT002 (Product, 12 employees)
├── Locations (5 records)
│   ├── LOC001 (New York Office, 200 capacity)
│   └── LOC002 (San Francisco Office, 150 capacity)
└── Holidays (20 records)
    ├── 2024-12-25 (Christmas)
    └── 2024-11-28 (Thanksgiving)
```

### AttendanceTable Daily Records
```
Date: 2024-11-07
├── PRESENT (140 employees)
│   ├── IN_OFFICE (95 employees)
│   │   ├── On-time (83)
│   │   └── Late (12) → Populates GSI4 (sparse)
│   ├── WORK_FROM_HOME (45 employees)
│   └── FIELD_WORK (0 employees)
├── ABSENT (5 employees)
├── HALF_DAY (3 employees)
└── ON_LEAVE (2 employees)

Requests:
├── Regularization (5 pending, 20 approved)
├── Remote Work (10 approved)
└── Shift Swap (2 pending)
```

### LeaveManagementTable Balance View
```
Employee EMP001 (2024)
├── Casual Leave: 9/12 remaining
├── Sick Leave: 8/10 remaining
├── Earned Leave: 10/15 remaining
└── Comp-Off: 3 days
    └── Expiring: 2 days on 2024-12-31 → Populates GSI3 (sparse)

Leave Requests:
├── APPROVED (120 requests)
├── PENDING (15 requests)
├── REJECTED (10 requests)
└── CANCELLED (5 requests)
```

---

## 🔍 Key Observations

### 1. **Multi-Tenancy Pattern**
- All PKs start with `TENANT#<tenant_id>`
- Complete data isolation per tenant
- Enables efficient tenant-specific queries

### 2. **Composite Sort Keys**
- Format: `<TYPE>#<STATUS>#<CATEGORY>#<DATE>#<ID>`
- Enables multi-dimensional queries without additional GSIs
- Example: `EMPLOYEE#ACTIVE#E3#2020-01-15#EMP001`

### 3. **Sparse Indexes (5-15% population)**
- GSI4 (Attendance exceptions): Only late arrivals, GPS failures, holiday work
- GSI3 (Leave alerts): Only expiring comp-offs, negative balances
- GSI3 (Performance): Only promotion-eligible, training-needed employees
- GSI3 (Security): Only failed logins, suspicious activity

### 4. **Attribute Overloading**
- Single `REQUEST` entity type serves: Regularization, Remote Work, Shift Swap
- Single `LEARNING` entity serves: Courses, Enrollments, Certifications, Skills
- Reduces entity proliferation

### 5. **Write Sharding (AuditLogTable)**
- PK includes shard suffix: `TENANT#T001#20241107#2`
- Distributes writes across 10 partitions
- Prevents hot partition issues

---

## 📈 Sample Data Statistics

| Table | Total Records | GSIs Populated | Storage (MB) | Daily Writes |
|-------|--------------|----------------|--------------|--------------|
| MasterDataTable | 5,135 | 4 GSIs (100% population) | 710 MB | 500 |
| AttendanceTable | 1,825,000 | 4 GSIs (GSI4: 10% sparse) | 1,278 MB | 5,000 |
| LeaveManagementTable | 365,000 | 3 GSIs (GSI3: 5% sparse) | 852 MB | 2,000 |
| PerformanceTable | 50,000 | 3 GSIs (GSI3: 15% sparse) | 710 MB | 150 |
| LearningTable | 120,000 | 3 GSIs (GSI3: 8% sparse) | 568 MB | 800 |
| AuditLogTable | 3,650,000 | 3 GSIs (GSI3: 10% sparse) | 994 MB | 8,000 |
| AnalyticsTable | 36,500 | 2 GSIs (GSI2: 5% sparse) | 462 MB | 500 |
| **TOTAL** | **6,051,635** | **21 GSIs** | **5,574 MB** | **16,950** |

**Note:** Above statistics are for a 5,000-employee tenant over 1 year.

---

This visualization shows exactly how data is structured in each table, making it easier to understand the query patterns and optimization strategies! 🎯
