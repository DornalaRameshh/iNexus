# iPersonnel (IP) - Comprehensive Module & Submodule Specification

## Overview

iPersonnel is the authoritative **system of record** for all people data, organizational structure, and core HR processes. It manages the complete employee lifecycle from onboarding through offboarding, maintains organizational hierarchies, and orchestrates critical HR workflows including attendance, leave, performance management, and learning. All data managed here serves as the master source of truth for downstream systems.

## 1\. Master Data & Provisioning

### Purpose

Establishes and maintains the foundational employee and organizational data that powers all other modules. This is where identities are created, roles are assigned, and organizational structures are defined.

### 1.1 Users

**What It Does:**

*   Central registry of all employees, contractors, and system users
*   Manages complete user lifecycle: hire, transfer, promotion, termination
*   Stores core identity attributes: employee ID, name, contact details, employment dates
*   Links users to their position in the org structure (department, manager, location)

**Implementation Considerations:**

*   **Unique Identifier**: Each user must have a globally unique employee ID that never gets reused
*   **Status Management**: Track employment status (Active, On Leave, Terminated, Suspended) with effective dates
*   **Personal Information**: Store work email (primary identifier for SSO), phone, emergency contacts
*   **Employment Details**: Join date, employment type (Full-time, Part-time, Contract), probation period
*   **Manager Relationship**: Every user (except CEO) must have exactly one direct manager, forming the reporting hierarchy
*   **Historical Tracking**: Maintain audit trail of all changes to user records with timestamps and who made the change

**Key Validations:**

*   Email must be unique across active users
*   Manager cannot report to themselves (prevent circular reporting)
*   Termination date cannot precede join date
*   Users cannot be deleted, only marked as terminated (preserve referential integrity)

### 1.2 Roles & Policies Catalog

**What It Does:**

*   Defines named roles that bundle permissions (e.g., "HR Manager", "Project Manager", "Employee")
*   Maps roles to policies in the authorization engine
*   Assigns roles to users with optional scope constraints (e.g., "HR Manager for Engineering Department only")

**Implementation Considerations:**

*   **Role Hierarchy**: Some roles may inherit permissions from others (e.g., "Senior Manager" includes "Manager" permissions)
*   **Assignment Scope**: Roles can be organization-wide or scoped to specific departments/locations
*   **Temporal Assignments**: Support start and end dates for temporary role assignments (e.g., acting manager)

**Assignment Rules:**

*   One user can have multiple roles
*   Role assignments must have an effective date
*   Removing a role should validate that user retains minimum necessary access

### 1.3 Org Model

### What the Org Model Is

It’s a **framework that defines how your company is structured** — organizationally, geographically, and hierarchically.  
It provides the **context for every employee record**, making it possible to run reports, assign permissions, and apply HR policies correctly.

This particular “3 Org Model” includes **three main building blocks** (sometimes called “dimensions”):

1.  **Departments**
2.  **Locations**
3.  **Designation**

Together, they define _who does what_, _where they do it_, and _how they fit into the company structure_.

### 🔹 Purpose of the Org Model

It helps the system (and HR processes) understand:

*   How employees are grouped (by department/function)
*   Where they work (by location/time zone)
*   What they do (by job profile)
*   Their seniority or level (by grade)
*   Who manages whom (reporting lines)
*   Which policies apply (leave, approval limits, pay ranges, etc.)

### 🔹 The Three Components

#### 1\. Departments (Functional Structure)

Defines how work is divided by function.  
Example:

Engineering  
├── Backend  
│ ├── Platform  
│ └── Infrastructure  
├── Frontend  
└── QA  

*   Used for reporting, permissions, and organization-wide communication.
*   Drives _aggregated metrics_ (headcount, costs, performance by department).
*   Departments can’t be deleted if they have active people or sub-departments.

#### 2\. Locations (Geographical Structure)

Defines _where_ employees work — physical or virtual.

*   Determines local policies (holidays, leave rules, etc.).
*   Enables hybrid and remote work tracking.
*   Each location has region, address, timezone, etc.
*   Used for compliance and attendance tracking.

#### 3\. Job Profiles & Grades (Role & Seniority Structure)

*   **Job Profiles:** Standard roles that describe the kind of work (e.g., Software Engineer, HR Manager).
    *   Link to competencies, shifts, and performance templates.
    *   Define what skills and expectations are tied to a role.
*   **Grades:** Seniority bands that influence policies and compensation.
    *   Define hierarchy (Junior → Mid → Senior → Lead).
    *   Affect leave, approval limits, salary bands, and access to programs.

### 🔹 Cross-Module Impact (Why It Matters)

This model underpins almost _everything_ in an HR system:

| Change | System Impact |
| --- | --- |
| Department | Affects reporting, permissions, and targeting in communications |
| Location | Affects leave calendars, attendance, and policy enforcement |
| Job Profile | Affects performance reviews, learning, and role expectations |
| Grade | Affects compensation, leave entitlements, and approval limits |

Essentially, the **Org Model is the “core data engine”** that other modules depend on — like Payroll, Performance, Learning, or Time & Attendance.

### 🔹 In Summary

**Org Model = The organizational blueprint of the company.**

It defines:

*   **Who** works here → (Job Profile + Grade)
*   **Where** they work → (Location)
*   **What team they belong to** → (Department)

All employee data, policies, and workflows “plug into” this model.

**What It Does:**

*   Defines the organizational structure that contextualizes all employee data
*   Establishes departments, locations, job profiles, and grade structures
*   Provides the framework for reporting, permissions scoping, and policy application

#### Departments

**Purpose**: Logical groupings of employees by function (Engineering, Sales, HR, Finance, etc.)

**Implementation Details:**

*   Hierarchical structure: departments can have sub-departments (e.g., Engineering → Backend → Platform)
*   Each department has: unique code, full name, parent department (if applicable), head of department
*   Department hierarchy drives:
    *   Aggregated reporting (headcount, costs, performance by department)
    *   Scoped permissions (HR for Engineering can only see Engineering employees)
    *   Targeted communications in iConnect
*   Support department transfers with effective dates
*   Department cannot be deleted if it has active employees or sub-departments

