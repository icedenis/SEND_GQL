# vehicles/vehicle_update.py
from rest_framework.generics import UpdateAPIView
from rest_framework.permissions import IsAuthenticated
from ..models import Vehicle  # Changed from Car
from ..serializers import VehicleSerializer  # Changed from CarSerializer

class VehicleUpdateView(UpdateAPIView):  # Changed from CarUpdateView
   """View for updating an existing vehicle"""  # Updated comment
   serializer_class = VehicleSerializer  # Changed from CarSerializer
   permission_classes = [IsAuthenticated]
   
   def get_queryset(self):
       """Return only vehicles belonging to the current user"""  # Updated comment
       return Vehicle.objects.filter(user=self.request.user)  # Changed from Car to Vehicle