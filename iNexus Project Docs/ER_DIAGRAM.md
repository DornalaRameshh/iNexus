# iPersonnel DynamoDB - Entity Relationship Diagram

## 📊 Complete ER Diagram (Mermaid)

```mermaid
erDiagram
    %% ========================================
    %% MASTER DATA ENTITIES
    %% ========================================
    
    TENANT ||--o{ EMPLOYEE : contains
    TENANT ||--o{ DEPARTMENT : contains
    TENANT ||--o{ LOCATION : contains
    TENANT ||--o{ GRADE : contains
    TENANT ||--o{ HOLIDAY : contains
    
    EMPLOYEE ||--o| DEPARTMENT : "belongs to"
    EMPLOYEE ||--o| LOCATION : "works at"
    EMPLOYEE ||--o| GRADE : "has"
    EMPLOYEE ||--o| EMPLOYEE : "reports to (manager)"
    
    DEPARTMENT ||--o| EMPLOYEE : "headed by"
    DEPARTMENT ||--o| DEPARTMENT : "parent dept"
    DEPARTMENT ||--o| LOCATION : "located at"
    
    %% ========================================
    %% ATTENDANCE ENTITIES
    %% ========================================
    
    EMPLOYEE ||--o{ ATTENDANCE : records
    EMPLOYEE ||--o{ ATTENDANCE_REQUEST : submits
    
    ATTENDANCE }o--|| DATE : "for date"
    ATTENDANCE }o--|| LOCATION : "at location"
    
    ATTENDANCE_REQUEST }o--|| ATTENDANCE : regularizes
    
    %% ========================================
    %% LEAVE ENTITIES
    %% ========================================
    
    EMPLOYEE ||--o{ LEAVE_REQUEST : submits
    EMPLOYEE ||--o| LEAVE_BALANCE : has
    
    LEAVE_REQUEST }o--|| LEAVE_TYPE : "of type"
    LEAVE_REQUEST }o--o| EMPLOYEE : "approved by"
    
    LEAVE_BALANCE ||--o{ COMP_OFF : contains
    
    %% ========================================
    %% PERFORMANCE ENTITIES
    %% ========================================
    
    EMPLOYEE ||--o{ APPRAISAL : receives
    EMPLOYEE ||--o{ GOAL : owns
    EMPLOYEE ||--o{ FEEDBACK : receives
    
    APPRAISAL ||--o{ GOAL : includes
    APPRAISAL }o--|| EMPLOYEE : "reviewed by"
    
    GOAL ||--o{ KPI : "measured by"
    
    %% ========================================
    %% LEARNING ENTITIES
    %% ========================================
    
    EMPLOYEE ||--o{ ENROLLMENT : enrolls
    EMPLOYEE ||--o{ CERTIFICATION : earns
    EMPLOYEE ||--o{ SKILL : has
    
    COURSE ||--o{ ENROLLMENT : has
    COURSE ||--o{ WAITLIST : has
    COURSE ||--o{ MANDATORY_ASSIGNMENT : requires
    
    ENROLLMENT }o--|| COURSE : "for course"
    
    CERTIFICATION }o--|| CERTIFICATION_TYPE : "of type"
    
    SKILL }o--|| SKILL_TYPE : "of type"
    
    %% ========================================
    %% AUDIT ENTITIES
    %% ========================================
    
    EMPLOYEE ||--o{ AUDIT_LOG : generates
    
    AUDIT_LOG }o--|| ACTION_TYPE : "action"
    AUDIT_LOG }o--|| RESOURCE_TYPE : "on resource"
    AUDIT_LOG }o--o| SESSION : "in session"
    
    %% ========================================
    %% ANALYTICS ENTITIES
    %% ========================================
    
    TENANT ||--o{ ANALYTICS_METRIC : has
    DEPARTMENT ||--o{ ANALYTICS_METRIC : has
    EMPLOYEE ||--o{ ANALYTICS_METRIC : "manages (for team)"
    
    ANALYTICS_METRIC ||--o{ COMPLIANCE_ALERT : triggers
    
    %% ========================================
    %% ENTITY DEFINITIONS
    %% ========================================
    
    TENANT {
        string TenantId PK
        string TenantName
        string SubscriptionTier
        string Status
        date CreatedAt
    }
    
    EMPLOYEE {
        string EmployeeId PK
        string EmployeeCode
        string FirstName
        string LastName
        string Email
        string Phone
        string Status
        string Department FK
        string Location FK
        string Grade FK
        string Manager FK
        date JoiningDate
        date DateOfBirth
    }
    
    DEPARTMENT {
        string DepartmentId PK
        string DepartmentCode
        string DepartmentName
        string HeadOfDepartment FK
        string ParentDepartment FK
        string Location FK
        int Headcount
        string Status
    }
    
    LOCATION {
        string LocationId PK
        string LocationCode
        string LocationName
        string Address
        string Timezone
        int Capacity
        object Coordinates
    }
    
    GRADE {
        string GradeId PK
        string GradeCode
        string GradeName
        int Level
        object SalaryRange
        object Benefits
    }
    
    HOLIDAY {
        string HolidayId PK
        date HolidayDate
        string HolidayName
        string Type
        array Locations
        boolean IsOptional
    }
    
    ATTENDANCE {
        string AttendanceId PK
        string EmployeeId FK
        date Date
        datetime CheckInTime
        datetime CheckOutTime
        string Status
        string WorkMode
        float TotalHours
        boolean IsLateArrival
        int LateBy
        object CheckInLocation
        object CheckOutLocation
    }
    
    ATTENDANCE_REQUEST {
        string RequestId PK
        string EmployeeId FK
        string RequestType
        date Date
        string Status
        string Reason
        datetime RequestedCheckIn
        datetime RequestedCheckOut
        string ApprovedBy FK
        datetime ApprovedOn
    }
    
    LEAVE_REQUEST {
        string LeaveId PK
        string EmployeeId FK
        string LeaveType FK
        date StartDate
        date EndDate
        float NumberOfDays
        string Status
        string Reason
        string ApprovedBy FK
        datetime AppliedOn
        datetime ApprovedOn
    }
    
    LEAVE_TYPE {
        string LeaveTypeId PK
        string LeaveTypeName
        string LeaveTypeCode
        int AnnualQuota
        boolean IsCarryForward
        int MaxCarryForward
    }
    
    LEAVE_BALANCE {
        string BalanceId PK
        string EmployeeId FK
        int Year
        object CasualLeave
        object SickLeave
        object EarnedLeave
        object CompOffBalance
    }
    
    COMP_OFF {
        string CompOffId PK
        string EmployeeId FK
        date EarnedDate
        date ExpiryDate
        float Days
        string Status
        string Reason
    }
    
    APPRAISAL {
        string AppraisalId PK
        string EmployeeId FK
        string AppraisalPeriod
        string Stage
        string Status
        string Rating
        float OverallScore
        string ReviewedBy FK
        datetime CompletedOn
        date DueDate
    }
    
    GOAL {
        string GoalId PK
        string EmployeeId FK
        string AppraisalId FK
        string Title
        string Description
        date TargetDate
        string Status
        int Progress
        array KPIs
    }
    
    KPI {
        string KpiId PK
        string GoalId FK
        string Metric
        string Target
        string Current
        string Unit
    }
    
    FEEDBACK {
        string FeedbackId PK
        string EmployeeId FK
        string GivenBy FK
        string FeedbackType
        string Content
        int Rating
        datetime GivenOn
    }
    
    COURSE {
        string CourseId PK
        string CourseCode
        string CourseName
        string Category
        int Duration
        string Instructor
        int MaxSeats
        boolean IsMandatory
        string Status
    }
    
    ENROLLMENT {
        string EnrollmentId PK
        string CourseId FK
        string EmployeeId FK
        date EnrolledDate
        date StartDate
        date CompletedDate
        string Status
        int Progress
        float Score
    }
    
    CERTIFICATION {
        string CertificationId PK
        string EmployeeId FK
        string CertificationName FK
        string IssuedBy
        date IssuedDate
        date ExpiryDate
        string CredentialId
        string VerificationUrl
    }
    
    CERTIFICATION_TYPE {
        string CertificationTypeId PK
        string CertificationName
        string IssuingAuthority
        int ValidityPeriod
        string Category
    }
    
    SKILL {
        string SkillId PK
        string EmployeeId FK
        string SkillName FK
        string ProficiencyLevel
        int YearsOfExperience
        date LastAssessedOn
        string AssessedBy FK
    }
    
    SKILL_TYPE {
        string SkillTypeId PK
        string SkillName
        string Category
        array ProficiencyLevels
    }
    
    MANDATORY_ASSIGNMENT {
        string AssignmentId PK
        string CourseId FK
        string EmployeeId FK
        date AssignedDate
        date DueDate
        date CompletedDate
        string Status
        string Reason
    }
    
    WAITLIST {
        string WaitlistId PK
        string CourseId FK
        string EmployeeId FK
        int Position
        datetime JoinedOn
        string Status
    }
    
    AUDIT_LOG {
        string EventId PK
        string UserId FK
        datetime Timestamp
        string Action FK
        string Resource FK
        string ResourceId
        string Status
        string IpAddress
        string UserAgent
        string SessionId FK
        object Changes
    }
    
    ACTION_TYPE {
        string ActionId PK
        string ActionName
        string Category
        string RiskLevel
    }
    
    RESOURCE_TYPE {
        string ResourceId PK
        string ResourceName
        string Category
    }
    
    SESSION {
        string SessionId PK
        string UserId FK
        datetime StartTime
        datetime EndTime
        string IpAddress
        string DeviceInfo
    }
    
    ANALYTICS_METRIC {
        string MetricId PK
        string MetricType
        string ScopeType
        string ScopeId
        date Date
        string Granularity
        object Metrics
        datetime CalculatedAt
        int Confidence
    }
    
    COMPLIANCE_ALERT {
        string AlertId PK
        string AlertType
        string Priority
        date Date
        string ScopeId
        object Details
        string Status
    }
```

