import os
from django.conf import settings
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework import status

class ProfileDeletePhotoView(APIView):
    """View for deleting a user's profile photo"""
    permission_classes = [IsAuthenticated]
    
    def delete(self, request):
        """Delete the user's profile photo"""
        profile = request.user.profile
        
        if profile.photo_url:
            # Get the file path from the photo_url
            file_path = os.path.join(settings.MEDIA_ROOT, profile.photo_url.replace(settings.MEDIA_URL, ''))
            
            # Delete the file if it exists
            if os.path.exists(file_path):
                os.remove(file_path)
            
            # Clear the photo_url
            profile.photo_url = None
            profile.save(update_fields=['photo_url'])
            
            return Response({"message": "Profile photo deleted successfully"}, status=status.HTTP_200_OK)
        else:
            return Response({"message": "No profile photo to delete"}, status=status.HTTP_404_NOT_FOUND)