#### Locations

**Purpose**: Physical or virtual work locations (offices, remote, client sites)

**Implementation Details:**

*   Each location has: code, name, address, timezone, region/country
*   Location determines:
    *   Applicable holiday calendars
    *   Regional leave policies
    *   Attendance tracking requirements (some locations may require strict check-in/out)
    *   Time zone for scheduling and attendance interpretation
*   Employees can be assigned to primary location with ability to log work from other locations
*   Support hybrid work by allowing employees to designate multiple locations (e.g., Office + Home)

**Purpose**: Standardized job definitions that classify work types and expectations

**Implementation Details:**

*   Each profile includes: title, description, department, level/seniority, standard working hours
*   Job profiles link to:
    *   Required competencies and skills
    *   Default shift patterns (if applicable)
    *   Performance review templates
*   Users are assigned one active job profile at a time
*   Job profile changes (promotions, lateral moves) are tracked with effective dates
*   Cannot delete profiles that have historical assignments (preserve audit trail)

#### Grades

**Purpose**: Hierarchical levels that indicate seniority and drive policies

**Implementation Details:**

*   Define grade levels: Junior (J1-J3), Mid (M1-M3), Senior (S1-S3), Lead (L1-L3), etc.
*   Grade determines:
    *   Leave entitlements (senior grades may get more annual leave)
    *   Approval limits (higher grades can approve larger expenses)
    *   Access to certain programs (executive training, leadership courses)
    *   Compensation ranges
*   Users progress through grades via promotions (tracked as effective-dated changes)
*   Grade structure should align with job profiles (Senior Software Engineer should map to S1-S3 range)

**Cross-Module Impact:** The org model is foundational. Changes here ripple everywhere:

*   Department changes affect targeting in iConnect announcements
*   Location changes affect applicable holiday calendars
*   Grade changes affect leave balance accruals
*   Job profile changes may trigger learning requirements

## 2\. Attendance (Official Record)

### Purpose

Maintains the authoritative, auditable record of when employees worked. Aggregates raw attendance events (check-ins/outs from iConnect), applies business rules, handles corrections, and supports shift-based work patterns.

### 2.1 Ledger

**What It Does:**

*   Stores daily attendance records for each employee
*   Records: date, employee, shift pattern, check-in time, check-out time, total hours, status
*   Status types: Present, Absent, Half-Day, On Leave, Holiday, Weekend, Work From Home

**Implementation Considerations:**

*   **Daily Grain**: One record per employee per day
*   **Immutable Base Events**: Raw check-in/out timestamps from iConnect are never altered, they're stored separately
*   **Computed Fields**: The ledger calculates derived values:
    *   Total hours worked (checkout - checkin, minus breaks)
    *   Late arrival (if checkin > expected start time)
    *   Early departure (if checkout < expected end time)
    *   Attendance status (Present/Absent/Half-Day based on hours)

**Business Rules:**

*   **Present**: Worked >= 80% of expected hours for the day
*   **Half-Day**: Worked between 40% and 80% of expected hours
*   **Absent**: Worked < 40% of expected hours (and not on approved leave)
*   **On Leave**: Leave request approved for that date (overrides attendance)
*   **Holiday/Weekend**: Based on applicable calendar (no attendance required)

**Edge Cases:**