---

## 🔄 Relationship Details

### **One-to-Many Relationships**

#### **TENANT relationships**
- **TENANT → EMPLOYEE**: One tenant has many employees
- **TENANT → DEPARTMENT**: One tenant has many departments
- **TENANT → LOCATION**: One tenant has many locations
- **TENANT → HOLIDAY**: One tenant has many holidays

#### **EMPLOYEE relationships**
- **EMPLOYEE → ATTENDANCE**: One employee has many attendance records
- **EMPLOYEE → LEAVE_REQUEST**: One employee has many leave requests
- **EMPLOYEE → APPRAISAL**: One employee has many appraisals
- **EMPLOYEE → GOAL**: One employee has many goals
- **EMPLOYEE → ENROLLMENT**: One employee has many course enrollments
- **EMPLOYEE → CERTIFICATION**: One employee has many certifications
- **EMPLOYEE → SKILL**: One employee has many skills
- **EMPLOYEE → AUDIT_LOG**: One employee generates many audit logs

#### **COURSE relationships**
- **COURSE → ENROLLMENT**: One course has many enrollments
- **COURSE → WAITLIST**: One course has many waitlist entries
- **COURSE → MANDATORY_ASSIGNMENT**: One course has many mandatory assignments

### **One-to-One Relationships**

