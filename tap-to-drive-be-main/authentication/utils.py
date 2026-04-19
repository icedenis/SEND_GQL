# Import services to make them easily accessible
from .services.auth_service import AuthService
from .services.email_service import EmailService
from .services.user_service import UserService

# Forward the email sending function for backward compatibility
def send_verification_email(user, verification_token):
    """
    Send email verification link to user
    (Wrapper around EmailService for backward compatibility)
    """
    return EmailService.send_verification_email(user, verification_token)