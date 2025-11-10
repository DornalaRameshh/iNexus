Table: iPersonnel_MasterData 

Global secondary indexes (4) Info
Delete
Create index

1


Item radio selector	
Name
Status
Partition key
Sort key
Read capacity
Write capacity
Projected attributes
Size
Item count
hierarchy-index
Active
GSI2PK (String)
GSI2SK (String)
On-demand
On-demand
Keys only
0 bytes
0
manager-team-index
Active
GSI3PK (String)
GSI3SK (String)
On-demand
On-demand
Keys only
0 bytes
0
searchable-directory-index
Active
GSI4PK (String)
GSI4SK (String)
On-demand
On-demand
Include: department, email, firstName, lastName
0 bytes
0
tenant-entity-index
Active
GSI1PK (String)
GSI1SK (String)
On-demand
On-demand
All
0 bytes
0




{
  "PK": {
    "S": "TENANT#T001#USER#6ad01552-e7bb-4f40-8e11-1f67f4399457"
  },
  "SK": {
    "S": "METADATA#2025-11-07T12:00:00Z"
  },
  "CreatedAt": {
    "S": "2025-11-07T12:00:00Z"
  },
  "CreatedBy": {
    "S": "SYSTEM"
  },
  "Data": {
    "M": {
      "bandId": {
        "S": "BAND_SYSTEM"
      },
      "cognitoUserID": {
        "S": "446874b8-40d1-7032-8a4d-b9481aaa1726"
      },
      "dateOfJoining": {
        "S": "2025-11-07"
      },
      "departmentId": {
        "S": "SYSTEM"
      },
      "designation": {
        "S": "System Administrator"
      },
      "email": {
        "S": "admin@ipersonnel.com"
      },
      "employeeId": {
        "S": "6ad01552-e7bb-4f40-8e11-1f67f4399457"
      },
      "employmentType": {
        "S": "SYSTEM"
      },
      "firstName": {
        "S": "System"
      },
      "gradeId": {
        "S": "GRADE_SYSTEM"
      },
      "lastName": {
        "S": "Administrator"
      },
      "managerId": {
        "NULL": true
      },
      "phoneNumber": {
        "S": "+1-555-ADMIN"
      },
      "workLocation": {
        "S": "GLOBAL"
      }
    }
  },
  "EffectiveFrom": {
    "S": "2025-11-07"
  },
  "EffectiveTo": {
    "NULL": true
  },
  "EntityId": {
    "S": "6ad01552-e7bb-4f40-8e11-1f67f4399457"
  },
  "entityType": {
    "S": "USER#T001"
  },
  "EntityType": {
    "S": "USER"
  },
  "hierStatus": {
    "S": "ACTIVE#0"
  },
  "managerTeam": {
    "S": "NONE#6ad01552-e7bb-4f40-8e11-1f67f4399457"
  },
  "searchDir": {
    "S": "T001#System Administrator#admin@ipersonnel.com"
  },
  "SearchText": {
    "S": "system administrator admin@ipersonnel.com"
  },
  "Status": {
    "S": "ACTIVE"
  },
  "Tags": {
    "SS": [
      "ADMIN",
      "SYSTEM"
    ]
  },
  "TenantId": {
    "S": "T001"
  },
  "tid": {
    "S": "T001"
  },
  "UpdatedAt": {
    "S": "2025-11-07T12:00:00Z"
  },
  "UpdatedBy": {
    "S": "SYSTEM"
  },
  "Version": {
    "N": "1"
  }
}




############## 
Table: iPersonnel_Roles 

Global secondary indexes (4) Info
Delete
Create index

1


Item radio selector	
Name
Status
Partition key
Sort key
Read capacity
Write capacity
Projected attributes
Size
Item count
parent-role-index
Active
GSI3PK (String)
GSI3SK (String)
On-demand
On-demand
Keys only
0 bytes
0
role-category-index
Active
GSI4PK (String)
GSI4SK (String)
On-demand
On-demand
Keys only
0 bytes
0
role-name-index
Active
role (String)
rid (String)
On-demand
On-demand
All
8 kilobytes
3
tenant-roles-index
Active
GSI2PK (String)
GSI2SK (String)
On-demand
On-demand
All
0 bytes
0




