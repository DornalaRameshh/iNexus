# iPersonnel DynamoDB Implementation Guide

## 🎯 Quick Start - First Day Tasks

### 1. Create Base Tables (30 minutes)

#### MasterDataTable
```bash
aws dynamodb create-table \
  --table-name iPersonnel_MasterData \
  --attribute-definitions \
    AttributeName=PK,AttributeType=S \
    AttributeName=SK,AttributeType=S \
    AttributeName=GSI1PK,AttributeType=S \
    AttributeName=GSI1SK,AttributeType=S \
  --key-schema \
    AttributeName=PK,KeyType=HASH \
    AttributeName=SK,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes \
    "[
      {
        \"IndexName\": \"GSI1\",
        \"KeySchema\": [
          {\"AttributeName\":\"GSI1PK\",\"KeyType\":\"HASH\"},
          {\"AttributeName\":\"GSI1SK\",\"KeyType\":\"RANGE\"}
        ],
        \"Projection\": {\"ProjectionType\":\"ALL\"}
      }
    ]" \
  --tags Key=Environment,Value=Development Key=Project,Value=iPersonnel
```

#### AttendanceTable
```bash
aws dynamodb create-table \
  --table-name iPersonnel_Attendance \
  --attribute-definitions \
    AttributeName=PK,AttributeType=S \
    AttributeName=SK,AttributeType=S \
    AttributeName=GSI1PK,AttributeType=S \
    AttributeName=GSI1SK,AttributeType=S \
  --key-schema \
    AttributeName=PK,KeyType=HASH \
    AttributeName=SK,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes \
    "[
      {
        \"IndexName\": \"GSI1\",
        \"KeySchema\": [
          {\"AttributeName\":\"GSI1PK\",\"KeyType\":\"HASH\"},
          {\"AttributeName\":\"GSI1SK\",\"KeyType\":\"RANGE\"}
        ],
        \"Projection\": {\"ProjectionType\":\"ALL\"}
      }
    ]" \
  --tags Key=Environment,Value=Development Key=Project,Value=iPersonnel
```

#### LeaveManagementTable
```bash
aws dynamodb create-table \
  --table-name iPersonnel_LeaveManagement \
  --attribute-definitions \
    AttributeName=PK,AttributeType=S \
    AttributeName=SK,AttributeType=S \
    AttributeName=GSI1PK,AttributeType=S \
    AttributeName=GSI1SK,AttributeType=S \
  --key-schema \
    AttributeName=PK,KeyType=HASH \
    AttributeName=SK,KeyType=RANGE \
  --billing-mode PAY_PER_REQUEST \
  --global-secondary-indexes \
    "[
      {
        \"IndexName\": \"GSI1\",
        \"KeySchema\": [
          {\"AttributeName\":\"GSI1PK\",\"KeyType\":\"HASH\"},
          {\"AttributeName\":\"GSI1SK\",\"KeyType\":\"RANGE\"}
        ],
        \"Projection\": {\"ProjectionType\":\"ALL\"}
      }
    ]" \
  --tags Key=Environment,Value=Development Key=Project,Value=iPersonnel
```

---

### 2. Insert Sample Data (15 minutes)

#### Sample Employee Record
```json
{
  "PK": "TENANT#T001#EMP#EMP001",
  "SK": "PROFILE",
  "TenantId": "T001",
  "EntityType": "EMPLOYEE",
  "EntityId": "EMP001",
  "Status": "ACTIVE",
  "Data": {
    "employeeCode": "EMP001",
    "firstName": "John",
    "lastName": "Doe",
    "email": "john.doe@company.com",
    "phone": "+1-555-0100",
    "dateOfBirth": "1990-05-15",
    "gender": "MALE",
    "joiningDate": "2020-01-15",
    "designation": "Senior Software Engineer",
    "department": "DEPT001",
    "departmentName": "Engineering",
    "grade": "E3",
    "location": "LOC001",
    "locationName": "New York Office",
    "manager": "EMP010",
    "workEmail": "john.doe@company.com",
    "employmentType": "FULL_TIME"
  },
  "GSI1PK": "TENANT#T001#ENTITY",
  "GSI1SK": "EMPLOYEE#ACTIVE#E3#2020-01-15#EMP001",
  "CreatedAt": "2020-01-15T10:00:00Z",
  "UpdatedAt": "2024-11-07T10:00:00Z"
}
```

#### Sample Attendance Record
```json
{
  "PK": "TENANT#T001#DATE#2024-11-07",
  "SK": "ATTENDANCE#EMP001#2024-11-07T09:15:00Z",
  "TenantId": "T001",
  "EntityType": "ATTENDANCE",
  "EntityId": "ATT001",
  "EmployeeId": "EMP001",
  "Date": "2024-11-07",
  "Status": "PRESENT",
  "Data": {
    "checkInTime": "2024-11-07T09:15:00Z",
    "checkInLocation": {
      "latitude": 40.7128,
      "longitude": -74.0060,
      "address": "New York Office"
    },
    "checkInMode": "GPS",
    "checkOutTime": "2024-11-07T18:30:00Z",
    "workMode": "IN_OFFICE",
    "totalHours": 9.25,
    "isLateArrival": true,
    "lateBy": 15
  },
  "GSI1PK": "TENANT#T001#ATTENDANCE",
  "GSI1SK": "2024-11-07#IN_OFFICE#PRESENT#EMP001",
  "CreatedAt": "2024-11-07T09:15:00Z",
  "UpdatedAt": "2024-11-07T18:30:00Z"
}
```

