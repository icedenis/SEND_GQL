# events/views/event_viewset.py
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
import logging
from ..models import Event
from ..serializers import EventSerializer

logger = logging.getLogger(__name__)

class EventViewSet(viewsets.ModelViewSet):
    """
    API endpoint that allows events to be viewed and edited.
    
    Provides the following endpoints:
    * GET /api/events/ - List all events
    * POST /api/events/ - Create a new event
    * GET /api/events/{id}/ - Get a specific event
    * PUT /api/events/{id}/ - Update an event
    * DELETE /api/events/{id}/ - Delete an event
    * GET /api/events/upcoming/ - List upcoming events for the next 30 days
    """
    serializer_class = EventSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        """Return only events belonging to the current user"""
        # Check if this is a schema generation request (Swagger/OpenAPI)
        if getattr(self, 'swagger_fake_view', False):
            return Event.objects.none()  # Return empty queryset for schema generation
        
        # Regular API request - filter by user_id
        return Event.objects.filter(user_id=self.request.user.id)
    
    def perform_create(self, serializer):
        """Save the event with the current user as owner"""
        # Check if this is a schema generation request
        if getattr(self, 'swagger_fake_view', False):
            return  # Skip processing for schema generation
            
        logger.debug(f"Request data: {self.request.data}")
        logger.debug(f"Serializer validated data: {serializer.validated_data}")
        logger.debug(f"Current user: {self.request.user}")
        try:
            serializer.save(user_id=self.request.user.id)
        except Exception as e:
            logger.error(f"Error creating event: {str(e)}")
            raise
    
    @action(detail=False, methods=['get'])
    def upcoming(self, request):
        """Return events scheduled for the next 30 days"""
        # Check if this is a schema generation request
        if getattr(self, 'swagger_fake_view', False):
            return Response([])  # Return empty response for schema generation
        
        today = timezone.now()
        thirty_days_later = today + timedelta(days=30)
        
        upcoming_events = self.get_queryset().filter(
            start_date__gte=today,
            start_date__lte=thirty_days_later
        ).order_by('start_date')
        
        serializer = self.get_serializer(upcoming_events, many=True)
        return Response(serializer.data)