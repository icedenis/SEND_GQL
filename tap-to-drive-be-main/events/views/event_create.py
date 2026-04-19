from rest_framework import generics, permissions
from rest_framework.response import Response
from ..models import Event
from ..serializers import EventSerializer


class EventCreateView(generics.CreateAPIView):
    """View for creating a new event."""
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def perform_create(self, serializer):
        """Create a new event."""
        serializer.save(user_id=self.request.user.id)