#### Sample Leave Request
```json
{
  "PK": "TENANT#T001#EMP#EMP001",
  "SK": "LEAVE#LV001#2024-11-01T10:00:00Z",
  "TenantId": "T001",
  "EntityType": "LEAVE_REQUEST",
  "EntityId": "LV001",
  "EmployeeId": "EMP001",
  "Status": "APPROVED",
  "Data": {
    "leaveType": "CASUAL_LEAVE",
    "startDate": "2024-11-10",
    "endDate": "2024-11-12",
    "numberOfDays": 3,
    "reason": "Family vacation",
    "appliedOn": "2024-11-01T10:00:00Z",
    "approvedBy": "EMP010",
    "approvedOn": "2024-11-01T14:30:00Z",
    "managerComments": "Approved"
  },
  "GSI1PK": "TENANT#T001#LEAVE",
  "GSI1SK": "APPROVED#CASUAL_LEAVE#2024-11-01#LV001",
  "CreatedAt": "2024-11-01T10:00:00Z",
  "UpdatedAt": "2024-11-01T14:30:00Z"
}
```

---

### 3. Test Basic Queries (15 minutes)

#### Query 1: Get Employee Profile
```javascript
const params = {
  TableName: 'iPersonnel_MasterData',
  Key: {
    PK: 'TENANT#T001#EMP#EMP001',
    SK: 'PROFILE'
  }
};
const result = await dynamodb.get(params).promise();
```

#### Query 2: Get All Active Employees
```javascript
const params = {
  TableName: 'iPersonnel_MasterData',
  IndexName: 'GSI1',
  KeyConditionExpression: 'GSI1PK = :pk AND begins_with(GSI1SK, :sk)',
  ExpressionAttributeValues: {
    ':pk': 'TENANT#T001#ENTITY',
    ':sk': 'EMPLOYEE#ACTIVE#'
  }
};
const result = await dynamodb.query(params).promise();
```

#### Query 3: Get Today's Attendance
```javascript
const params = {
  TableName: 'iPersonnel_Attendance',
  IndexName: 'GSI1',
  KeyConditionExpression: 'GSI1PK = :pk AND begins_with(GSI1SK, :sk)',
  ExpressionAttributeValues: {
    ':pk': 'TENANT#T001#ATTENDANCE',
    ':sk': '2024-11-07#'
  }
};
const result = await dynamodb.query(params).promise();
```

#### Query 4: Get Employee's Leave Requests
```javascript
const params = {
  TableName: 'iPersonnel_LeaveManagement',
  KeyConditionExpression: 'PK = :pk AND begins_with(SK, :sk)',
  ExpressionAttributeValues: {
    ':pk': 'TENANT#T001#EMP#EMP001',
    ':sk': 'LEAVE#'
  }
};
const result = await dynamodb.query(params).promise();
```

---

## 📋 Phase 1 Checklist (Week 1)

### Day 1: Infrastructure Setup
- [ ] Create AWS account / Configure AWS CLI
- [ ] Create 3 base DynamoDB tables (MasterData, Attendance, Leave)
- [ ] Enable CloudWatch monitoring
- [ ] Insert sample data (10 employees, 50 attendance records, 20 leave requests)
- [ ] Test basic queries (4 queries above)

### Day 2: Lambda Functions Setup
- [ ] Create Lambda execution role with DynamoDB permissions
- [ ] Create `CreateEmployee` Lambda function
- [ ] Create `GetEmployee` Lambda function
- [ ] Create `CheckInAttendance` Lambda function
- [ ] Create `SubmitLeaveRequest` Lambda function
- [ ] Test all Lambda functions locally

### Day 3: API Gateway Setup
- [ ] Create REST API in API Gateway
- [ ] Create `/employees` resource with POST, GET methods
- [ ] Create `/attendance/checkin` resource with POST method
- [ ] Create `/leave/request` resource with POST method
- [ ] Add API Key authentication
- [ ] Test API endpoints with Postman

### Day 4: Additional GSIs
- [ ] Add GSI2 (Request Management) to AttendanceTable
- [ ] Add GSI2 (Request & Balance) to LeaveManagementTable
- [ ] Test request workflow queries
- [ ] Validate composite key pattern

### Day 5: Testing & Validation
- [ ] Load test with 1000 employees
- [ ] Verify query latency (<100ms)
- [ ] Check CloudWatch metrics
- [ ] Document issues and fixes

---

## 🛠️ Helper Scripts

