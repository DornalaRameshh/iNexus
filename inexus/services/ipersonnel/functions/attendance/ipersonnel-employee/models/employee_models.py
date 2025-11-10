"""
Employee data models for iPersonnel
Based on the MasterDataTable design from the DynamoDB schema
"""
from typing import Dict, Any, Optional, List
from datetime import datetime, date
from dataclasses import dataclass, asdict, field
from enum import Enum
import uuid


class EmployeeStatus(Enum):
    ACTIVE = "ACTIVE"
    INACTIVE = "INACTIVE"
    TERMINATED = "TERMINATED"
    ON_LEAVE = "ON_LEAVE"
    PROBATION = "PROBATION"


class EmploymentType(Enum):
    FULL_TIME = "FULL_TIME"
    PART_TIME = "PART_TIME"
    CONTRACT = "CONTRACT"
    INTERN = "INTERN"
    CONSULTANT = "CONSULTANT"


class MaritalStatus(Enum):
    SINGLE = "SINGLE"
    MARRIED = "MARRIED"
    DIVORCED = "DIVORCED"
    WIDOWED = "WIDOWED"


@dataclass
class Address:
    """Address information"""
    street: str
    city: str
    state: str
    country: str
    postal_code: str
    address_type: str = "HOME"  # HOME, OFFICE, PERMANENT, CURRENT


@dataclass
class EmergencyContact:
    """Emergency contact information"""
    name: str
    relationship: str
    phone: str
    email: Optional[str] = None
    address: Optional[Address] = None


@dataclass
class EmployeePersonalInfo:
    """Personal information for employee"""
    first_name: str
    last_name: str
    middle_name: Optional[str] = None
    date_of_birth: Optional[str] = None  # ISO date string
    gender: Optional[str] = None
    marital_status: Optional[MaritalStatus] = None
    nationality: Optional[str] = None
    blood_group: Optional[str] = None
    personal_email: Optional[str] = None
    personal_phone: Optional[str] = None
    addresses: List[Address] = field(default_factory=list)
    emergency_contacts: List[EmergencyContact] = field(default_factory=list)


@dataclass
class EmployeeJobInfo:
    """Job-related information"""
    employee_id: str
    job_title: str
    department_id: str
    location_id: str
    employee_number: Optional[str] = None
    manager_id: Optional[str] = None
    cost_center: Optional[str] = None
    employment_type: EmploymentType = EmploymentType.FULL_TIME
    hire_date: Optional[str] = None  # ISO date string
    probation_end_date: Optional[str] = None
    termination_date: Optional[str] = None
    salary_grade: Optional[str] = None
    salary_band: Optional[str] = None
    work_location_type: str = "OFFICE"  # OFFICE, WFH, HYBRID, REMOTE, FIELD


@dataclass
class EmployeeSystemInfo:
    """System-related information"""
    user_id: str  # UUID from Cognito
    email: str
    phone: Optional[str] = None
    status: EmployeeStatus = EmployeeStatus.ACTIVE
    is_manager: bool = False
    direct_reports: List[str] = field(default_factory=list)
    skills: List[str] = field(default_factory=list)
    certifications: List[str] = field(default_factory=list)


