"""
EventBridge helper for iNexus
Handles event publishing and processing
"""
import boto3
import json
from datetime import datetime
from typing import Dict, Any, List
import logging

logger = logging.getLogger(__name__)


class EventPublisher:
    """Helper for publishing events to EventBridge"""
    
    def __init__(self, event_bus_name: str = 'default'):
        self.eventbridge = boto3.client('events')
        self.event_bus_name = event_bus_name
    
    def publish_event(
        self,
        source: str,
        detail_type: str,
        detail: Dict[str, Any],
        resources: List[str] = None
    ) -> bool:
        """Publish an event to EventBridge"""
        try:
            event_entry = {
                'Source': source,
                'DetailType': detail_type,
                'Detail': json.dumps(detail),
                'EventBusName': self.event_bus_name,
                'Time': datetime.utcnow()
            }
            
            if resources:
                event_entry['Resources'] = resources
            
            response = self.eventbridge.put_events(
                Entries=[event_entry]
            )
            
            if response['FailedEntryCount'] == 0:
                logger.info(f"Published event: {detail_type} from {source}")
                return True
            else:
                logger.error(f"Failed to publish event: {response['Entries']}")
                return False
            
        except Exception as e:
            logger.error(f"Failed to publish event: {str(e)}")
            return False
    
    def publish_employee_event(
        self,
        action: str,
        employee_id: str,
        tenant_id: str,
        user_id: str,
        details: Dict[str, Any] = None
    ) -> bool:
        """Publish employee-related events"""
        detail = {
            'action': action,
            'employeeId': employee_id,
            'tenantId': tenant_id,
            'userId': user_id,
            'timestamp': datetime.utcnow().isoformat(),
            'details': details or {}
        }
        
        return self.publish_event(
            source='ipersonnel.employee',
            detail_type=f'Employee {action.title()}',
            detail=detail,
            resources=[f'employee/{employee_id}']
        )
    
    def publish_role_event(
        self,
        action: str,
        role_id: str,
        user_id: str,
        tenant_id: str,
        details: Dict[str, Any] = None
    ) -> bool:
        """Publish role-related events"""
        detail = {
            'action': action,
            'roleId': role_id,
            'userId': user_id,
            'tenantId': tenant_id,
            'timestamp': datetime.utcnow().isoformat(),
            'details': details or {}
        }
        
        return self.publish_event(
            source='ipersonnel.roles',
            detail_type=f'Role {action.title()}',
            detail=detail,
            resources=[f'role/{role_id}']
        )