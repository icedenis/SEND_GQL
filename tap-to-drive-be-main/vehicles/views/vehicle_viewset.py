from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from ..models import Vehicle
from ..serializers import VehicleSerializer
import logging

logger = logging.getLogger(__name__)

class VehicleViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows vehicles to be viewed and edited.
    """
    serializer_class = VehicleSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Return only vehicles belonging to the current user"""
        # Check if this is a schema generation request (Swagger/OpenAPI)
        if getattr(self, 'swagger_fake_view', False):
            return Vehicle.objects.none()  # Return empty queryset for schema generation
        
        # Regular API request - filter by user with select_related to avoid N+1 queries
        return Vehicle.objects.filter(user=self.request.user).select_related('user')
    
    def perform_create(self, serializer):
        """Save the vehicle with the current user as owner"""
        # Check if this is a schema generation request
        if getattr(self, 'swagger_fake_view', False):
            return  # Skip processing for schema generation
            
        logger.error(f"Request data: {self.request.data}")
        logger.error(f"Serializer validated data: {serializer.validated_data}")
        logger.error(f"Current user: {self.request.user}")
        try:
            serializer.save(user=self.request.user)
        except Exception as e:
            logger.error(f"Error creating vehicle: {str(e)}")
            raise