- **EMPLOYEE → LEAVE_BALANCE**: One employee has one leave balance per year
- **EMPLOYEE → DEPARTMENT**: One employee belongs to one department
- **EMPLOYEE → LOCATION**: One employee works at one location
- **EMPLOYEE → GRADE**: One employee has one grade
- **EMPLOYEE → EMPLOYEE** (self-referencing): One employee reports to one manager

### **Many-to-One Relationships**

- **ATTENDANCE → DATE**: Many attendance records for one date
- **LEAVE_REQUEST → LEAVE_TYPE**: Many leave requests of one type
- **APPRAISAL → EMPLOYEE** (reviewer): Many appraisals reviewed by one employee
- **GOAL → APPRAISAL**: Many goals belong to one appraisal
- **ENROLLMENT → COURSE**: Many enrollments for one course
- **CERTIFICATION → CERTIFICATION_TYPE**: Many certifications of one type
- **SKILL → SKILL_TYPE**: Many skills of one type

### **Many-to-Many Relationships** (via junction tables)

- **EMPLOYEE ↔ COURSE** (via ENROLLMENT): Employees enroll in multiple courses, courses have multiple enrollees
- **EMPLOYEE ↔ SKILL_TYPE** (via SKILL): Employees have multiple skills, skills belong to multiple employees

---

## 🎯 Simplified Relationship Diagram