@dataclass
class Employee:
    """Complete employee model"""
    # Core identifiers
    tenant_id: str
    employee_id: str
    
    # Information categories
    personal_info: EmployeePersonalInfo
    job_info: EmployeeJobInfo
    system_info: EmployeeSystemInfo
    
    # Metadata
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
    created_by: str = "SYSTEM"
    updated_by: str = "SYSTEM"
    version: int = 1
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Employee':
        """Create Employee from dictionary"""
        # Handle nested objects
        personal_info = EmployeePersonalInfo(**data.get('personal_info', {}))
        job_info = EmployeeJobInfo(**data.get('job_info', {}))
        system_info = EmployeeSystemInfo(**data.get('system_info', {}))
        
        return cls(
            tenant_id=data['tenant_id'],
            employee_id=data['employee_id'],
            personal_info=personal_info,
            job_info=job_info,
            system_info=system_info,
            created_at=data.get('created_at', datetime.utcnow().isoformat()),
            updated_at=data.get('updated_at', datetime.utcnow().isoformat()),
            created_by=data.get('created_by', 'SYSTEM'),
            updated_by=data.get('updated_by', 'SYSTEM'),
            version=data.get('version', 1)
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert Employee to dictionary"""
        # Helper function to convert enums to strings
        def serialize_value(value):
            if isinstance(value, Enum):
                return value.value
            elif isinstance(value, dict):
                return {k: serialize_value(v) for k, v in value.items()}
            elif isinstance(value, list):
                return [serialize_value(item) for item in value]
            else:
                return value
        
        return serialize_value(asdict(self))
    
    def to_dynamodb_item(self) -> Dict[str, Any]:
        """Convert to DynamoDB item format following MasterDataTable schema"""
        timestamp = datetime.utcnow().isoformat()
        
        # Helper function to convert enums to strings
        def serialize_value(value):
            if isinstance(value, Enum):
                return value.value
            elif isinstance(value, dict):
                return {k: serialize_value(v) for k, v in value.items()}
            elif isinstance(value, list):
                return [serialize_value(item) for item in value]
            else:
                return value
        
        # Combine all data into the Data attribute
        data = {
            'personalInfo': serialize_value(asdict(self.personal_info)),
            'jobInfo': serialize_value(asdict(self.job_info)),
            'systemInfo': serialize_value(asdict(self.system_info))
        }
        
        # Create search text for GSI4
        search_terms = [
            self.personal_info.first_name,
            self.personal_info.last_name,
            self.personal_info.middle_name or "",
            self.job_info.employee_id,
            self.system_info.email,
            self.job_info.job_title
        ]
        search_text = " ".join(filter(None, search_terms)).lower()
        
        item = {
            'PK': f'TENANT#{self.tenant_id}#USER#{self.employee_id}',
            'SK': f'METADATA#{timestamp}',
            'EntityType': 'USER',
            'TenantId': self.tenant_id,
            'EntityId': self.employee_id,
            'Status': self.system_info.status.value,
            'CreatedAt': self.created_at,
            'UpdatedAt': timestamp,
            'CreatedBy': self.created_by,
            'UpdatedBy': self.updated_by,
            'Version': self.version,
            'EffectiveFrom': self.job_info.hire_date or timestamp[:10],
            'EffectiveTo': self.job_info.termination_date,
            'Data': data,
            'SearchText': search_text,
            'Tags': [
                'EMPLOYEE',
                self.system_info.status.value,
                self.job_info.employment_type.value
            ]
        }
        
        # Add GSI attributes
        # GSI1: Universal Entity Index
        item['GSI1PK'] = f'TENANT#{self.tenant_id}#ENTITY'
        item['GSI1SK'] = f'USER#{self.system_info.status.value}#{self.created_at}'
        
        # GSI2: Hierarchy Index (if has manager)
        if self.job_info.manager_id:
            item['GSI2PK'] = f'TENANT#{self.tenant_id}#PARENT#{self.job_info.manager_id}'
            item['GSI2SK'] = f'USER#{self.employee_id}'
        
        # GSI3: Manager & Team Index (if is manager)
        if self.system_info.is_manager:
            item['GSI3PK'] = f'TENANT#{self.tenant_id}#MANAGER#{self.employee_id}'
            item['GSI3SK'] = f'{self.job_info.hire_date or timestamp[:10]}#USER#{self.employee_id}'
        
        # GSI4: Searchable Directory
        item['GSI4PK'] = f'TENANT#{self.tenant_id}#SEARCH'
        item['GSI4SK'] = f'{search_text}#USER#{self.employee_id}'
        
        return item
    
    @classmethod
    def from_dynamodb_item(cls, item: Dict[str, Any]) -> 'Employee':
        """Create Employee from DynamoDB item"""
        data = item['Data']
        
        # Extract tenant_id and employee_id from PK
        pk_parts = item['PK'].split('#')
        tenant_id = pk_parts[1]
        employee_id = pk_parts[3]
        
        personal_info = EmployeePersonalInfo(**data.get('personalInfo', {}))
        job_info = EmployeeJobInfo(**data.get('jobInfo', {}))
        system_info = EmployeeSystemInfo(**data.get('systemInfo', {}))
        
        return cls(
            tenant_id=tenant_id,
            employee_id=employee_id,
            personal_info=personal_info,
            job_info=job_info,
            system_info=system_info,
            created_at=item.get('CreatedAt'),
            updated_at=item.get('UpdatedAt'),
            created_by=item.get('CreatedBy'),
            updated_by=item.get('UpdatedBy'),
            version=item.get('Version', 1)
        )
    
    def get_full_name(self) -> str:
        """Get full name of employee"""
        parts = [
            self.personal_info.first_name,
            self.personal_info.middle_name,
            self.personal_info.last_name
        ]
        return " ".join(filter(None, parts))
    
    def is_active(self) -> bool:
        """Check if employee is active"""
        return self.system_info.status == EmployeeStatus.ACTIVE
    
    def get_manager_hierarchy(self) -> List[str]:
        """Get manager hierarchy (to be implemented with recursive queries)"""
        # This would require additional queries to build the hierarchy
        return [self.job_info.manager_id] if self.job_info.manager_id else []


@dataclass
class EmployeeCreateRequest:
    """Request model for creating an employee"""
    # Required fields
    first_name: str
    last_name: str
    email: str
    job_title: str
    department_id: str
    location_id: str
    employment_type: str = "FULL_TIME"
    
    # Optional fields
    employee_number: Optional[str] = None
    middle_name: Optional[str] = None
    personal_email: Optional[str] = None
    phone: Optional[str] = None
    manager_id: Optional[str] = None
    hire_date: Optional[str] = None
    cost_center: Optional[str] = None
    salary_grade: Optional[str] = None
    work_location_type: str = "OFFICE"
    
    # Personal info
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    marital_status: Optional[str] = None
    nationality: Optional[str] = None
    
    def to_employee(self, tenant_id: str, employee_id: str, user_id: str) -> Employee:
        """Convert request to Employee model"""
        personal_info = EmployeePersonalInfo(
            first_name=self.first_name,
            last_name=self.last_name,
            middle_name=self.middle_name,
            date_of_birth=self.date_of_birth,
            gender=self.gender,
            marital_status=MaritalStatus(self.marital_status) if self.marital_status else None,
            nationality=self.nationality,
            personal_email=self.personal_email,
            personal_phone=self.phone
        )
        
        job_info = EmployeeJobInfo(
            employee_id=employee_id,
            employee_number=self.employee_number,
            job_title=self.job_title,
            department_id=self.department_id,
            location_id=self.location_id,
            manager_id=self.manager_id,
            cost_center=self.cost_center,
            employment_type=EmploymentType(self.employment_type),
            hire_date=self.hire_date or datetime.utcnow().date().isoformat(),
            salary_grade=self.salary_grade,
            work_location_type=self.work_location_type
        )
        
        system_info = EmployeeSystemInfo(
            user_id=user_id,
            email=self.email,
            phone=self.phone,
            status=EmployeeStatus.ACTIVE
        )
        
        return Employee(
            tenant_id=tenant_id,
            employee_id=employee_id,
            personal_info=personal_info,
            job_info=job_info,
            system_info=system_info
        )


@dataclass
class EmployeeUpdateRequest:
    """Request model for updating an employee"""
    # Fields that can be updated
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    middle_name: Optional[str] = None
    personal_email: Optional[str] = None
    phone: Optional[str] = None
    job_title: Optional[str] = None
    department_id: Optional[str] = None
    location_id: Optional[str] = None
    manager_id: Optional[str] = None
    cost_center: Optional[str] = None
    salary_grade: Optional[str] = None
    work_location_type: Optional[str] = None
    status: Optional[str] = None
    
    # Personal info updates
    date_of_birth: Optional[str] = None
    gender: Optional[str] = None
    marital_status: Optional[str] = None
    nationality: Optional[str] = None
    
    def get_updates(self) -> Dict[str, Any]:
        """Get dictionary of non-None updates"""
        updates = {}
        for key, value in asdict(self).items():
            if value is not None:
                updates[key] = value
        return updates