*   Multiple check-ins/outs in one day: use earliest check-in and latest check-out
*   Check-in without check-out: flag for regularization (don't assume checkout time)
*   Check-in on leave day: honor the leave status (user may have checked in by mistake)
*   Shift-spanning midnight: treat as single attendance record for the shift start date

**Audit Trail:**

*   Every change to attendance status must be logged: who changed it, when, why
*   Original check-in/out timestamps are preserved even if status is regularized
*   Managers and HR can view audit history for any attendance record

### 2.2 Regularization

**What It Does:**

*   Workflow for employees to request corrections to attendance records
*   Handles: missing check-in/out, wrong shift assignment, system errors, forgot to mark WFH

**Implementation Considerations:**

**Request Lifecycle:**

1.  **Submission**: Employee identifies incorrect attendance record and submits correction request with:
    1.  Date(s) to correct
    2.  Current status vs. desired status
    3.  Reason/explanation (mandatory)
    4.  Supporting evidence (optional attachments - doctor's note, client meeting proof, etc.)
2.  **Routing**: Request goes to direct manager for approval
3.  **Review**: Manager can:
    1.  Approve: attendance ledger is updated with manager's approval timestamp
    2.  Reject: status remains unchanged, rejection reason captured
    3.  Request More Info: flag back to employee for clarification
4.  **Update**: If approved, system:
    1.  Updates attendance ledger with new status
    2.  Logs the regularization in audit trail
    3.  Notifies employee of outcome

**Validation Rules:**

*   Can only regularize records from past dates (no future corrections)
*   Cannot regularize beyond a cutoff period (e.g., max 30 days back)
*   Cannot change attendance on days already included in closed/payroll-processed periods
*   Maximum X regularization requests per employee per month (prevent abuse)

**Special Scenarios:**

*   **Bulk Regularization**: Support correcting multiple consecutive days in one request (e.g., week-long system outage)
*   **Admin Override**: HR admins can regularize without manager approval (for system-wide issues)
*   **Delegation**: Managers can delegate regularization approval to their deputies

### 2.3 Shifts

**What It Does:**

*   Defines work schedules for employees in shift-based roles (support, manufacturing, retail, etc.)
*   Manages rotating rosters and shift swaps

**Implementation Considerations:**

**Shift Patterns:**

*   Define templates: Morning (6am-2pm), Evening (2pm-10pm), Night (10pm-6am), General (9am-5pm)
*   Each pattern specifies: start time, end time, break duration, expected hours, night shift flag
*   Patterns can be location-specific or organization-wide

**Shift Assignment:**

*   Assign employees to shifts:
    *   **Fixed**: Same shift every day (e.g., always Morning shift)
    *   **Rotating**: Follows a pattern (e.g., Week 1: Morning, Week 2: Evening, Week 3: Night, repeat)
    *   **Flexible**: Assigned on-demand by manager each week
*   Each assignment has: employee, shift pattern, effective date range, rotation cycle (if applicable)

**Shift Planning:**

*   Managers create shift rosters: assign which employees work which shifts for upcoming weeks/months
*   Roster published to employees in advance (e.g., 2 weeks notice)
*   Roster drives:
    *   Expected check-in/out times for attendance validation
    *   Availability display in iConnect (team members can see who's on shift)
    *   Leave request validations (can't approve leave if it would leave shift understaffed)

**Shift Swaps:**

*   Employees can request to swap shifts with colleagues
    *   Requestor and swapee both opt-in
    *   Manager approves (ensures coverage requirements met)
    *   System updates both employees' rosters and attendance expectations

**Integration Points:**

*   **Attendance Ledger**: Shift defines expected hours for Present/Absent calculation
*   **Leave**: Shift workers may have different leave entitlements (e.g., compensatory off for night shifts)
*   **iConnect Dashboard**: Display employee's upcoming shift schedule

# 2.4 Work Location & Remote Work

## Purpose

Defines where employees work from (office, home, field, etc.) and governs all remote work requests, hybrid schedules, and attendance rules.  
Directly impacts attendance tracking, check-in behavior, and location-based policies.

## 2.4.1 Work Location Types

### What It Does

Defines recognized work location categories and sets expectations for attendance and validation based on where employees are working.

### Work Location Categories

**1\. OFFICE (In-Office)**

*   Physical presence at a company location
*   Full check-in/check-out required
*   GPS validation enabled
*   Enables in-person collaboration

**2\. WFH (Work From Home)**

*   Employee works from registered home address
*   Flexible check-in (may skip GPS validation)
*   Full productivity expected
*   Collaboration via virtual channels

**3\. REMOTE (Remote Location)**

*   Working from another location (e.g., client site, co-working space)
*   May require location reporting
*   Full productivity expected

**4\. HYBRID (Mixed Mode)**

*   Combination of office and remote days
*   Follows a predefined or flexible schedule
*   Dynamic location tracking per day

**5\. FIELD (Field Work)**

*   Mobile work (sales, service, delivery)
*   Multiple check-ins per day
*   GPS validation and route tracking required

## 2.4.2 Remote Work Requests

### What It Does

Allows employees to request approval to work remotely on specific days or for defined durations.  
Ensures compliance with company policy and team coverage requirements.

### Request Types

**A. Ad-hoc Remote Work (Day-specific)**

*   Example: “I want to WFH on Nov 15.”
*   Duration: One or more days
*   Approval: Manager review

**B. Recurring Remote Work (Pattern-based)**

*   Example: “I want to WFH every Friday for the next 3 months.”
*   Approval: Manager + HR

**C. Extended Remote Work (Period-based)**

*   Example: “Work from Bangalore for 2 weeks.”
*   Approval: Manager + HR (may affect compliance or taxation)

### Request Validations

1.  **Policy Check**
    1.  Role and department eligibility
    2.  No blackout dates (e.g., mandatory office days)
2.  **Team Coverage**
    1.  Minimum in-office percentage maintained
    2.  Prevent overlapping remote days for entire team
3.  **Equipment Check**
    1.  Employee has necessary laptop, VPN, tools
4.  **Usage Limits**
    1.  Employee hasn’t exceeded max remote days/month
5.  **Compliance Check**
    1.  Remote location allowed under legal and tax rules

### Request Status Lifecycle

DRAFT → PENDING\_APPROVAL → APPROVED → ACTIVE → COMPLETED  
↓  
REJECTED  
↓  
WITHDRAWN or CANCELLED  

## 2.4.3 Hybrid Work Policies

### What It Does

Defines how hybrid work is structured and enforced across departments, roles, and teams.  
Automates work location scheduling and ensures fairness and compliance.

### Policy Types

1.  **Fixed Hybrid Schedule**
    1.  Example: “Engineering team: Mon–Tue office, Wed–Fri WFH.”
2.  **Flexible Hybrid (Employee Chooses Days)**
    1.  Example: “Must be in office 3 days per week, flexible which ones.”
3.  **Team-Coordinated Hybrid**
    1.  Example: “At least 50% of team must be in office daily.”
4.  **Role-Based Hybrid**
    1.  Example: “Managers: 4 days office; Engineers: 2 days office.”

### Policy Configuration Parameters

*   Applicable departments and locations
*   Schedule type (fixed/flexible)
*   Flexibility settings:
    *   Min/max remote or office days per week
    *   Advance booking requirement
    *   Change deadlines
*   Constraints:
    *   Team coverage minimums
    *   Consecutive remote day limits
    *   Blackout dates (e.g., company events)
*   Effective and review dates for policy refresh

## 2.4.4 Location-Based Attendance Rules

### What It Does

Defines how attendance validation, check-in, and compliance are applied differently for each work location type.

### Location-Specific Rules

**OFFICE**

*   Check-in/out: Required with GPS validation
*   Must be within office geofence (e.g., 100 m)
*   Late arrival: 15 min grace
*   Early departure: 30 min threshold

**WFH**

*   Check-in/out: Required but no GPS validation
*   Flexible start/end within core hours (10:00–16:00)
*   Core hours compliance: must be available during this time

**REMOTE**

*   Check-in/out: Required, GPS captured for reference
*   Must specify remote location
*   Late arrival threshold same as WFH

**FIELD**

*   Multiple check-ins expected per day (per client/site)
*   GPS accuracy critical (proof of visit)
*   Mileage tracking enabled

## 3\. Leave

### Purpose

Complete lifecycle management of time away from work - planned vacations, sick days, remote work, and other absence types. Enforces policies, tracks balances, routes approvals, and ensures employees don't take more leave than entitled.

### 3.1 Balances

**What It Does:**

*   Tracks how much leave of each type an employee is entitled to and has consumed
*   Computes opening balance, accruals, used, adjusted, and closing balance

**Implementation Considerations:**

**Leave Types to Support:**

*   **Annual Leave** (Vacation/PTO): Accrued, carried over with limits
*   **Sick Leave**: Fixed allocation, may not carry over
*   **Casual Leave**: Short-notice leave, limited days
*   **Compensatory Off (Comp-Off)**: Earned by working weekends/holidays, must be used within validity period
*   **Unpaid Leave**: No balance tracking, just approvals
*   **Parental Leave**: Maternity/Paternity, long duration, policy-driven
*   **Bereavement, Sabbatical, Study Leave, etc.**: As per organizational policy

**Balance Calculation:**

*   **Opening Balance**: Carry-forward from previous period + opening grant for new employees
*   **Accruals**: Leave credited during the period (e.g., 1.5 days per month for annual leave)
*   **Used**: Leave days approved and taken
*   **Adjusted**: Manual corrections by HR (e.g., policy exceptions, corrections)
*   **Closing Balance**: Opening + Accruals - Used + Adjusted

**Accrual Rules:**

*   Define accrual frequency: monthly, quarterly, annually
*   Accrual can be prorated: new joiners get proportional leave based on join date
*   Grade-based accruals: senior grades may accrue faster (e.g., 2 days/month vs. 1.5 days/month)
*   Service-based accruals: more leave after X years of service

**Carry-Forward Policy:**

*   Max carry-forward limit: e.g., max 10 days of annual leave can roll over to next year
*   Expiry: unused leave beyond limit lapses on year-end
*   Encashment: optionally allow employees to cash out unused leave (if policy permits)

**Negative Balance Handling:**

*   Can leave go negative? Configurable per leave type:
    *   Annual Leave: Generally no (must have balance)
    *   Sick Leave: May allow limited negative (advance against future accruals)
    *   Unpaid Leave: Infinite (no balance constraint)
*   If negative allowed, track it as a loan to be recovered from future accruals

**Special Cases:**

*   **Comp-Off Earning**: When employee works on a holiday/weekend, HR credits comp-off days to their balance
*   **Comp-Off Expiry**: Use-by date (e.g., must use within 90 days of earning)
*   **Leave Lapse**: Automatically expire old comp-offs and unused leave per policy on scheduled dates

### 3.2 Requests

**What It Does:**

*   Employees submit leave or WFH requests for approval
*   System validates against balances, calendars, and policies before routing

**Request Fields:**

*   Leave Type (Annual, Sick, Casual, etc.)
*   Date Range: from date, to date
*   Duration: Full Day, Half Day (specify AM/PM), Multiple Days
*   Reason (mandatory or optional based on leave type)
*   Emergency Contact (for long leave)
*   Attachments (medical certificate for sick leave, if policy requires)

**Submission Validations:**

*   **Balance Check**: Does the employee have sufficient balance for requested days?
*   **Overlap Check**: No overlapping leave requests (can't request same dates twice)
*   **Blackout Dates**: Certain dates may be blocked (e.g., end-of-quarter, project deadlines)
*   **Notice Period**: Advance notice required (e.g., annual leave must be requested 3 days in advance; casual leave can be requested same-day)
*   **Max Consecutive Days**: Some leave types may have limits (e.g., max 10 consecutive days of casual leave)
*   **Weekend/Holiday Handling**: Leave spanning weekends/holidays - do they count against balance? (Policy-driven)

**Request Status Lifecycle:**

1.  **Draft**: Employee is composing (not submitted)
2.  **Pending Approval**: Submitted, awaiting manager action
3.  **Approved**: Manager approved, balance deducted
4.  **Rejected**: Manager rejected with reason
5.  **Cancelled**: Employee cancels approved leave before start date (balance restored)
6.  **Withdrawn**: Employee withdraws pending request before approval

**Business Rules:**

*   Sick leave: Can be applied retroactively (after date has passed) with medical certificate
*   Leave starting in past: Only sick leave allowed, others must be future-dated
*   Cancellation window: Can cancel approved leave up to X days before start date (policy-driven)
*   Cannot cancel leave once it has started (or is in progress)

### 3.3 Approvals

**What It Does:**

*   Routes leave requests to appropriate approvers
*   Supports multi-level approvals for long-duration leave
*   Records approval decision with comments

**Approval Workflow:**

**Standard Flow:**

1.  Employee submits → Direct Manager approves/rejects
2.  If approved, balance is deducted and calendar updated
3.  Employee and manager notified of decision

**Multi-Level Approval:** For leave beyond threshold (e.g., > 5 consecutive days) or senior employees:

1.  Direct Manager approves → escalates to Manager's Manager or HR
2.  Second approver gives final approval
3.  Only after final approval is balance deducted

**Approval Actions:**

*   **Approve**: Accept leave request, update balance and calendars
*   **Reject**: Decline with mandatory reason (insufficient coverage, project deadlines, insufficient balance)
*   **Request Modification**: Ask employee to change dates or reduce duration

**Manager Considerations:**

*   View team calendar: see who else is on leave during requested dates (avoid entire team being out)
*   Suggest alternative dates if conflict exists
*   Override balance check: in exceptional cases, manager+HR can approve leave even if balance insufficient (creates negative balance or unpaid leave)

**Delegation:**

*   If manager is unavailable, delegate approval authority to acting manager or skip-level manager
*   Automatic escalation if manager doesn't act within X days

**HR Override:**

*   HR admins can approve leave without manager approval (for policy exceptions, system corrections)
*   Override requires reason and is audited

### 3.4 Calendars

**What It Does:**

*   Provides unified view of who is away when
*   Powers availability indicators in iConnect
*   Supports planning and conflict detection

**Calendar Types:**

**Personal Calendar:**

*   Employee's own leave and WFH schedule
*   Shows: leave type, dates, approval status
*   Allows: submitting new requests, canceling approved leave, checking balance

**Team Calendar:**

*   Manager's view of direct reports' leave
*   Color-coded by leave type
*   Filterable by employee, date range, leave type
*   Highlights conflicts (multiple people out on same dates)

**Organization Calendar:**

*   HR view across entire organization or department
*   Aggregated leave statistics: X people on leave today, Y people WFH
*   Export capability for workforce planning

**Integration Points:**

*   **iConnect Dashboard**: Show banner "On Leave" or "Working From Home" on user profiles
*   **iTimeGov Eligibility**: Users on leave cannot log time entries for those dates
*   **Attendance**: Leave dates auto-populate attendance ledger with "On Leave" status

**Calendar Sync (Optional):**

*   Optionally sync approved leave to external calendars (Google Calendar, Outlook) as out-of-office events(optional)
*   Respects privacy: don't expose leave reason, just mark as "Out of Office"

# 4\. Holiday Calendar

### Purpose

Defines organization-wide and region-specific non-working days. Serves as the foundation for leave validations, attendance expectations, and workday calculations.

## 4.1 Org Calendars

**What It Does:**

*   Maintains list of company-wide holidays (e.g., New Year's Day, Independence Day, Christmas)  
      
    
*   These holidays apply to all employees regardless of location  
      
    

**Implementation Considerations:**

*   Each holiday entry: date, name, description
*   Recurring annual holidays: mark as repeating (e.g., January 1 every year)
*   **Fixed vs. Floating holidays:**  
    *   **Fixed:** Specific date (e.g., December 25)  
        
    *   **Floating:** Lunar calendar or movable dates (e.g., Eid, Diwali) - update annually  
        
*   **Optional holidays:** Some days may be optional (employee can choose to work or take off)  
    

**Working on Holidays:**  
If employee works on a holiday, policy determines outcome:

*   Earn comp-off (credit leave balance)  
      
    
*   Overtime pay (if integrated with payroll)  
      
    
*   Both (comp-off + bonus pay for critical work)  
      
    
*   Comp-off earning is logged and credited to leave balance automatically  
      
    

## 4.2 Regional Calendars

**What It Does:**

*   Location-specific holidays that supplement org calendar  
      
    
*   E.g., State holidays, regional festivals  
      
    

**Implementation Considerations:**

*   Associate each location with one or more regional calendars  
      
    
*   Employee inherits holidays from: Org Calendar + their location's Regional Calendar(s)  
      
    
*   Regional calendars can overlap (e.g., multiple states covered)  
      
    

**Effective Holidays for Employee:**

*   Employee's Holidays = Org Calendar + Regional Calendar(s) for their location

**Use Cases:**

*   Mumbai office observes Maharashtra state holidays  
      
    
*   Bangalore office observes Karnataka state holidays  
      
    
*   Remote employees: assigned to virtual location, may choose regional calendar or default to org calendar only  
      
    

**Calendar Precedence:**

*   If same date appears in both org and regional calendars (e.g., national holiday), treat as single holiday (no double-counting)  
      
    
*   If one calendar marks it as optional and another as fixed, fixed takes precedence  
      
    

**Impact on Other Modules:**

*   **Leave Requests:** Cannot request leave on holidays (already non-working day). System should auto-reject or skip holiday dates in leave calculation.  
      
    
*   **Attendance:** Holidays auto-populate ledger as "Holiday" status (no check-in required)  
      
    
*   **iTimeGov:** Holidays may be billable or non-billable depending on client contract (handles separately in TG)  
      
    

**Holiday Management:**

*   HR admins maintain calendars: add upcoming holidays, update floating dates annually  
      
    
*   Publish calendar to employees in advance (e.g., publish next year's holidays by December)  
      
    
*   Notification: alert employees X days before a holiday  
      
    

# 5\. Performance (Appraisals)

### Purpose

To provide a simple and structured process for periodic performance evaluation at Infer.  
Each employee completes their own appraisal form, which is then reviewed sequentially by HR and the reporting Manager.  
This ensures fairness, transparency, and alignment between individual performance and organizational goals.

## 5.1 Appraisal Workflow

**Process Flow:**

1.  **Employee Submission:**  
      
    1.  Every employee fills out their **self-appraisal form** during the appraisal cycle.  
          
        
    2.  The form captures key performance details such as achievements, challenges, goals, and learning areas.  
          
        
2.  **HR Review:**  
      
    1.  HR verifies that all mandatory fields are completed.  
          
        
    2.  Checks for alignment with company standards and consistency across departments.  
          
        
    3.  HR can add remarks or clarification notes before forwarding to the manager.  
          
        
3.  **Manager Review:**  
      
    1.  The reporting manager reviews the employee’s self-appraisal and HR remarks.  
          
        
    2.  Adds performance comments, ratings, and improvement suggestions.  
          
        
    3.  May schedule a discussion with the employee for clarification or feedback.  
          
        
    4.  Final rating is submitted to HR for recordkeeping.  
          
        
4.  **Finalization:**  
      
    1.  HR records the manager’s final rating and closes the appraisal.  
          
        
    2.  Employees are notified once their appraisal is finalized and can view feedback.  
          
        

## 5.2 Appraisal Form Structure

Each appraisal form typically includes the following sections:

*   **Employee Information:** Name, Department, Role, Reporting Manager  
      
    
*   **Self-Appraisal Section:**  
      
    *   Key Achievements during the review period  
          
        
    *   Challenges faced and how they were managed  
          
        
    *   Initiatives or improvements introduced  
          
        
    *   Training, learning, or certifications completed  
          
        
*   **Manager Review Section:**  
      
    *   Manager’s observations on performance, behavior, and collaboration  
          
        
    *   Strengths and areas of improvement  
          
        
    *   Recommended actions (e.g., promotion, training, or recognition)  
          
        
*   **Rating:** Overall rating (e.g., _Exceeds Expectations, Meets Expectations, Needs Improvement_)  
      
    
*   **HR Notes:** Compliance remarks, process validations, and approval comments  
      
    

## 5.3 Appraisal Timeline

*   **Cycle Frequency:** Conducted annually (optionally semi-annually for specific departments)  
      
    
*   **Timeline Example:**  
      
    *   Self-Appraisal: Week 1–2  
          
        
    *   HR Review: Week 3  
          
        
    *   Manager Review: Week 4  
          
        
    *   Closure & Feedback: Week 5  
          
        

Notifications are sent automatically to ensure timely completion of each stage.

## 5.4 System Features (Implementation Notes)

*   Role-based access (Employee → HR → Manager)  
      
    
*   Status tracking for each stage (Draft → Submitted → HR Reviewed → Manager Reviewed → Finalized)  
      
    
*   Email and in-app notifications for pending actions  
      
    
*   HR dashboard to monitor completion rates  
      
    
*   Employees can download past appraisal reports for reference  
      
    

### Summary

Infer’s appraisal process is designed to be **simple, transparent, and accountable**, ensuring:

*   Every employee participates in self-evaluation  
      
    
*   HR validates the process for fairness and completeness  
      
    
*   Managers provide actionable and constructive feedback

## 6\. Learning (Upskill)

### Purpose

Facilitates continuous learning and competency development. Manages training catalog, enrollments, skill tracking, assessments, and certifications to ensure employees maintain required skills and grow their capabilities.

### 6.1 Courses

**What It Does:**

*   Catalog of all available learning content: online courses, classroom training, workshops, certifications
*   Each course includes metadata, prerequisites, and completion criteria

**Implementation Considerations:**

**Course Attributes:**

*   Title, Description, Category (Technical, Leadership, Compliance, Soft Skills)
*   Format: Online (self-paced), Instructor-Led (virtual/in-person), Blended
*   Duration: estimated hours/days to complete
*   Provider: Internal (company-created), External (Coursera, Udemy, LinkedIn Learning, etc.)
*   Cost: free or paid (track training budget if applicable)
*   Prerequisites: required prior courses or skills
*   Competencies/Skills Covered: what skills does this course develop (links to skill framework)

**Course Lifecycle:**

*   **Draft**: Being created, not yet published
*   **Published**: Available for enrollment
*   **Archived**: No longer offered, but historical enrollments remain

**Course Types:**

*   **Mandatory**: Required for all employees or specific roles (e.g., Security Training, Ethics Training)
*   **Recommended**: Suggested based on role, career path, or performance feedback
*   **Optional**: Employee chooses based on interest

**Content Hosting:**

*   If online course, link to external platform
*   For instructor-led, define schedule (sessions, dates, times, location/virtual link)

**Course Catalog Management:**

*   HR/Learning Admins curate catalog
*   Tag courses: by skill, department, grade level (e.g., "Advanced courses for Senior+ only")
*   Search and filter: employees can browse by category, duration, skill
*   Ratings/Reviews: optionally allow employees to rate courses (helps others choose relevant content)

**Recurrence/Renewal:**

*   Some courses must be renewed periodically (e.g., Safety Training every year, First Aid every 2 years)
*   System tracks expiry and sends reminders to re-enroll

### 6.2 Enrollment

**What It Does:**

*   Manages employee registration in courses
*   Tracks progress, completion, and attendance

**Implementation Considerations:**

**Enrollment Triggers:**

*   **Self-Enrollment**: Employee browses catalog and enrolls themselves
*   **Manager Assignment**: Manager assigns course to direct report (e.g., "Complete Communication Skills course by Q2")
*   **System Assignment**: Automatic enrollment based on rules:
    *   New hire onboarding courses (auto-enroll on join date)
    *   Mandatory compliance courses (auto-enroll all active employees)
    *   Role-based courses (auto-enroll when job profile changes)
    *   Renewal reminders (auto-enroll when certification expires)

**Enrollment Workflow:**

1.  **Registration**:
    1.  Check prerequisites: does employee meet requirements?
    2.  Check capacity: for instructor-led courses, is there space available?
    3.  Check approvals: does course require manager approval? (e.g., expensive external training)
    4.  If paid course, check budget allocation
2.  **Approval** (if required):
    1.  Manager approves/rejects enrollment request
    2.  Rejection reason captured
    3.  If approved, proceed to enrollment confirmation
3.  **Confirmation**:
    1.  Employee enrolled, receives confirmation with course details
    2.  For instructor-led: calendar invite with session schedule
    3.  For online: access link/credentials provided
4.  **In Progress**:
    1.  Track completion percentage (for modular courses)
    2.  Log activity: lessons completed, time spent, quiz attempts
    3.  For instructor-led: track attendance at each session
5.  **Completion**:
    1.  Course marked complete when:
        1.  All modules/lessons finished
        2.  Minimum passing score achieved (if assessment required)
        3.  Attendance met (e.g., 80% of sessions for instructor-led)
    2.  Issue certificate of completion (digital badge, PDF)
6.  **Incomplete/Dropped**:
    1.  If employee doesn't complete within deadline or drops out, mark as incomplete
    2.  Track reason: too difficult, not relevant, time constraints, etc.

**Deadline Management:**

*   Mandatory courses have hard deadlines
*   Reminders sent at intervals: 2 weeks before, 1 week before, day of deadline
*   Escalations: notify manager if employee misses mandatory course deadline
*   Grace period: allow X days post-deadline for completion before flagging as non-compliant

**Waitlists:**

*   For capacity-limited courses, maintain waitlist
*   Auto-promote from waitlist when spots open (cancellations, capacity increase)

**Batch Enrollments:**

*   Support enrolling entire teams or departments at once (e.g., "Enroll all Sales team in Product Training")
*   Bulk actions for Learning Admins

## 7\. HR Dashboards & Reports

### Purpose

Provides operational visibility and data-driven insights for HR, managers, and leadership. Focuses on accurate, auditable reporting tied to master data—not predictive analytics or KPIs, which are handled elsewhere.

### 7.1 Operational Reports

**What It Does:**

*   Pre-built, standardized reports for routine HR operations
*   Exportable formats (Excel, PDF, CSV) for offline analysis or compliance

**Implementation Considerations:**

**Core Reports to Implement:**

**Master Data Reports:**

*   **Employee Roster**: Complete list of active employees with key attributes (ID, Name, Department, Location, Job Profile, Grade, Manager, Join Date)
*   **New Hires**: Employees joined in date range
*   **Terminations**: Employees exited in date range (voluntary/involuntary, reason)
*   **Transfers**: Employees who changed department, location, or manager in date range
*   **Org Structure**: Hierarchical view of reporting relationships (tree or nested list)

**Attendance Reports:**

*   **Daily Attendance Summary**: Who was present/absent/on leave for a specific date
*   **Monthly Attendance**: Aggregate by employee: days present, absent, on leave, late arrivals, early departures
*   **Regularization Log**: All regularization requests (pending, approved, rejected) in date range
*   **Shift Roster**: Who's assigned to which shift for a given week/month
*   **Attendance Anomalies**: Employees with excessive absences, no check-ins, or suspicious patterns

**Leave Reports:**

*   **Leave Balance Summary**: Current balances for all employees by leave type
*   **Leave Taken**: Leave usage by employee, department, or leave type in date range
*   **Pending Leave Approvals**: Outstanding leave requests awaiting action
*   **Leave Forecast**: Projected leave (approved future leave) for capacity planning
*   **Comp-Off Expiry**: Comp-offs expiring soon (use-or-lose reminder)

**Performance Reports:**

*   **Review Cycle Status**: Who has/hasn't completed self-assessment, manager review
*   **Rating Distribution**: Breakdown of ratings across department, grade (for calibration)
*   **Goal Summary**: Goal achievement rates, goals in progress, overdue goals

**Learning Reports:**

*   **Enrollment Status**: Who's enrolled in what courses, completion percentages
*   **Mandatory Course Compliance**: Employees who completed/missed mandatory training
*   **Certification Status**: Active certifications by employee, expiring certifications
*   **Training Hours**: Total learning hours by employee, department (year-to-date)

**Report Parameterization:**

*   Date ranges: flexible (custom dates, last 7 days, last month, last quarter, YTD)
*   Filters: Department, Location, Grade, Manager, Employment Status
*   Grouping/Aggregation: Group by Department, Location, Manager for summary views
*   Sort options: by name, date, department, etc.

**Scheduling:**

*   Scheduled reports: auto-generate and email on cadence (daily, weekly, monthly)
*   Recipients: HR admins, managers, leadership (based on scope)
*   Example: "Email me Monthly Attendance Summary for my team every 1st of month"

**Access Control:**

*   Managers see reports only for their direct/indirect reports
*   HR sees reports for their assigned departments or organization-wide
*   Sensitive data (salaries, performance ratings) restricted to HR and senior leadership

### 7.2 Team/Org Views

**What It Does:**

*   Interactive, real-time dashboards for managers and HR to monitor their teams
*   Visual representations (charts, gauges, heatmaps) of key metrics

**Implementation Considerations:**

**Manager Dashboard:**

*   **My Team Overview**:
    *   Headcount, active vs. on leave today
    *   Pending actions: leave approvals, regularizations, review submissions
    *   Team availability calendar (who's in office, WFH, on leave this week)
*   **Attendance Summary**:
    *   Attendance percentage for team (current month, trend vs. last month)
    *   Employees with low attendance (flag for follow-up)
    *   Late arrival/early departure trends
*   **Leave Overview**:
    *   Leave requests pending my approval (count, list)
    *   Team leave forecast (next 2 weeks)
    *   Leave balance summary (who has high/low balances)
*   **Performance Tracking**:
    *   Review cycle status for my team (progress bar: X% completed)
    *   Overdue goals, goals at risk (upcoming deadlines)
    *   Upcoming review deadlines
*   **Learning Status**:
    *   Team members with mandatory training overdue
    *   Recent completions, certifications earned
    *   Team skills heatmap (strengths and gaps)

**HR Dashboard:**

*   **Organizational Metrics**:
    *   Total headcount, new hires this month, attrition rate
    *   Department-wise distribution (bar chart)
    *   Grade/Job profile distribution (pie chart)
*   **Attendance & Leave**:
    *   Organization-wide attendance % (trend line)
    *   Top departments by attendance, bottom departments
    *   Leave utilization rate (are people taking enough leave? burnout indicator)
    *   Pending leave approvals aging (requests older than X days)
*   **Performance & Development**:
    *   Review cycle completion status (progress across organization)
    *   Rating distribution (for calibration oversight)
    *   Training compliance by department (% completed mandatory courses)
    *   Certifications expiring in next 90 days (compliance risk)
*   **Compliance Alerts**:
    *   Employees with expired mandatory certifications
    *   Users without assigned managers (org structure gaps)
    *   Inactive users still in system (cleanup needed)
    *   Negative leave balances (policy violations)

**Visualization Guidelines:**

*   Use charts sparingly: only where they add clarity (trends, distributions, comparisons)
*   Prioritize tables with clear labeling for precise data
*   Color-coding: green/yellow/red for status indicators (good/warning/critical)
*   Drill-down: click on aggregate number to see underlying detail (e.g., click "5 pending approvals" → list of requests)

**Real-Time vs. Cached:**

*   Real-time data for: pending approvals, current day attendance, leave requests
*   Cached/Aggregated data for: historical trends, monthly summaries (refresh daily or on-demand)

### 7.3 Exports & Retention Controls

**What It Does:**

*   Allows authorized users to export data for external use (audits, payroll integration, analysis)
*   Enforces retention policies to comply with legal/regulatory requirements

**Implementation Considerations:**

**Export Functionality:**

**Export Formats:**

*   **Excel (XLSX)**: Most common, preserves formatting, supports multiple sheets
*   **CSV**: For data integration, import to other systems
*   **PDF**: For official documents, printing, archival
*   **JSON/XML**: For API consumers, system integrations

**Export Scope:**

*   Single record: export one employee's data (e.g., employee profile PDF)
*   Filtered dataset: export report results (e.g., all employees in Engineering department)
*   Bulk export: entire table (e.g., all attendance records for a month)

**Export Controls:**

*   **Permission-based**: Only authorized roles can export
    *   Managers: export own team data only
    *   HR: export department/organization data
    *   Auditors: export specific datasets for audit purposes
*   **Audit logging**: Every export is logged (who, what, when, IP address)
*   **Watermarking**: Optional watermark on PDFs (Confidential, Exported by \[Name\] on \[Date\])
*   **Data masking**: Sensitive fields (e.g., personal phone, address) can be masked in exports based on requester's role

**Export Use Cases:**

*   **Payroll**: Export attendance, leave, and work hours → send to payroll system
*   **Compliance Audits**: Export attendance ledger, leave records, certifications for external auditor review
*   **Management Reporting**: Export team performance data → present in board meeting
*   **Employee Self-Service**: Employee exports own data (profile, pay slips, tax forms)

**Retention Policies:**

**Purpose:**

*   Comply with legal requirements (labor laws, tax regulations, GDPR)
*   Manage storage costs (don't keep data forever if not required)
*   Protect privacy (delete personal data when no longer needed)

**Policy Definition:**

*   Define retention periods per data category:
    *   **Employee Master Data**: 7 years post-termination (typical legal requirement)
    *   **Attendance Records**: 3-5 years
    *   **Leave Records**: 3-5 years
    *   **Performance Reviews**: 3-7 years
    *   **Payroll Data**: 7+ years (tax/audit requirements)
    *   **Audit Logs**: 3-10 years (immutable, kept longer for forensics)

**Retention Lifecycle:**

1.  **Active**: Data is live, fully accessible, used for operations
2.  **Archived**: Data past retention threshold but not yet deleted
    1.  Moved to long-term storage (cheaper, slower access)
    2.  Read-only access (cannot modify)
    3.  Only accessible by HR admins/auditors with justification
    4.  Indexed for search but not in regular queries
3.  **Purged**: Data beyond legal retention period
    1.  Permanently deleted (cannot be recovered)
    2.  Automated purge jobs run periodically (e.g., monthly)
    3.  Purge log maintained (what was deleted, when, by which policy) for audit

**Implementation Features:**

*   **Automated Archival**: System automatically moves records to archive when they reach retention threshold (e.g., 5 years old)
*   **Manual Hold**: HR can place legal hold on data (prevent deletion if litigation/investigation is ongoing)
*   **Right to Erasure**: If employee requests data deletion (GDPR "right to be forgotten"), HR initiates manual purge workflow (with approval, ensuring no legal holds)
*   **Retention Dashboard**: HR views upcoming data for archival/purge, reviews and confirms
*   **Compliance Reports**: Prove to auditors that retention policies are enforced (show purge logs, archived data counts)

**Data Residency:**

*   If operating in multiple countries, data may need to be stored locally per jurisdiction (e.g., EU employee data must stay in EU)
*   System supports tagging data by residency requirement
*   Exports respect residency (cannot export EU data to US server without compliance)

## Cross-Module Integration Points

iPersonnel is the central nervous system. Here's how it connects to other modules:

### With iConnect:

*   **User Profiles**: iPersonnel master data populates iConnect profiles (name, photo, department, manager)
*   **Availability Status**: Leave and WFH from iPersonnel drives "On Leave" / "Working From Home" banners in iConnect Dashboard
*   **Org Structure**: Departments and reporting relationships power iConnect's people directory and search
*   **Targeting**: iConnect announcements target audiences based on iPersonnel attributes (department, location, grade)

### With iTimeGov:

*   **User Provisioning**: iPersonnel creates/updates users in iTimeGov when employees join/transfer
*   **Leave Eligibility**: Employees on leave (from iPersonnel) cannot log time entries in iTimeGov for those dates
*   **Role-Based Access**: iPersonnel roles (Manager, PM) determine project-level permissions in iTimeGov
*   **Attendance Correlation**: iPersonnel attendance (present/absent) compared with iTimeGov time entries (did they log hours on days they were absent?)

### With Cross-Cutting Services:

*   **Identity & SSO**: iPersonnel is the source of user identities; SSO tokens carry employee ID, roles from iPersonnel
*   **Authorization**: iPersonnel roles and org structure feed into policy engine for access control decisions
*   **Audit**: All changes in iPersonnel (promotions, terminations, leave approvals) are logged to central audit service
*   **Notifications**: iPersonnel triggers events (leave approved, review due, certification expiring) → notification service sends emails/in-app alerts

## Implementation Priorities & Phasing

Given the scope of iPersonnel, recommended implementation sequence:

**Phase 1 (Foundation):**

*   Master Data & Provisioning (Users, Org Model)
*   Roles & Policies (basic setup)
*   Holiday Calendar (org-wide)
*   Simple Leave (Balances, Requests, Approvals for 1-2 leave types)

**Phase 2 (Attendance & Compliance):**

*   Attendance Ledger (basic check-in/out aggregation)
*   Regularization workflow
*   Shifts (if required by business)
*   Regional Holiday Calendars
*   HR Dashboards (operational reports)

**Phase 3 (Performance & Development):**

*   Performance: appraisals
*   Basic dashboards for managers

**Phase 4 ( Features):**

*   Learning:Course enrollments
*   Advanced analytics and exports
*   Retention policies automation

## Key Design Principles for Implementation

1.  **Audit Everything**: Every state change must be logged with who, what, when, why. iPersonnel deals with sensitive HR data—trust requires transparency.
2.  **Effective Dating**: Most changes (promotions, transfers, org structure) happen with future effective dates. System must support "as-of" date queries (show me the org structure as it was on Jan 1, 2024).
3.  **Immutable History**: Never delete historical records. Terminated employees, old performance reviews, expired certifications—keep them all. Mark as inactive/archived, but preserve for audits.
4.  **Fail-Closed Authorization**: If permission check fails or is ambiguous, deny access. HR data is confidential—better to over-restrict than leak.
5.  **Workflow State Machines**: Leave requests, regularizations, performance reviews all follow state machines. Define valid state transitions explicitly, reject invalid actions (can't approve already-rejected request).
6.  **Notifications Without Noise**: Send timely reminders (leave approval pending, review due) but don't spam. Allow users to set preferences (digest emails, quiet hours).
7.  **Data Validation at Entry**: Validate early and provide clear error messages. Don't let users submit invalid leave requests (no balance) or performance reviews (missing required fields).
8.  **Manager Hierarchies**: Many features (approvals, dashboards) rely on manager relationships. Handle edge cases: acting managers, multiple managers (matrix orgs), temporary delegation.
9.  **Privacy by Design**: Only show users the data they need. Employees see own records, managers see direct reports, HR sees their scope. Performance ratings are highly sensitive—restrict tightly.
10.  **Integration-Ready**: iPersonnel will be integrated with payroll, benefits, recruiting systems. Design data models with standard identifiers, version APIs, provide webhooks for change events.