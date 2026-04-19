from rest_framework import generics, permissions
from ..models import Event
from ..serializers import EventSerializer


class EventListView(generics.ListAPIView):
    """View for listing all events of the authenticated user."""
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Return events for the current authenticated user only."""
        return Event.objects.filter(user_id=self.request.user.id)