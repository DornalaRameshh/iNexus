# iNexus Serverless Architecture

## Products: iConnect, iPersonnel, iTimeGov

---

## Diagram 1: ASCII Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                         Client Applications                                   │
│              (Web App, Mobile App, API Clients, Third-party)                  │
└──────────────────────────────┬──────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    AWS API Gateway (REST/HTTP API)                           │
│         (Rate Limiting, SSL/TLS, Request Routing, CORS, Auth)                │
│                                                                               │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                      │
│  │ /iconnect/*  │  │/ipersonnel/* │  │ /itimegov/*  │                      │
│  └──────────────┘  └──────────────┘  └──────────────┘                      │
└──────────────────────────────┬──────────────────────────────────────────────┘
                                │
                    ┌───────────┼───────────┐
                    ▼           ▼           ▼
┌───────────────────────┐ ┌──────────────────────┐ ┌──────────────────────┐
│   iConnect Lambda      │ │  iPersonnel Lambda    │ │   iTimeGov Lambda    │
│   (Node.js/Python)     │ │   (Node.js/Python)    │ │   (Node.js/Python)   │
├───────────────────────┤ ├──────────────────────┤ ├──────────────────────┤
│ • Auth Handler         │ │ • Auth Handler       │ │ • Auth Handler       │
│ • Message Service      │ │ • Employee Service   │ │ • Time Entry Service │
│ • Channel Service      │ │ • Attendance Service │ │ • Project Service    │
│ • Notification Service  │ │ • Leave Service       │ │ • Timesheet Service │
│ • File Upload Service   │ │ • Performance Service│ │ • Approval Service   │
│ • Search Service       │ │ • Learning Service   │ │ • Reporting Service  │
│ • Analytics Service    │ │ • Analytics Service  │ │ • Analytics Service  │
└───────────┬────────────┘ └───────────┬──────────┘ └───────────┬────────────┘
            │                         │                       │
            │                         │                       │
            └─────────────┬───────────┴───────────┬───────────┘
                          │                       │
                          ▼                       ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    Shared Services Layer (Lambda)                            │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐          │
│  │  Auth Service    │  │  Policy Engine   │  │  Audit Service   │          │
│  │  (JWT/OAuth)     │  │  (RBAC/ABAC)     │  │  (CloudTrail)    │          │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘          │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────────┐          │
│  │  Notification     │  │  File Storage     │  │  Cache Service   │          │
│  │  (SNS/SES)       │  │  (S3)             │  │  (ElastiCache)   │          │
│  └──────────────────┘  └──────────────────┘  └──────────────────┘          │
└──────────────────────────────┬──────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                         DynamoDB Tables                                      │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐          │
│  │                    iConnect Tables                            │          │
│  │  • MessagesTable, ChannelsTable, UsersTable,                  │          │
│  │    FilesTable, ReactionsTable, ThreadsTable                  │          │
│  └─────────────────────────────────────────────────────────────┘          │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐          │
│  │                   iPersonnel Tables                          │          │
│  │  • MasterDataTable, AttendanceTable, LeaveManagementTable,    │          │
│  │    PerformanceTable, LearningTable, RolesTable,             │          │
│  │    RoleAssignmentsTable, AuditLogTable                        │          │
│  └─────────────────────────────────────────────────────────────┘          │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐          │
│  │                    iTimeGov Tables                            │          │
│  │  • TimeEntriesTable, ProjectsTable, TasksTable,              │          │
│  │    TimesheetsTable, ApprovalsTable, BillingTable             │          │
│  └─────────────────────────────────────────────────────────────┘          │
│                                                                               │
│  ┌─────────────────────────────────────────────────────────────┐          │
│  │                  Shared Tables                                │          │
│  │  • TenantsTable, UsersTable, PermissionsTable                │          │
│  └─────────────────────────────────────────────────────────────┘          │
│                                                                               │
└─────────────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    Supporting AWS Services                                 │
├─────────────────────────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ S3 Buckets   │  │ SQS Queues   │  │ EventBridge   │  │ CloudWatch   │  │
│  │ (Files)      │  │ (Async Jobs) │  │ (Events)      │  │ (Logs/Metrics)│
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │ ElastiCache  │  │ SNS Topics   │  │ SES          │  │ Secrets      │  │
│  │ (Redis)      │  │ (Pub/Sub)    │  │ (Email)      │  │ Manager      │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    Background Processing (Lambda)                           │
├─────────────────────────────────────────────────────────────────────────────┤
│  • Scheduled Jobs (EventBridge Rules)                                       │
│  • Async Message Processing (SQS Consumers)                                 │
│  • File Processing (S3 Event Triggers)                                      │
│  • Report Generation (Step Functions)                                       │
│  • Data Aggregation & Analytics                                             │
└─────────────────────────────────────────────────────────────────────────────┘
```
Recommendation for iNexus (pragmatic + scalable):

 (many small Lambdas) for the high-throughput, clearly separated domains (e.g., TimesheetSubmit, LeaveApply, MessagePost). This gives you blast-radius isolation, clean deployments, and easier concurrency tuning per use case.
---

## Diagram 2: Mermaid Architecture Diagram

```mermaid
graph TB
    subgraph Clients["Client Applications"]
        Web["Web App"]
        Mobile["Mobile App"]
        API["API Clients"]
        ThirdParty["Third-party Integrations"]
    end

    subgraph Gateway["API Gateway Layer"]
        APIGW["AWS API Gateway<br/>(REST/HTTP API)"]
        RateLimit["Rate Limiting"]
        AuthGW["Authentication"]
        CORS["CORS Handler"]
    end

    subgraph iConnect["iConnect Product"]
        IC_Lambda["iConnect Lambda Functions"]
        IC_Auth["Auth Handler"]
        IC_Message["Message Service"]
        IC_Channel["Channel Service"]
        IC_Notify["Notification Service"]
        IC_File["File Upload Service"]
        IC_Search["Search Service"]
    end

    subgraph iPersonnel["iPersonnel Product"]
        IP_Lambda["iPersonnel Lambda Functions"]
        IP_Auth["Auth Handler"]
        IP_Emp["Employee Service"]
        IP_Att["Attendance Service"]
        IP_Leave["Leave Service"]
        IP_Perf["Performance Service"]
        IP_Learn["Learning Service"]
    end

    subgraph iTimeGov["iTimeGov Product"]
        TG_Lambda["iTimeGov Lambda Functions"]
        TG_Auth["Auth Handler"]
        TG_Time["Time Entry Service"]
        TG_Proj["Project Service"]
        TG_Sheet["Timesheet Service"]
        TG_Approve["Approval Service"]
        TG_Report["Reporting Service"]
    end

    subgraph Shared["Shared Services"]
        AuthService["Auth Service<br/>(JWT/OAuth)"]
        PolicyEngine["Policy Engine<br/>(RBAC/ABAC)"]
        AuditService["Audit Service"]
        NotifyService["Notification Service<br/>(SNS/SES)"]
        FileService["File Storage<br/>(S3)"]
        CacheService["Cache Service<br/>(ElastiCache)"]
    end

    subgraph DynamoDB["DynamoDB Tables"]
        subgraph IC_Tables["iConnect Tables"]
            IC_Messages["MessagesTable"]
            IC_Channels["ChannelsTable"]
            IC_Users["UsersTable"]
            IC_Files["FilesTable"]
        end
        
        subgraph IP_Tables["iPersonnel Tables"]
            IP_Master["MasterDataTable"]
            IP_Attend["AttendanceTable"]
            IP_LeaveT["LeaveManagementTable"]
            IP_PerfT["PerformanceTable"]
            IP_LearnT["LearningTable"]
            IP_Roles["RolesTable"]
        end
        
        subgraph TG_Tables["iTimeGov Tables"]
            TG_TimeE["TimeEntriesTable"]
            TG_Projects["ProjectsTable"]
            TG_Tasks["TasksTable"]
            TG_Timesheets["TimesheetsTable"]
        end
        
        subgraph Shared_Tables["Shared Tables"]
            Tenants["TenantsTable"]
            Users["UsersTable"]
            Permissions["PermissionsTable"]
        end
    end

    subgraph AWS_Services["Supporting AWS Services"]
        S3["S3 Buckets<br/>(File Storage)"]
        SQS["SQS Queues<br/>(Async Jobs)"]
        EventBridge["EventBridge<br/>(Events)"]
        CloudWatch["CloudWatch<br/>(Logs/Metrics)"]
        ElastiCache["ElastiCache<br/>(Redis Cache)"]
        SNS["SNS Topics<br/>(Pub/Sub)"]
        SES["SES<br/>(Email)"]
        Secrets["Secrets Manager"]
    end

    subgraph Background["Background Processing"]
        Scheduled["Scheduled Jobs<br/>(EventBridge Rules)"]
        Async["Async Processing<br/>(SQS Consumers)"]
        FileProc["File Processing<br/>(S3 Triggers)"]
        Reports["Report Generation<br/>(Step Functions)"]
    end

    %% Client to Gateway
    Web --> APIGW
    Mobile --> APIGW
    API --> APIGW
    ThirdParty --> APIGW

    %% Gateway Components
    APIGW --> RateLimit
    APIGW --> AuthGW
    APIGW --> CORS

    %% Gateway to Products
    APIGW -->|"/iconnect/*"| IC_Lambda
    APIGW -->|"/ipersonnel/*"| IP_Lambda
    APIGW -->|"/itimegov/*"| TG_Lambda

    %% iConnect Services
    IC_Lambda --> IC_Auth
    IC_Lambda --> IC_Message
    IC_Lambda --> IC_Channel
    IC_Lambda --> IC_Notify
    IC_Lambda --> IC_File
    IC_Lambda --> IC_Search

    %% iPersonnel Services
    IP_Lambda --> IP_Auth
    IP_Lambda --> IP_Emp
    IP_Lambda --> IP_Att
    IP_Lambda --> IP_Leave
    IP_Lambda --> IP_Perf
    IP_Lambda --> IP_Learn

    %% iTimeGov Services
    TG_Lambda --> TG_Auth
    TG_Lambda --> TG_Time
    TG_Lambda --> TG_Proj
    TG_Lambda --> TG_Sheet
    TG_Lambda --> TG_Approve
    TG_Lambda --> TG_Report

    %% Services to Shared Services
    IC_Auth --> AuthService
    IP_Auth --> AuthService
    TG_Auth --> AuthService
    
    IC_Message --> PolicyEngine
    IP_Emp --> PolicyEngine
    TG_Time --> PolicyEngine
    
    IC_Notify --> NotifyService
    IP_Leave --> NotifyService
    TG_Approve --> NotifyService
    
    IC_File --> FileService
    IP_Learn --> FileService
    
    IC_Search --> CacheService
    IP_Att --> CacheService
    TG_Report --> CacheService

    %% Services to DynamoDB
    IC_Message --> IC_Messages
    IC_Channel --> IC_Channels
    IC_File --> IC_Files
    
    IP_Emp --> IP_Master
    IP_Att --> IP_Attend
    IP_Leave --> IP_LeaveT
    IP_Perf --> IP_PerfT
    IP_Learn --> IP_LearnT
    
    TG_Time --> TG_TimeE
    TG_Proj --> TG_Projects
    TG_Sheet --> TG_Timesheets
    
    AuthService --> Users
    PolicyEngine --> Permissions
    AuthService --> Tenants

    %% Shared Services to AWS Services
    FileService --> S3
    NotifyService --> SNS
    NotifyService --> SES
    AuthService --> Secrets
    CacheService --> ElastiCache
    AuditService --> CloudWatch

    %% Background Processing
    EventBridge --> Scheduled
    SQS --> Async
    S3 --> FileProc
    EventBridge --> Reports

    %% Background to Services
    Scheduled --> IP_Att
    Scheduled --> TG_Sheet
    Async --> IC_Notify
    FileProc --> IC_File
    Reports --> TG_Report

    %% Styling
    classDef product fill:#4A90E2,stroke:#2E5C8A,stroke-width:2px,color:#fff
    classDef shared fill:#50C878,stroke:#2D8659,stroke-width:2px,color:#fff
    classDef storage fill:#FF6B6B,stroke:#C92A2A,stroke-width:2px,color:#fff
    classDef aws fill:#FF9900,stroke:#CC7700,stroke-width:2px,color:#fff
    classDef client fill:#9B59B6,stroke:#6C3483,stroke-width:2px,color:#fff

    class IC_Lambda,IP_Lambda,TG_Lambda product
    class AuthService,PolicyEngine,AuditService,NotifyService,FileService,CacheService shared
    class IC_Messages,IC_Channels,IP_Master,IP_Attend,TG_TimeE,TG_Projects storage
    class S3,SQS,EventBridge,CloudWatch,ElastiCache,SNS,SES,Secrets aws
    class Web,Mobile,API,ThirdParty client
```

---

## Architecture Components Summary

### API Gateway Layer
- **AWS API Gateway**: Single entry point for all three products
- Routes: `/iconnect/*`, `/ipersonnel/*`, `/itimegov/*`
- Features: Rate limiting, SSL/TLS, CORS, authentication

### Lambda Functions (Serverless)
- **iConnect**: Message, Channel, Notification, File, Search services
- **iPersonnel**: Employee, Attendance, Leave, Performance, Learning services
- **iTimeGov**: Time Entry, Project, Timesheet, Approval, Reporting services
- **Shared**: Auth, Policy Engine, Audit, Notification, File, Cache services

### DynamoDB Tables
- **iConnect**: 6+ tables (Messages, Channels, Users, Files, Reactions, Threads)
- **iPersonnel**: 8+ tables (MasterData, Attendance, Leave, Performance, Learning, Roles, etc.)
- **iTimeGov**: 6+ tables (TimeEntries, Projects, Tasks, Timesheets, Approvals, Billing)
- **Shared**: 3 tables (Tenants, Users, Permissions)

### Supporting Services
- **S3**: File storage for documents, images, attachments
- **SQS**: Async job processing queues
- **EventBridge**: Event-driven architecture, scheduled jobs
- **CloudWatch**: Logging, monitoring, metrics
- **ElastiCache (Redis)**: Caching layer for performance
- **SNS**: Pub/sub notifications
- **SES**: Email delivery
- **Secrets Manager**: Secure credential storage

### Background Processing
- Scheduled jobs (EventBridge rules)
- Async message processing (SQS consumers)
- File processing (S3 event triggers)
- Report generation (Step Functions)
- Data aggregation and analytics

---

## Key Architecture Principles

1. **Serverless First**: All compute via Lambda functions
2. **Multi-Tenant**: Shared infrastructure with tenant isolation
3. **Event-Driven**: Async processing via SQS and EventBridge
4. **Scalable**: Auto-scaling Lambda and DynamoDB
5. **Secure**: Policy Engine for RBAC/ABAC, Secrets Manager
6. **Observable**: CloudWatch logs and metrics
7. **Cost-Effective**: Pay-per-use serverless model




inexus/
├─ shared/                             # cross-cutting utilities (bundled into every function)
│  ├─ __init__.py
│  ├─ middleware.py                    # with_auth, with_policy, with_audit, response()
│  ├─ policy_iface.py
│  ├─ policy_hrms.py                   # HRMS policy engine
│  ├─ policy_timegov.py                # TimeGov policy engine
│  ├─ db.py                            # DynamoDB helper
│  ├─ events.py                        # EventBridge helper
│  └─ audit.py                         # audit writer
│
├─ services/
│  ├─ ipersonnel/
│  │  └─ functions/
│  │     ├─ leave_apply/
│  │     │  ├─ lambda_handler.py
│  │     │  ├─ __init__.py
│  │     │  ├─ handlers/
│  │     │  │  ├─ __init__.py
│  │     │  │  └─ apply_handler.py
│  │     │  ├─ services/
│  │     │  │  ├─ __init__.py
│  │     │  │  ├─ leave_apply_service.py
│  │     │  │  └─ leave_validation_service.py
│  │     │  ├─ repositories/
│  │     │  │  ├─ __init__.py
│  │     │  │  └─ leave_repo.py
│  │     │  ├─ models/
│  │     │  │  ├─ __init__.py
│  │     │  │  └─ leave_models.py
│  │     │  └─ utils/
│  │     │     ├─ __init__.py
│  │     │     └─ validators.py
│  │     │
│  │     └─ role_assign/
│  │        ├─ lambda_handler.py
│  │        ├─ __init__.py
│  │        ├─ handlers/
│  │        │  ├─ __init__.py
│  │        │  └─ assign_handler.py
│  │        ├─ services/
│  │        │  ├─ __init__.py
│  │        │  ├─ role_assign_service.py
│  │        │  └─ role_validation_service.py
│  │        ├─ repositories/
│  │        │  ├─ __init__.py
│  │        │  └─ roles_repo.py
│  │        ├─ models/
│  │        │  ├─ __init__.py
│  │        │  └─ role_models.py
│  │        └─ utils/
│  │           ├─ __init__.py
│  │           └─ validators.py
│  │
│  └─ itimegov/
│     └─ functions/
│        ├─ timesheet_submit/
│        │  ├─ lambda_handler.py
│        │  ├─ __init__.py
│        │  ├─ handlers/
│        │  │  ├─ __init__.py
│        │  │  └─ submit_handler.py
│        │  ├─ services/
│        │  │  ├─ __init__.py
│        │  │  ├─ timesheet_submit_service.py
│        │  │  └─ idempotency_service.py
│        │  ├─ repositories/
│        │  │  ├─ __init__.py
│        │  │  └─ timesheets_repo.py
│        │  ├─ models/
│        │  │  ├─ __init__.py
│        │  │  └─ timesheet_models.py
│        │  └─ utils/
│        │     ├─ __init__.py
│        │     └─ validators.py
│        │
│        └─ timesheet_approve/
│           ├─ lambda_handler.py
│           ├─ __init__.py
│           ├─ handlers/
│           │  ├─ __init__.py
│           │  └─ approve_handler.py
│           ├─ services/
│           │  ├─ __init__.py
│           │  └─ approval_service.py
│           ├─ repositories/
│           │  ├─ __init__.py
│           │  └─ approvals_repo.py
│           ├─ models/
│           │  ├─ __init__.py
│           │  └─ approval_models.py
│           └─ utils/
│              ├─ __init__.py
│              └─ policy_utils.py
│
├─ infra/
│  └─ serverless.yml                  # map each function to its lambda_handler.py; include shared/** + function dir
│
├─ tests/
│  ├─ ipersonnel/
│  │  ├─ test_leave_apply.py
│  │  └─ test_role_assign.py
│  ├─ itimegov/
│  │  ├─ test_timesheet_submit.py
│  │  └─ test_timesheet_approve.py
│  └─ conftest.py
│
├─ requirements.txt                   # optional; or vendor per-function
└─ README.md



###########api gate way ##########
inexus-api-gateway
├─ /
│  └─ GET /health
│     → simple ping from any lambda / shared
│
├─ /ipersonnel
│  ├─ /ipersonnel/leave
│  │  ├─ POST /ipersonnel/leave/apply
│  │  │   → Lambda: services/ipersonnel/functions/leave_apply/lambda_handler.py
│  │  └─ GET  /ipersonnel/leave/{employeeId}
│  │      → (optional) same lambda or a new read lambda to fetch leave requests
│  │
│  └─ /ipersonnel/roles
│     ├─ POST /ipersonnel/roles/assign
│     │   → Lambda: services/ipersonnel/functions/role_assign/lambda_handler.py
│     └─ GET  /ipersonnel/roles/{userId}
│         → Lambda: (can be in same role_assign package or a light “get roles” lambda)
│
└─ /itimegov
   ├─ /itimegov/timesheets
   │  ├─ POST /itimegov/timesheets/submit
   │  │   → Lambda: services/itimegov/functions/timesheet_submit/lambda_handler.py
   │  ├─ POST /itimegov/timesheets/{id}/approve
   │  │   → Lambda: services/itimegov/functions/timesheet_approve/lambda_handler.py
   │  └─ GET  /itimegov/timesheets/{id}
   │      → (optional) read timesheet details
   │
   └─ (future)
      └─ /itimegov/timesheets/{id}/history
          → Lambda: services/itimegov/functions/timesheet_history (future)
