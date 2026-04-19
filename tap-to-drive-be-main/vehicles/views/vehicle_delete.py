# vehicles/vehicle_delete.py
from rest_framework.generics import DestroyAPIView
from rest_framework.permissions import IsAuthenticated
from ..models import Vehicle  # Changed from Car
from ..serializers import VehicleSerializer  # Changed from CarSerializer

class VehicleDeleteView(DestroyAPIView):  # Changed from CarDeleteView
    """View for deleting a vehicle"""  # Updated comment
    serializer_class = VehicleSerializer  # Changed from CarSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Return only vehicles belonging to the current user"""  # Updated comment
        return Vehicle.objects.filter(user=self.request.user)  # Changed from Car to Vehicle