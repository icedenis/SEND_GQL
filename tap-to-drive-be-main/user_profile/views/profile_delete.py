import os
import shutil
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status
from ..serializers import AccountDeleteSerializer

class ProfileDeleteView(APIView):
    """View for deleting a user's account"""
    permission_classes = [IsAuthenticated]
    
    def delete(self, request):
        """Delete the user's account"""
        user = request.user
        
        # Validate password
        serializer = AccountDeleteSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        password = serializer.validated_data['password']
        if not user.check_password(password):
            return Response(
                {"error": "Password confirmation is incorrect"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Additional security check: Make sure this isn't an admin
        if user.is_staff or user.is_superuser:
            return Response(
                {"error": "Admin accounts cannot be deleted through this endpoint"},
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Get any profile photos to delete
        try:
            if user.profile.photo_url:
                file_path = os.path.join(settings.MEDIA_ROOT, user.profile.photo_url.replace(settings.MEDIA_URL, ''))
                if os.path.exists(file_path):
                    os.remove(file_path)
            
            # Delete the entire profile directory
            profile_dir = os.path.join(settings.MEDIA_ROOT, 'uploads', 'profiles', str(user.id))
            if os.path.exists(profile_dir):
                shutil.rmtree(profile_dir)

            # Delete all user uploads (vehicles, documents, etc.)
            user_upload_dir = os.path.join(settings.MEDIA_ROOT, 'uploads', str(user.id))
            if os.path.exists(user_upload_dir):
                shutil.rmtree(user_upload_dir)
        except Exception as e:
            # Log the error but continue with account deletion
            print(f"Error deleting user files: {str(e)}")
        
        # Delete the user (this will cascade delete related objects like profile)
        email = user.email  # Save for the response
        user.delete()
        
        return Response({
            "message": f"Account with email {email} has been permanently deleted",
            "status": "account_deleted"
        }, status=status.HTTP_200_OK)