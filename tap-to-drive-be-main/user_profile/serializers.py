import os
from django.conf import settings
from rest_framework import serializers
from authentication.models import UserProfile
from core.models import User

class ProfileDetailSerializer(serializers.ModelSerializer):
    """Serializer for UserProfile model in the profile app"""
    photo = serializers.ImageField(write_only=True, required=False)
    class Meta:
        model = UserProfile
        fields = ['phone_number', 'country', 'language', 'is_terms_accepted', 
                 'registration_completed', 'photo_url', 'photo']  # Added photo_url and photo
        read_only_fields = ['registration_completed', 'photo_url']  # photo_url is read-only
        ref_name = "ProfileDetailSerializer"  # Add this explicit ref_name

    def update(self, instance, validated_data):
        print('DEBUG: validated_data:', validated_data)
        # Handle photo upload if present
        photo = validated_data.pop('photo', None)
        print('DEBUG: photo:', photo)
        
        # Update other fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        
        # Process and save photo if provided
        if photo:
            # Get the filename
            filename = os.path.basename(photo.name)
            # Create directory path - store by user ID
            directory = os.path.join('uploads', 'user_profile', str(instance.user.id))
            full_path = os.path.join(settings.MEDIA_ROOT, directory)
            
            # Ensure directory exists
            os.makedirs(full_path, exist_ok=True)
            
            # Delete old photo if exists
            if instance.photo_url:
                old_photo_path = os.path.join(settings.MEDIA_ROOT, 
                                             instance.photo_url.replace(settings.MEDIA_URL, ''))
                if os.path.exists(old_photo_path):
                    os.remove(old_photo_path)
            
            # Save the file
            with open(os.path.join(full_path, filename), 'wb+') as destination:
                for chunk in photo.chunks():
                    destination.write(chunk)
            
            # Set the photo_url
            instance.photo_url = f"{settings.MEDIA_URL}{directory}/{filename}".replace("\\", "/")
        
        print('DEBUG: instance.photo_url before save:', instance.photo_url)
        instance.save()
        print('DEBUG: instance.photo_url after save:', instance.photo_url)
        return instance


class UserBasicInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'name', 'email']
        read_only_fields = ['email']  # Email shouldn't be changeable through profile
        ref_name = "UserBasicInfoSerializer"  # Add explicit ref_name

    def validate(self, attrs):
        # If first_name or last_name is provided, update the name field
        first_name = attrs.get('first_name')
        last_name = attrs.get('last_name')
        if first_name is not None or last_name is not None:
            # Get existing values if not provided
            if first_name is None:
                first_name = self.instance.first_name
            if last_name is None:
                last_name = self.instance.last_name
            # Update the name field
            attrs['name'] = f"{first_name} {last_name}".strip()
        return attrs

    def update(self, instance, validated_data):
        print('DEBUG: UserBasicInfoSerializer.update validated_data:', validated_data)
        return super().update(instance, validated_data)

class ProfileFullSerializer(serializers.Serializer):
    """Combined serializer for full profile update/retrieval"""
    user = UserBasicInfoSerializer()
    profile = ProfileDetailSerializer()  # Use new name here
    
    class Meta:
        ref_name = "ProfileFullSerializer"  # Add explicit ref_name
    
    def to_representation(self, instance):
        # instance here is the User object
        return {
            'user': UserBasicInfoSerializer(instance).data,
            'profile': ProfileDetailSerializer(instance.profile).data  # Use new name here
        }
    
    def update(self, instance, validated_data):
        user_data = validated_data.get('user', {})
        profile_data = validated_data.get('profile', {})
        print('DEBUG: user_data:', user_data)
        print('DEBUG: profile_data:', profile_data)
        # Update User fields
        user_serializer = UserBasicInfoSerializer(instance, data=user_data, partial=True)
        user_serializer.is_valid(raise_exception=True)
        user_serializer.save()
        
        # Update Profile fields
        profile_serializer = ProfileDetailSerializer(instance.profile, data=profile_data, partial=True)  # Use new name here
        profile_serializer.is_valid(raise_exception=True)
        profile_serializer.save()
        
        return instance
    
class AccountDeleteSerializer(serializers.Serializer):
    password = serializers.CharField(write_only=True, required=True)
    
    class Meta:
        ref_name = "AccountDeleteSerializer"