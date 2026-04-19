# vehicles/vehicle_create.py
from rest_framework.generics import CreateAPIView
from rest_framework.permissions import IsAuthenticated
from ..models import Vehicle  # Changed from Car
from ..serializers import VehicleSerializer  # Changed from CarSerializer

class VehicleCreateView(CreateAPIView):  # Changed from CarCreateView
    """View for creating a new vehicle"""  # Updated comment
    serializer_class = VehicleSerializer  # Changed from CarSerializer
    permission_classes = [IsAuthenticated]
    
    def perform_create(self, serializer):
        """Save the vehicle with the current user as owner"""  # Updated comment
        serializer.save(user=self.request.user)