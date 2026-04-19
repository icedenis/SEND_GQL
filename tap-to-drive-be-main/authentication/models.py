# authentication/models.py
import uuid
from datetime import datetime, timedelta
from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.utils import timezone
from core.models import User 


def profile_image_path(instance, filename):
    # File will be uploaded to MEDIA_ROOT/uploads/{user_id}/profile/<filename>
    return f"uploads/{instance.user.id}/profile/{filename}"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone_number = models.CharField(max_length=30, blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    language = models.CharField(max_length=50, blank=True, null=True)
    registration_completed = models.BooleanField(default=False)
    is_terms_accepted = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    photo_url = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        db_table = 'user_profiles'  # Explicitly set the table name


class RefreshToken(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='refresh_tokens')
    token = models.CharField(max_length=255, unique=True)
    device_id = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'refresh_tokens'

    def is_valid(self):
        return self.is_active and self.expires_at > timezone.now()


class EmailVerification(models.Model):
    id = models.BigAutoField(primary_key=True)
    token = models.CharField(max_length=36, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    expires_at = models.DateTimeField()
    used = models.BooleanField(default=False)
    code = models.CharField(max_length=6, blank=True, null=True)  # For 4-6 digit verification codes

    class Meta:
        db_table = 'email_verifications'