```mermaid
graph TD
    %% Core Entities
    T[TENANT] --> E[EMPLOYEE]
    T --> D[DEPARTMENT]
    T --> L[LOCATION]
    T --> H[HOLIDAY]
    
    E --> ATT[ATTENDANCE]
    E --> LV[LEAVE REQUEST]
    E --> APR[APPRAISAL]
    E --> LRN[LEARNING]
    E --> AUD[AUDIT LOG]
    
    %% Department hierarchy
    D --> E
    D --> D2[Parent Department]
    D --> L
    
    %% Attendance module
    ATT --> ATT_REQ[Attendance Requests]
    ATT --> L
    
    %% Leave module
    LV --> LV_BAL[Leave Balance]
    LV --> LV_TYPE[Leave Type]
    LV_BAL --> COMP[Comp-Off]
    
    %% Performance module
    APR --> G[Goals]
    APR --> FB[Feedback]
    G --> KPI[KPIs]
    
    %% Learning module
    LRN --> C[Courses]
    LRN --> CERT[Certifications]
    LRN --> SK[Skills]
    C --> ENR[Enrollments]
    C --> WAIT[Waitlist]
    
    %% Analytics
    T --> AN[Analytics Metrics]
    D --> AN
    AN --> AL[Compliance Alerts]
    
    %% Styling
    style T fill:#ff9999
    style E fill:#99ccff
    style ATT fill:#99ff99
    style LV fill:#ffcc99
    style APR fill:#cc99ff
    style LRN fill:#ffff99
    style AUD fill:#ff99cc
    style AN fill:#99ffcc
```

---

## 📋 Entity Cardinality Summary

| Parent Entity | Child Entity | Relationship | Cardinality |
|---------------|--------------|--------------|-------------|
| **TENANT** | EMPLOYEE | contains | 1:N |
| **TENANT** | DEPARTMENT | contains | 1:N |
| **TENANT** | LOCATION | contains | 1:N |
| **TENANT** | HOLIDAY | contains | 1:N |
| **EMPLOYEE** | ATTENDANCE | records | 1:N |
| **EMPLOYEE** | LEAVE_REQUEST | submits | 1:N |
| **EMPLOYEE** | LEAVE_BALANCE | has | 1:1 |
| **EMPLOYEE** | APPRAISAL | receives | 1:N |
| **EMPLOYEE** | GOAL | owns | 1:N |
| **EMPLOYEE** | ENROLLMENT | enrolls | 1:N |
| **EMPLOYEE** | CERTIFICATION | earns | 1:N |
| **EMPLOYEE** | SKILL | has | 1:N |
| **EMPLOYEE** | AUDIT_LOG | generates | 1:N |
| **EMPLOYEE** | EMPLOYEE (manager) | reports to | N:1 |
| **DEPARTMENT** | EMPLOYEE | employs | 1:N |
| **DEPARTMENT** | DEPARTMENT (parent) | has sub-dept | 1:N |
| **DEPARTMENT** | LOCATION | located at | N:1 |
| **LOCATION** | EMPLOYEE | hosts | 1:N |
| **LOCATION** | DEPARTMENT | hosts | 1:N |
| **COURSE** | ENROLLMENT | has | 1:N |
| **COURSE** | WAITLIST | has | 1:N |
| **COURSE** | MANDATORY_ASSIGNMENT | requires | 1:N |
| **APPRAISAL** | GOAL | includes | 1:N |
| **GOAL** | KPI | measured by | 1:N |
| **LEAVE_BALANCE** | COMP_OFF | contains | 1:N |
| **SESSION** | AUDIT_LOG | contains | 1:N |
| **ANALYTICS_METRIC** | COMPLIANCE_ALERT | triggers | 1:N |

---

## 🔍 DynamoDB Access Pattern Mapping

### **How ER relationships map to DynamoDB patterns:**

```mermaid
graph LR
    %% 1-to-1 relationships
    A[1:1 Relationship<br/>EMPLOYEE → LEAVE_BALANCE] --> B[Same PK<br/>Different SK]
    B --> C[PK: TENANT#T001#EMP#EMP001<br/>SK: BALANCE#2024]
    
    %% 1-to-N relationships
    D[1:N Relationship<br/>EMPLOYEE → ATTENDANCE] --> E[Query with SK prefix]
    E --> F[PK: TENANT#T001#EMP#EMP001<br/>SK begins_with 'ATTENDANCE#']
    
    %% N-to-N relationships
    G[N:N Relationship<br/>EMPLOYEE ↔ COURSE] --> H[Junction entity<br/>ENROLLMENT]
    H --> I[Query via GSI<br/>GSI1: COURSE + ENROLLMENT status]
    
    %% Parent-child hierarchies
    J[Hierarchy<br/>DEPARTMENT → Sub-dept] --> K[Recursive PK/SK]
    K --> L[PK: TENANT#T001#DEPT#DEPT001<br/>Parent: DEPT#PARENT_ID]
```

