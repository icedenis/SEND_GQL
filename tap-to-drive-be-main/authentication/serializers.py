# authentication/serializers.py
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.hashers import make_password
from django.utils import timezone
from .models import User, UserProfile, EmailVerification, RefreshToken


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ['phone_number', 'country', 'language', 'registration_completed', 'photo_url']
        read_only_fields = ['photo_url']  # Make photo_url read-only


class UserSerializer(serializers.ModelSerializer):
    profile = UserProfileSerializer(read_only=True)
    first_name = serializers.SerializerMethodField()
    last_name = serializers.SerializerMethodField()
    
    class Meta:
        model = User
        fields = ['id', 'email', 'first_name', 'last_name', 'name', 'created_at', 'is_email_verified', 'is_terms_accepted', 'profile']
    
    def get_first_name(self, obj):
        return obj.first_name
        
    def get_last_name(self, obj):
        return obj.last_name


class RegisterSerializer(serializers.Serializer):
    # User information
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=6)  # Only minimum length validation
    first_name = serializers.CharField(max_length=100, required=False)
    last_name = serializers.CharField(max_length=100, required=False, allow_blank=True)
    is_terms_accepted = serializers.BooleanField(default=True)
    username = serializers.EmailField(required=False)
    
    # Profile information
    country = serializers.CharField(max_length=100, required=False)
    language = serializers.CharField(max_length=50, required=False)
    phone_number = serializers.CharField(max_length=30, required=False, allow_blank=True)
    
    def validate_email(self, value):
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("Email already exists")
        return value
    
    def validate_password(self, value):
        if len(value) < 6:
            raise serializers.ValidationError("Password must be at least 6 characters long")
        return value
    
    def create(self, validated_data):
        # Extract profile data
        profile_data = {
            'country': validated_data.pop('country', None),
            'language': validated_data.pop('language', None),
            'phone_number': validated_data.pop('phone_number', None),
            'registration_completed': True,
            'is_terms_accepted': validated_data.get('is_terms_accepted', True)
        }
        
        # Create user with combined name field
        first_name = validated_data.pop('first_name', '')
        last_name = validated_data.pop('last_name', '')
        #name = f"{first_name} {last_name}".strip()
        username = validated_data.pop('username', validated_data['email'])
        
        user = User.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            username=username,
            first_name=first_name,  # These will be combined into name field
            last_name=last_name,
            is_terms_accepted=validated_data.get('is_terms_accepted', True)
        )
        
        # Create user profile
        UserProfile.objects.create(user=user, **profile_data)
        
        return user


class LoginSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)
    device_id = serializers.CharField(max_length=100)


class RefreshTokenSerializer(serializers.ModelSerializer):
    class Meta:
        model = RefreshToken
        fields = ['id', 'token', 'device_id', 'created_at', 'expires_at', 'is_active']
        read_only_fields = ['id', 'token', 'created_at', 'expires_at']

    def validate_device_id(self, value):
        if not value:
            raise serializers.ValidationError("Device ID is required")
        return value

    def to_representation(self, instance):
        data = super().to_representation(instance)
        data['is_valid'] = instance.is_valid()
        return data