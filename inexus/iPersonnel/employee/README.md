# iPersonnel Employee Management API

AWS Lambda function for employee CRUD operations with Cognito integration.

## Environment Variables Configured ✅

Your current environment variables are set as follows:

### Required ✅
- `COGNITO_USER_POOL_ID=us-east-1_TDurohu0R`

### Optional ✅
- `DYNAMODB_TABLE=iPersonnel_MasterData`
- `DYNAMODB_ROLES_TABLE_NAME=iPersonnel_Roles` ⚠️ **Update needed: currently set to "Personnel_Roles"**
- `DYNAMODB_ROLE_ASSIGNMENTS_TABLE_NAME=iPersonnel_RoleAssignments`
- `SES_SOURCE_EMAIL=timesheet@inferai.ai`

## AWS Services Required

1. **Cognito User Pool**: `us-east-1_TDurohu0R` (email alias enabled)
2. **DynamoDB Tables**:
   - `iPersonnel_MasterData`
   - `iPersonnel_Roles` ⚠️ **Update your Lambda env var to this**
   - `iPersonnel_RoleAssignments`
3. **SES**: Source email `timesheet@inferai.ai` must be verified

## Installation

```bash
pip install -r requirements.txt
```

## API Endpoints

- `GET /employees` - List employees
- `POST /employees` - Create employee
- `GET /employees/{id}` - Get employee details
- `PUT /employees/{id}` - Update employee
- `DELETE /employees/{id}` - Delete employee

## Testing

Use the provided test scripts:
- `test_api.py` - Test API endpoints
- `test_create.py` - Test employee creation

## Deployment

1. Environment variables are already configured in Lambda
2. Ensure AWS services are properly configured
3. Deploy the Lambda function
4. Configure API Gateway to trigger the Lambda function

## Complete Employee Creation Workflow ✅

The employee creation process now includes:
1. ✅ Validate employee data
2. ✅ Create DynamoDB record in `iPersonnel_MasterData`
3. ✅ Create Cognito user account in pool `us-east-1_TDurohu0R`
4. ✅ Send **single comprehensive welcome email** with login credentials and instructions
5. ✅ Return complete employee data with Cognito account details

## Email Strategy (HRMS Standard)

Following standard HRMS practices (like Zoho, Workday, BambooHR):

### **Employee Onboarding: 1 Email**
- **Single comprehensive welcome email** containing:
  - Welcome message and employee details
  - Login credentials (username + temporary password)
  - Portal URL and login instructions
  - Password security requirements
  - Contact information for support

### **Password Reset: Separate Flow**
- **Forgot Password** functionality sends separate reset emails when needed
- Users can request password reset from login page
- No automatic reset emails during onboarding

## Important Notes

- **Environment Variable Whitespace**: The code automatically trims whitespace from environment variable values, so trailing spaces in table names are handled gracefully
- **Update DYNAMODB_ROLES_TABLE_NAME**: Change from "Personnel_Roles" to "iPersonnel_Roles" in your Lambda environment variables
- **Cognito Custom Attributes**: The system uses only basic user attributes to avoid schema conflicts. Custom attributes can be added later if defined in your Cognito User Pool
- **Email Verification**: Ensure `timesheet@inferai.ai` is verified in SES for email sending to work
- **Streamlined Email Experience**: Single comprehensive welcome email follows HRMS best practices, eliminating email overload while providing complete onboarding information