### PowerShell Script to Create All Tables
```powershell
# Save as: create-tables.ps1

# Set AWS Region
$region = "us-east-1"

Write-Host "Creating MasterDataTable..." -ForegroundColor Green
aws dynamodb create-table `
  --table-name iPersonnel_MasterData `
  --attribute-definitions `
    AttributeName=PK,AttributeType=S `
    AttributeName=SK,AttributeType=S `
    AttributeName=GSI1PK,AttributeType=S `
    AttributeName=GSI1SK,AttributeType=S `
  --key-schema `
    AttributeName=PK,KeyType=HASH `
    AttributeName=SK,KeyType=RANGE `
  --billing-mode PAY_PER_REQUEST `
  --global-secondary-indexes `
    "IndexName=GSI1,KeySchema=[{AttributeName=GSI1PK,KeyType=HASH},{AttributeName=GSI1SK,KeyType=RANGE}],Projection={ProjectionType=ALL}" `
  --region $region

Write-Host "Creating AttendanceTable..." -ForegroundColor Green
aws dynamodb create-table `
  --table-name iPersonnel_Attendance `
  --attribute-definitions `
    AttributeName=PK,AttributeType=S `
    AttributeName=SK,AttributeType=S `
    AttributeName=GSI1PK,AttributeType=S `
    AttributeName=GSI1SK,AttributeType=S `
  --key-schema `
    AttributeName=PK,KeyType=HASH `
    AttributeName=SK,KeyType=RANGE `
  --billing-mode PAY_PER_REQUEST `
  --global-secondary-indexes `
    "IndexName=GSI1,KeySchema=[{AttributeName=GSI1PK,KeyType=HASH},{AttributeName=GSI1SK,KeyType=RANGE}],Projection={ProjectionType=ALL}" `
  --region $region

Write-Host "Creating LeaveManagementTable..." -ForegroundColor Green
aws dynamodb create-table `
  --table-name iPersonnel_LeaveManagement `
  --attribute-definitions `
    AttributeName=PK,AttributeType=S `
    AttributeName=SK,AttributeType=S `
    AttributeName=GSI1PK,AttributeType=S `
    AttributeName=GSI1SK,AttributeType=S `
  --key-schema `
    AttributeName=PK,KeyType=HASH `
    AttributeName=SK,KeyType=RANGE `
  --billing-mode PAY_PER_REQUEST `
  --global-secondary-indexes `
    "IndexName=GSI1,KeySchema=[{AttributeName=GSI1PK,KeyType=HASH},{AttributeName=GSI1SK,KeyType=RANGE}],Projection={ProjectionType=ALL}" `
  --region $region

Write-Host "All tables created successfully!" -ForegroundColor Green
Write-Host "Note: Tables may take 1-2 minutes to become ACTIVE" -ForegroundColor Yellow
```

### Node.js Script to Insert Sample Data
```javascript
// Save as: insert-sample-data.js

const AWS = require('aws-sdk');
const dynamodb = new AWS.DynamoDB.DocumentClient({ region: 'us-east-1' });

async function insertSampleData() {
  // Employee records
  const employees = [
    { id: 'EMP001', name: 'John Doe', dept: 'DEPT001', grade: 'E3', status: 'ACTIVE' },
    { id: 'EMP002', name: 'Jane Smith', dept: 'DEPT001', grade: 'E4', status: 'ACTIVE' },
    { id: 'EMP003', name: 'Bob Johnson', dept: 'DEPT002', grade: 'E2', status: 'ACTIVE' }
  ];

  for (const emp of employees) {
    await dynamodb.put({
      TableName: 'iPersonnel_MasterData',
      Item: {
        PK: `TENANT#T001#EMP#${emp.id}`,
        SK: 'PROFILE',
        TenantId: 'T001',
        EntityType: 'EMPLOYEE',
        EntityId: emp.id,
        Status: emp.status,
        Data: {
          employeeCode: emp.id,
          firstName: emp.name.split(' ')[0],
          lastName: emp.name.split(' ')[1],
          department: emp.dept,
          grade: emp.grade
        },
        GSI1PK: 'TENANT#T001#ENTITY',
        GSI1SK: `EMPLOYEE#${emp.status}#${emp.grade}#2024-01-01#${emp.id}`,
        CreatedAt: new Date().toISOString()
      }
    }).promise();
    console.log(`✅ Inserted employee: ${emp.name}`);
  }

  console.log('✅ Sample data inserted successfully!');
}

insertSampleData().catch(console.error);
```

---

## 📊 Next Steps After Week 1

Once Phase 1 is complete, you'll have:
- ✅ 3 core tables operational
- ✅ 5 Lambda functions deployed
- ✅ REST API with authentication
- ✅ Sample data for testing
- ✅ Basic monitoring in place

**Then proceed to Phase 2:**
- Add remaining 4 tables (Performance, Learning, Audit, Analytics)
- Implement sparse indexes with DynamoDB Streams
- Setup Redis cache for FilterExpression optimization
- Add advanced features (appraisals, training, analytics)

---

## 🎯 Success Criteria

**You'll know Phase 1 is successful when:**
1. All 3 tables created and ACTIVE
2. Sample data queries return results in <50ms
3. Lambda functions can create/read records
4. API Gateway endpoints respond correctly
5. CloudWatch shows healthy metrics

**Ready to start?** Begin with Day 1 tasks above! 🚀