{
  "rid": {
    "S": "219fc390-c1c7-4b9e-92c5-ccc738d9b26f"
  },
  "SK": {
    "S": "METADATA#2025-11-07T12:30:00Z"
  },
  "CreatedAt": {
    "S": "2025-11-07T12:30:00Z"
  },
  "CreatedBy": {
    "S": "SYSTEM"
  },
  "Data": {
    "M": {
      "description": {
        "S": "Super administrator with comprehensive system access and management capabilities"
      },
      "isActive": {
        "BOOL": true
      },
      "parentRoleId": {
        "NULL": true
      },
      "roleLevel": {
        "N": "1"
      },
      "roleName": {
        "S": "System Administrator"
      }
    }
  },
  "EffectiveFrom": {
    "S": "2025-11-07"
  },
  "EffectiveTo": {
    "NULL": true
  },
  "EntityId": {
    "S": "SYSTEM_ADMIN"
  },
  "EntityType": {
    "S": "ROLE"
  },
  "hierStatus": {
    "S": "ACTIVE#1"
  },
  "PK": {
    "S": "TENANT#T001#ROLE#SYSTEM_ADMIN"
  },
  "Policies": {
    "M": {
      "*": {
        "M": {
          "allow": {
            "M": {
              "admin": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              }
            }
          },
          "DeniedCreators": {
            "M": {}
          },
          "DeniedIds": {
            "M": {}
          },
          "deny": {
            "M": {}
          },
          "SelectedCreators": {
            "M": {}
          },
          "SelectedIds": {
            "M": {}
          }
        }
      },
      "Analytics": {
        "M": {
          "allow": {
            "M": {
              "create": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "export": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "manage_dashboards": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "schedule_reports": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              }
            }
          }
        }
      },
      "Attendance": {
        "M": {
          "allow": {
            "M": {
              "approve": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "create": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "delete": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "manage_attendance_policies": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "manage_shifts": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "override_attendance": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "regularize": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "update": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view_reports": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              }
            }
          }
        }
      },
      "AuditLog": {
        "M": {
          "allow": {
            "M": {
              "export": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "investigate": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "purge": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              }
            }
          }
        }
      },
      "Employee": {
        "M": {
          "allow": {
            "M": {
              "create": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "delete": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "export": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "import": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "manage": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "update": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              }
            }
          }
        }
      },
      "Learning": {
        "M": {
          "allow": {
            "M": {
              "approve": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "assign_mandatory": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "create": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "delete": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "manage_certifications": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "manage_courses": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "update": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view_compliance": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              }
            }
          }
        }
      },
      "Leave": {
        "M": {
          "allow": {
            "M": {
              "approve": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "carry_forward": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "create": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "delete": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "encash": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "manage_balances": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "manage_leave_policies": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "update": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view_calendars": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              }
            }
          }
        }
      },
      "Performance": {
        "M": {
          "allow": {
            "M": {
              "approve": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "create": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "delete": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "finalize": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "manage_cycles": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "update": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view_analytics": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              }
            }
          }
        }
      },
      "Roles": {
        "M": {
          "allow": {
            "M": {
              "assign": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "create": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "delete": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "manage_hierarchy": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "manage_policies": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "update": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              }
            }
          }
        }
      },
      "System": {
        "M": {
          "allow": {
            "M": {
              "backup": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "configure": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "maintain": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "monitor": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "restore": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              }
            }
          }
        }
      },
      "Users": {
        "M": {
          "allow": {
            "M": {
              "create": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "delete": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "impersonate": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "manage": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "reset_password": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "update": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              },
              "view": {
                "L": [
                  {
                    "S": "all"
                  }
                ]
              }
            }
          }
        }
      }
    }
  },
  "role": {
    "S": "System Administrator"
  },
  "roleUsers": {
    "S": "SYSTEM_ADMIN#0"
  },
  "SearchText": {
    "S": "system administrator admin role comprehensive"
  },
  "Status": {
    "S": "ACTIVE"
  },
  "Tags": {
    "SS": [
      "ADMIN",
      "COMPREHENSIVE",
      "SYSTEM"
    ]
  },
  "TenantId": {
    "S": "T001"
  },
  "tid": {
    "S": "T001"
  },
  "UpdatedAt": {
    "S": "2025-11-07T12:30:00Z"
  },
  "UpdatedBy": {
    "S": "SYSTEM"
  },
  "Version": {
    "N": "1"
  }
}
########################

table: iPersonnel_RoleAssignments


Global secondary indexes (4) Info
Delete
Create index

1


Item radio selector	
Name
Status
Partition key
Sort key
Read capacity
Write capacity
Projected attributes
Size
Item count
expiring-grants-index
Active
GSI4PK (String)
GSI4SK (String)
On-demand
On-demand
Include: expiresAt, roleName
0 bytes
0
module-assignments-index
Active
GSI3PK (String)
GSI3SK (String)
On-demand
On-demand
All
0 bytes
0
role-users-index
Active
GSI2PK (String)
GSI2SK (String)
On-demand
On-demand
All
0 bytes
0
tenant-assignments-index
Active
GSI1PK (String)


{
  "userID": {
    "S": "6ad01552-e7bb-4f40-8e11-1f67f4399457"
  },
  "SK": {
    "S": "ROLE#SYSTEM_ADMIN#2025-11-07T12:00:00Z"
  },
  "AssignedAt": {
    "S": "2025-11-07T12:00:00Z"
  },
  "AssignedBy": {
    "S": "SYSTEM"
  },
  "AssignmentContext": {
    "S": "SYSTEM_INITIALIZATION"
  },
  "CreatedAt": {
    "S": "2025-11-07T12:00:00Z"
  },
  "EffectiveFrom": {
    "S": "2025-11-07T12:00:00Z"
  },
  "EntityType": {
    "S": "ROLE_ASSIGNMENT"
  },
  "IsActive": {
    "BOOL": true
  },
  "PK": {
    "S": "TENANT#T001#ASSIGNMENT#6ad01552-e7bb-4f40-8e11-1f67f4399457"
  },
  "roleAssignments": {
    "S": "T001#SYSTEM_ADMIN#6ad01552-e7bb-4f40-8e11-1f67f4399457"
  },
  "RoleID": {
    "S": "SYSTEM_ADMIN"
  },
  "RoleName": {
    "S": "System Administrator"
  },
  "RoleRID": {
    "S": "219fc390-c1c7-4b9e-92c5-ccc738d9b26f"
  },
  "TenantId": {
    "S": "T001"
  },
  "tenantUsers": {
    "S": "T001#6ad01552-e7bb-4f40-8e11-1f67f4399457#ACTIVE"
  },
  "tid": {
    "S": "T001"
  },
  "UpdatedAt": {
    "S": "2025-11-07T12:00:00Z"
  },
  "UserID": {
    "S": "6ad01552-e7bb-4f40-8e11-1f67f4399457"
  }
}