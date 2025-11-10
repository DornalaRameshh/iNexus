1. iPersonnel_MasterData
Field	Value
PK	PK (String) — e.g. TENANT#T001#USER#...
SK	SK (String) — e.g. METADATA#...
Purpose	Stores tenant-scoped master/user-like entities (users/employees/etc.)

Global Secondary Indexes

GSI name	PK	SK	Projection	Notes
hierarchy-index	GSI2PK (String)	GSI2SK (String)	Keys only	Likely for org/hierarchy lookups
manager-team-index	GSI3PK (String)	GSI3SK (String)	Keys only	Manager → team mapping
searchable-directory-index	GSI4PK (String)	GSI4SK (String)	Include: department, email, firstName, lastName	This is the one using SearchText / directory search
tenant-entity-index	GSI1PK (String)	GSI1SK (String)	All	List entities per tenant

Example item (user) key fields

Attribute	Value (example)
PK	TENANT#T001#USER#6ad0...9457
SK	METADATA#2025-11-07T12:00:00Z
TenantId / tid	T001
searchDir	T001#System Administrator#admin@ipersonnel.com
SearchText	system administrator admin@ipersonnel.com
2. iPersonnel_Roles
Field	Value
PK	TENANT#T001#ROLE#...
SK	METADATA#...
Purpose	Stores role definitions + policies

Global Secondary Indexes

GSI name	PK	SK	Projection
parent-role-index	GSI3PK	GSI3SK	Keys only
role-category-index	GSI4PK	GSI4SK	Keys only
role-name-index	role	rid	All
tenant-roles-index	GSI2PK	GSI2SK	All
3. iPersonnel_RoleAssignments
Field	Value
PK	TENANT#T001#ASSIGNMENT#<UserID>
SK	ROLE#<ROLECODE>#<timestamp>
Purpose	“User X in tenant Y has role Z”

Global Secondary Indexes

GSI name	PK	SK	Projection
tenant-assignments-index	GSI1PK	(not shown but implied)	—
role-users-index	GSI2PK	GSI2SK	All
module-assignments-index	GSI3PK	GSI3SK	All
expiring-grants-index	GSI4PK	GSI4SK	Include: expiresAt, roleName

Example item key fields

Attribute	Value
PK	TENANT#T001#ASSIGNMENT#6ad0...9457
SK	ROLE#SYSTEM_ADMIN#2025-11-07T12:00:00Z
userID / UserID	6ad0...9457
tenantUsers	T001#6ad0...9457#ACTIVE
4. iPersonnel_Analytics
Field	Value
PK	PK (String)
SK	SK (String)

GSIs

GSI name	PK	SK	Projection
time-series-dashboard-index	GSI1PK	GSI1SK	All
compliance-alerts-index	GSI2PK	GSI2SK	All
5. iPersonnel_Attendance
Field	Value
PK	PK
SK	SK

GSIs

GSI name	PK	SK	Projection
date-location-index	GSI1PK	GSI1SK	Include: lateBy, actualWorkHours, earlyExit
department-attendance-index	GSI2PK	GSI2SK	Keys only
manager-approvals-index	GSI3PK	GSI3SK	All
exception-tracking-index	GSI4PK	GSI4SK	Include: location, approvalStatus, reason, device
6. iPersonnel_AuditLog
Field	Value
PK	PK
SK	SK

GSIs

GSI name	PK	SK	Projection
user-activity-index	GSI1PK	GSI1SK	All
resource-action-audit-index	GSI2PK	GSI2SK	All
security-investigation-index	GSI3PK	GSI3SK	All
7. iPersonnel_Learning
Field	Value
PK	PK
SK	SK

GSIs

GSI name	PK	SK	Projection
course-catalog-index	GSI1PK	GSI1SK	All
skills-certifications-index	GSI2PK	GSI2SK	Include: expiryDate, certificationName, proficiencyLevel
compliance-waitlist-index	GSI3PK	GSI3SK	All
8. iPersonnel_Leave
Field	Value
PK	PK
SK	SK

GSIs

GSI name	PK	SK	Projection
leave-management-index	GSI1PK	GSI1SK	All
approval-queue-index	GSI2PK	GSI2SK	Keys only
time-sensitive-alerts-index	GSI3PK	GSI3SK	Include: expiryDate, balance, daysRemaining
9. iPersonnel_Performance
Field	Value
PK	PK
SK	SK

GSIs

GSI name	PK	SK	Projection
appraisal-status-index	GSI1PK	GSI1SK	Include: promotionRecommended, trainingRecommended, overallRating
review-queue-index	GSI2PK	GSI2SK	Keys only
talent-management-index	GSI3PK	GSI3SK	Include: areasOfImprovement, recommendedActions, overallRating



###### role data example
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