---

## 📊 Advanced ER Diagram with GSI Mapping

```mermaid
erDiagram
    EMPLOYEE ||--o{ ATTENDANCE : "1:N via PK/SK"
    EMPLOYEE ||--o{ LEAVE_REQUEST : "1:N via PK/SK"
    EMPLOYEE ||--o| LEAVE_BALANCE : "1:1 via PK/SK"
    
    ATTENDANCE }o--|| GSI1_UNIVERSAL_ATTENDANCE : "Query by Date+Status"
    ATTENDANCE }o--|| GSI2_REQUEST_MANAGEMENT : "Query by Request Type"
    ATTENDANCE }o--o| GSI4_EXCEPTIONS : "Sparse: Late/GPS failures"
    
    LEAVE_REQUEST }o--|| GSI1_LEAVE_STATUS : "Query by Status+Type"
    LEAVE_REQUEST }o--|| GSI2_BALANCE : "Query Balance"
    LEAVE_BALANCE }o--o| GSI3_ALERTS : "Sparse: Expiring Comp-off"
    
    EMPLOYEE }o--|| GSI1_UNIVERSAL_ENTITY : "Query by Type+Status+Grade"
    
    APPRAISAL }o--|| GSI1_APPRAISAL_STATUS : "Query by Stage+Status"
    APPRAISAL }o--|| GSI2_REVIEW_QUEUE : "Query Pending Reviews"
    APPRAISAL }o--o| GSI3_TALENT : "Sparse: Promotion eligible"
    
    COURSE }o--|| GSI1_LEARNING : "Query by Category+Status"
    ENROLLMENT }o--|| GSI1_LEARNING : "Query by Status"
    CERTIFICATION }o--|| GSI2_SKILL_CERT : "Query by Name+Expiry"
    SKILL }o--|| GSI2_SKILL_CERT : "Query by Name+Proficiency"
    MANDATORY_ASSIGNMENT }o--o| GSI3_COMPLIANCE : "Sparse: Pending"
    
    AUDIT_LOG }o--|| GSI1_USER_ACTIVITY : "Query by User+Date"
    AUDIT_LOG }o--|| GSI2_RESOURCE_AUDIT : "Query by Resource+Action"
    AUDIT_LOG }o--o| GSI3_SECURITY : "Sparse: Failed logins"
    
    ANALYTICS_METRIC }o--|| GSI1_DASHBOARD : "Query by Scope+Metric+Date"
    COMPLIANCE_ALERT }o--o| GSI2_ALERTS : "Sparse: Compliance issues"
```

---

## 🎯 Key ER Design Principles

### **1. Multi-Tenancy Isolation**
```
All entities include TenantId
PK always starts with: TENANT#<tenant_id>#...
Complete data isolation via partition key prefix
```

### **2. Hierarchical Relationships**
```
Parent-Child: DEPARTMENT → Sub-departments
Self-Referencing: EMPLOYEE → Manager (also employee)
Stored as: ParentDepartment or ManagerId attribute
```

### **3. Temporal Relationships**
```
Historical tracking: APPRAISAL (yearly), LEAVE_BALANCE (yearly)
Time-series: ATTENDANCE (daily), AUDIT_LOG (timestamp)
Composite SK includes: <DATE>#<TIMESTAMP>#<ID>
```

### **4. Sparse Relationships**
```
Exceptions only: Late arrivals (10%), GPS failures (5%)
Compliance alerts: Expiring comp-off (8%), Overdue appraisals (15%)
Sparse GSIs reduce storage by 85-95%
```

### **5. Polymorphic Relationships**
```
ATTENDANCE_REQUEST serves: Regularization, Remote Work, Shift Swap
Single entity type with RequestType attribute
Enables attribute overloading pattern
```

---

This ER diagram comprehensively shows all relationships, cardinalities, and how they map to DynamoDB access patterns! 🎯
