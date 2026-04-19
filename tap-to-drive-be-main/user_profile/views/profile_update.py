from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from rest_framework import status
from ..serializers import ProfileFullSerializer

class ProfileUpdateView(APIView):
    """View for updating the current user's profile"""
    permission_classes = [IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser, JSONParser]
    
    def put(self, request):
        """Update the entire profile"""
        return self._update_profile(request)
    
    def patch(self, request):
        """Partially update the profile"""
        return self._update_profile(request)
    
    def _update_profile(self, request):
        """Process the profile update"""
        # Handle both multipart form data and JSON
        if request.content_type.startswith('multipart/form-data'):
            data = {
                'user': {k: v for k, v in request.data.items() 
                        if k in ['first_name', 'last_name', 'name']},
                'profile': {k: v for k, v in request.data.items() 
                           if k in ['phone_number', 'country', 'language', 'is_terms_accepted']}
            }
            
            # Handle photo separately
            if 'photo' in request.FILES:
                data['profile']['photo'] = request.FILES['photo']
        else:
            # JSON data
            data = {
                'user': {k: v for k, v in request.data.items() 
                        if k in ['first_name', 'last_name', 'name']},
                'profile': {k: v for k, v in request.data.items() 
                           if k in ['phone_number', 'country', 'language', 'is_terms_accepted']}
            }
        
        serializer = ProfileFullSerializer(request.user, data=data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        
        return Response(serializer.data)