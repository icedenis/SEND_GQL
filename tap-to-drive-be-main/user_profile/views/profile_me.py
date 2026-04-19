# user_profile/views/profile_me.py
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from ..serializers import ProfileFullSerializer

class ProfileMeView(APIView):
    """View for retrieving the current user's profile"""
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        """Get the current user's profile"""
        serializer = ProfileFullSerializer(request.user)
        return Response(serializer.data)