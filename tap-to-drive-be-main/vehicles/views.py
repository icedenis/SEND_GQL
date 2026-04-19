from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.shortcuts import get_object_or_404
from .models import Vehicle
from .serializers import VehicleSerializer, VehicleCreateSerializer
from django.db.models import Q

class VehicleViewSet(viewsets.ModelViewSet):
    """
    ViewSet for managing vehicles with REST API endpoints
    """
    serializer_class = VehicleSerializer
    permission_classes = [IsAuthenticated]
    queryset = Vehicle.objects.none()  # Placeholder queryset for router registration
    
    def get_queryset(self):
        """
        Return vehicles for the authenticated user
        Optimized query to avoid N+1 problems
        Includes user and user profile in single query using select_related
        """
        if not self.request.user.is_authenticated:
            return Vehicle.objects.none()
        # Optimize: Include user and profile in single query to avoid N+1
        return Vehicle.objects.filter(user=self.request.user).select_related('user', 'user__profile')
    
    def get_serializer_class(self):
        """
        Return appropriate serializer class based on action
        """
        if self.action == 'create':
            return VehicleCreateSerializer
        return VehicleSerializer
    
    def perform_create(self, serializer):
        """
        Set the user to the authenticated user when creating a vehicle
        """
        serializer.save(user=self.request.user)
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """
        Search vehicles by make, model, or registration number
        """
        query = request.query_params.get('q', '')
        if query:
            vehicles = self.get_queryset().filter(
                Q(make__icontains=query) |
                Q(model__icontains=query) |
                Q(registration_number__icontains=query)
            )
        else:
            vehicles = self.get_queryset()
        
        serializer = self.get_serializer(vehicles, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def upload_image(self, request, pk=None):
        """
        Upload image for a specific vehicle
        """
        vehicle = self.get_object()
        if 'image' in request.FILES:
            vehicle.save_image(request.FILES['image'])
            return Response({'status': 'Image uploaded successfully'})
        return Response({'error': 'No image provided'}, status=status.HTTP_400_BAD_REQUEST)