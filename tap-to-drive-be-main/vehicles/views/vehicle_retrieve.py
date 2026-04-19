# vehicles/vehicle_retrieve.py
from rest_framework.generics import RetrieveAPIView
from rest_framework.permissions import IsAuthenticated
from ..models import Vehicle  # Changed from Car
from ..serializers import VehicleSerializer  # Changed from CarSerializer

class VehicleRetrieveView(RetrieveAPIView):  # Changed from CarRetrieveView
   """View for retrieving a specific vehicle"""  # Updated comment
   serializer_class = VehicleSerializer  # Changed from CarSerializer
   permission_classes = [IsAuthenticated]
   
   def get_queryset(self):
       """Return only vehicles belonging to the current user"""  # Updated comment
       return Vehicle.objects.filter(user=self.request.user)  # Changed from Car to Vehicle