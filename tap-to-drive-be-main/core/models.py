# core/models.py
from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    email = models.CharField(max_length=255, unique=True)
    hashed_password = models.CharField(max_length=128, null=True)
    name = models.CharField(max_length=100)
    first_name = models.CharField(max_length=100,null=True, blank=True)
    last_name = models.CharField(max_length=100,null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_staff = models.BooleanField(default=False)
    is_superuser = models.BooleanField(default=False)
    last_login = models.DateTimeField(null=True, blank=True)
    google_id = models.CharField(max_length=255, blank=True, null=True, unique=True)
    is_google = models.BooleanField(default=False)
    
    # Virtual properties - not in the database schema
    _is_email_verified = False
    _is_terms_accepted = False

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    @property
    def is_active(self):
        return True
        
    @property
    def date_joined(self):
     """Map Django's expected date_joined field to our created_at field"""
     return self.created_at

    @property
    def is_email_verified(self):
        # We need to avoid circular imports, so import inside the method
        from authentication.models import EmailVerification
        return EmailVerification.objects.filter(user=self, used=True).exists()
            
    @property
    def is_terms_accepted(self):
        return hasattr(self, 'profile') and self.profile.is_terms_accepted
            
    @is_terms_accepted.setter
    def is_terms_accepted(self, value):
        self._is_terms_accepted = value

    def set_password(self, raw_password):
        self.hashed_password = make_password(raw_password)

    def check_password(self, raw_password):
        return check_password(raw_password, self.hashed_password)
    
    

    @classmethod
    def create_user(cls, email, password, username, first_name, last_name=None, is_terms_accepted=False):
        user = cls(
            email=email,
            username=username,
            first_name=first_name,
            last_name=last_name or '',
            name=f"{first_name} {last_name or ''}".strip()
        )
        user.set_password(password)
        user.save()
        
        # Set these virtual properties for the instance, even though they're not stored
        user._is_terms_accepted = is_terms_accepted
        
        return user

    class Meta:
        app_label = 'core'  # Add this line to explicitly set the app label
        db_table = 'users'