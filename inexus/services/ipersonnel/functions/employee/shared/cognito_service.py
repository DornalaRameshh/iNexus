"""
Cognito User Pool service for managing user accounts when employees are created
Handles user creation, password options, and email invitations
"""
import boto3
import json
import uuid
import logging
from typing import Dict, Any, Optional
from botocore.exceptions import ClientError

logger = logging.getLogger(__name__)


class CognitoUserService:
    """Service for managing Cognito user pool operations"""
    
    def __init__(self):
        self.cognito_client = boto3.client('cognito-idp')
        self.ses_client = boto3.client('ses')
        
    def create_user_account(self, employee_data: Dict[str, Any], password_option: str = 'send_email', 
                          temporary_password: Optional[str] = None) -> Dict[str, Any]:
        """
        Create Cognito user account for new employee
        
        Args:
            employee_data: Employee information
            password_option: 'send_email', 'set_password', or 'temporary_password'
            temporary_password: Temporary password if password_option is 'set_password'
        
        Returns:
            Dict with success status and user details
        """
        try:
            user_pool_id = self._get_user_pool_id()
            email = employee_data.get('email')
            if not email:
                return {
                    'success': False,
                    'error': 'Email is required for user account creation',
                    'error_code': 'MISSING_EMAIL'
                }
            
            username = employee_data.get('employee_number') or employee_data.get('employee_id')
            if not username:
                # Generate a unique username if neither employee_number nor employee_id is available
                import uuid
                username = str(uuid.uuid4())[:8]  # Use first 8 chars of UUID
            
            # Prepare user attributes - use only basic attributes to avoid schema issues
            user_attributes = [
                {'Name': 'email', 'Value': email},
                {'Name': 'email_verified', 'Value': 'true'},
                {'Name': 'given_name', 'Value': employee_data['first_name']},
                {'Name': 'family_name', 'Value': employee_data['last_name']},
            ]
            
            # Create user based on password option
            if password_option == 'send_email':
                result = self._create_user_with_email_invitation(
                    user_pool_id, username, user_attributes, employee_data
                )
            elif password_option == 'set_password':
                if not temporary_password:
                    temporary_password = self._generate_temporary_password()
                result = self._create_user_with_password(
                    user_pool_id, username, user_attributes, temporary_password, employee_data
                )
            elif password_option == 'temporary_password':
                temp_password = self._generate_temporary_password()
                result = self._create_user_with_temporary_password(
                    user_pool_id, username, user_attributes, temp_password, employee_data
                )
            else:
                return {
                    'success': False,
                    'error': f'Invalid password option: {password_option}',
                    'error_code': 'INVALID_PASSWORD_OPTION'
                }
            
            return result
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            error_message = e.response['Error']['Message']
            
            logger.error(f"Cognito error creating user: {error_code} - {error_message}")
            
            return {
                'success': False,
                'error': f'Failed to create user account: {error_message}',
                'error_code': error_code
            }
        except Exception as e:
            logger.error(f"Unexpected error creating user: {str(e)}")
            return {
                'success': False,
                'error': 'Failed to create user account',
                'error_code': 'USER_CREATION_FAILED'
            }
    
    def _create_user_with_email_invitation(self, user_pool_id: str, username: str, 
                                         user_attributes: list, employee_data: Dict) -> Dict[str, Any]:
        """Create user and send email invitation to set password"""
        
        # Create user without password - suppress Cognito's email
        response = self.cognito_client.admin_create_user(
            UserPoolId=user_pool_id,
            Username=username,
            UserAttributes=user_attributes,
            MessageAction='SUPPRESS',  # Suppress Cognito's automatic email
            DesiredDeliveryMediums=['EMAIL'],
            ForceAliasCreation=False
        )

        # Send comprehensive welcome email with login instructions
        self._send_comprehensive_welcome_email(employee_data, username)
        
        return {
            'success': True,
            'user_sub': response['User']['Username'],
            'user_status': response['User']['UserStatus'],
            'email_sent': True,
            'password_option': 'comprehensive_welcome',
            'message': 'User created successfully. Comprehensive welcome email sent.'
        }
    
    def _create_user_with_password(self, user_pool_id: str, username: str, 
                                 user_attributes: list, password: str, employee_data: Dict) -> Dict[str, Any]:
        """Create user with admin-set password"""
        
        # Create user with temporary password
        response = self.cognito_client.admin_create_user(
            UserPoolId=user_pool_id,
            Username=username,
            UserAttributes=user_attributes,
            MessageAction='SUPPRESS',  # Don't send email
            TemporaryPassword=password,
            ForceAliasCreation=False
        )
        
        # Set permanent password
        self.cognito_client.admin_set_user_password(
            UserPoolId=user_pool_id,
            Username=username,
            Password=password,
            Permanent=True
        )
        
        # Send credentials via secure method
        self._send_credentials_email(employee_data, username, password)
        
        return {
            'success': True,
            'user_sub': response['User']['Username'],
            'user_status': 'CONFIRMED',
            'password_option': 'admin_set',
            'temporary_password': password,
            'credentials_sent': True,
            'message': 'User created with admin-set password. Credentials sent securely.'
        }
    
    def _create_user_with_temporary_password(self, user_pool_id: str, username: str, 
                                           user_attributes: list, temp_password: str, 
                                           employee_data: Dict) -> Dict[str, Any]:
        """Create user with temporary password requiring change on first login"""
        
        response = self.cognito_client.admin_create_user(
            UserPoolId=user_pool_id,
            Username=username,
            UserAttributes=user_attributes,
            MessageAction='SUPPRESS',
            TemporaryPassword=temp_password,
            ForceAliasCreation=False
        )
        
        # Send temporary credentials
        self._send_temporary_credentials_email(employee_data, username, temp_password)
        
        return {
            'success': True,
            'user_sub': response['User']['Username'],
            'user_status': response['User']['UserStatus'],
            'password_option': 'temporary_password',
            'temporary_password': temp_password,
            'force_password_change': True,
            'credentials_sent': True,
            'message': 'User created with temporary password. Must change on first login.'
        }
    
    def initiate_password_reset(self, username: str) -> Dict[str, Any]:
        """Initiate password reset for existing user"""
        try:
            user_pool_id = self._get_user_pool_id()
            
            response = self.cognito_client.admin_reset_user_password(
                UserPoolId=user_pool_id,
                Username=username
            )
            
            return {
                'success': True,
                'message': 'Password reset initiated. Check email for instructions.',
                'reset_initiated': True
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"Password reset error: {error_code}")
            
            return {
                'success': False,
                'error': f'Failed to initiate password reset: {error_code}',
                'error_code': error_code
            }
    
    def resend_invitation(self, username: str) -> Dict[str, Any]:
        """Resend invitation email to user"""
        try:
            user_pool_id = self._get_user_pool_id()
            
            response = self.cognito_client.admin_create_user(
                UserPoolId=user_pool_id,
                Username=username,
                MessageAction='RESEND'
            )
            
            return {
                'success': True,
                'message': 'Invitation email resent successfully.',
                'email_sent': True
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"Resend invitation error: {error_code}")
            
            return {
                'success': False,
                'error': f'Failed to resend invitation: {error_code}',
                'error_code': error_code
            }
    
    def disable_user(self, username: str) -> Dict[str, Any]:
        """Disable user account"""
        try:
            user_pool_id = self._get_user_pool_id()
            
            self.cognito_client.admin_disable_user(
                UserPoolId=user_pool_id,
                Username=username
            )
            
            return {
                'success': True,
                'message': 'User account disabled successfully.',
                'user_disabled': True
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"Disable user error: {error_code}")
            
            return {
                'success': False,
                'error': f'Failed to disable user: {error_code}',
                'error_code': error_code
            }
    
    def enable_user(self, username: str) -> Dict[str, Any]:
        """Enable user account"""
        try:
            user_pool_id = self._get_user_pool_id()
            
            self.cognito_client.admin_enable_user(
                UserPoolId=user_pool_id,
                Username=username
            )
            
            return {
                'success': True,
                'message': 'User account enabled successfully.',
                'user_enabled': True
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"Enable user error: {error_code}")
            
            return {
                'success': False,
                'error': f'Failed to enable user: {error_code}',
                'error_code': error_code
            }
    
    def get_user_details(self, username: str) -> Dict[str, Any]:
        """Get user details from Cognito"""
        try:
            user_pool_id = self._get_user_pool_id()
            
            response = self.cognito_client.admin_get_user(
                UserPoolId=user_pool_id,
                Username=username
            )
            
            # Parse user attributes
            attributes = {}
            for attr in response.get('UserAttributes', []):
                attributes[attr['Name']] = attr['Value']
            
            return {
                'success': True,
                'user_details': {
                    'username': response['Username'],
                    'user_status': response['UserStatus'],
                    'enabled': response['Enabled'],
                    'user_create_date': response['UserCreateDate'].isoformat(),
                    'user_last_modified_date': response['UserLastModifiedDate'].isoformat(),
                    'attributes': attributes
                }
            }
            
        except ClientError as e:
            error_code = e.response['Error']['Code']
            logger.error(f"Get user error: {error_code}")
            
            return {
                'success': False,
                'error': f'Failed to get user details: {error_code}',
                'error_code': error_code
            }
    
    def _get_user_pool_id(self) -> str:
        """Get user pool ID from environment or configuration"""
        import os
        user_pool_id = os.environ.get('COGNITO_USER_POOL_ID')
        if not user_pool_id:
            raise ValueError("COGNITO_USER_POOL_ID environment variable not set")
        return user_pool_id
    
    def _get_ses_source_email(self) -> str:
        """Get SES source email from environment or use default"""
        import os
        return os.environ.get('SES_SOURCE_EMAIL', 'noreply@company.com')
    
    def _generate_temporary_password(self) -> str:
        """Generate secure temporary password"""
        import secrets
        import string
        
        # Password requirements: 8+ chars, uppercase, lowercase, number, special char
        uppercase = secrets.choice(string.ascii_uppercase)
        lowercase = secrets.choice(string.ascii_lowercase)
        digit = secrets.choice(string.digits)
        special = secrets.choice('!@#$%^&*')
        
        # Fill rest with random chars
        remaining_length = 4
        remaining = ''.join(secrets.choice(string.ascii_letters + string.digits) 
                          for _ in range(remaining_length))
        
        # Combine and shuffle
        password_chars = list(uppercase + lowercase + digit + special + remaining)
        secrets.SystemRandom().shuffle(password_chars)
        
        return ''.join(password_chars)
    
    def _send_comprehensive_welcome_email(self, employee_data: Dict[str, Any], username: str):
        """Send comprehensive welcome email with login credentials and instructions"""
        try:
            # Generate a temporary password for first login
            temp_password = self._generate_temporary_password()

            # Set the temporary password for the user
            user_pool_id = self._get_user_pool_id()
            self.cognito_client.admin_set_user_password(
                UserPoolId=user_pool_id,
                Username=username,
                Password=temp_password,
                Permanent=False  # User must change on first login
            )

            email_body = f"""
            Welcome to iNexus - Your Account is Ready!

            Dear {employee_data['first_name']} {employee_data['last_name']},

            Welcome to the iNexus team! Your employee account has been successfully created.

            ════════════════════════════════════════════════════════════════
                               ACCOUNT DETAILS
            ════════════════════════════════════════════════════════════════

            Employee ID: {employee_data['employee_id']}
            Email: {employee_data['email']}
            Department: {employee_data.get('department', 'N/A')}
            Job Title: {employee_data.get('job_title', 'N/A')}

            ════════════════════════════════════════════════════════════════
                             LOGIN CREDENTIALS
            ════════════════════════════════════════════════════════════════

            Portal URL: https://portal.inexus.io
            Username: {username}
            Temporary Password: {temp_password}

            ════════════════════════════════════════════════════════════════
                            IMPORTANT INSTRUCTIONS
            ════════════════════════════════════════════════════════════════

            1. Click the portal URL above or visit https://portal.inexus.io
            2. Use your username and temporary password to log in
            3. You will be prompted to change your password immediately
            4. Choose a strong, memorable password that meets security requirements

            SECURITY REQUIREMENTS:
            • Minimum 8 characters
            • At least one uppercase letter
            • At least one lowercase letter
            • At least one number
            • At least one special character (!@#$%^&*)

            ════════════════════════════════════════════════════════════════
                            PASSWORD RESET
            ════════════════════════════════════════════════════════════════

            If you forget your password in the future:
            1. Visit https://portal.inexus.io
            2. Click "Forgot Password?"
            3. Enter your email address
            4. Follow the instructions sent to your email

            ════════════════════════════════════════════════════════════════

            If you have any questions or need assistance, please contact:
            • HR Department: hr@company.com
            • IT Support: it@company.com

            We're excited to have you on board!

            Best regards,
            The iNexus Team
            """

            self.ses_client.send_email(
                Source=self._get_ses_source_email(),
                Destination={'ToAddresses': [employee_data['email']]},
                Message={
                    'Subject': {'Data': 'Welcome to iNexus - Your Account & Login Instructions'},
                    'Body': {'Text': {'Data': email_body}}
                }
            )

        except Exception as e:
            logger.error(f"Failed to send comprehensive welcome email: {str(e)}")
    
    def _send_credentials_email(self, employee_data: Dict[str, Any], username: str, password: str):
        """Send credentials via secure email"""
        try:
            email_body = f"""
            iNexus Account Credentials
            
            Dear {employee_data['first_name']} {employee_data['last_name']},
            
            Your iNexus account has been created with the following credentials:
            
            Username: {username}
            Password: {password}
            
            Please log in at: https://portal.inexus.io
            
            For security reasons, please change your password after first login.
            
            Best regards,
            The iNexus Team
            """
            
            self.ses_client.send_email(
                Source=self._get_ses_source_email(),
                Destination={'ToAddresses': [employee_data['email']]},
                Message={
                    'Subject': {'Data': 'iNexus Account Credentials'},
                    'Body': {'Text': {'Data': email_body}}
                }
            )
            
        except Exception as e:
            logger.error(f"Failed to send credentials email: {str(e)}")
    
    def _send_temporary_credentials_email(self, employee_data: Dict[str, Any], username: str, temp_password: str):
        """Send temporary credentials email"""
        try:
            email_body = f"""
            iNexus Temporary Account Credentials
            
            Dear {employee_data['first_name']} {employee_data['last_name']},
            
            Your iNexus account has been created with temporary credentials:
            
            Username: {username}
            Temporary Password: {temp_password}
            
            IMPORTANT: You must change your password on first login.
            
            Please log in at: https://portal.inexus.io
            
            Best regards,
            The iNexus Team
            """
            
            self.ses_client.send_email(
                Source=self._get_ses_source_email(),
                Destination={'ToAddresses': [employee_data['email']]},
                Message={
                    'Subject': {'Data': 'iNexus Temporary Credentials - Password Change Required'},
                    'Body': {'Text': {'Data': email_body}}
                }
            )
            
        except Exception as e:
            logger.error(f"Failed to send temporary credentials email: {str(e)}")