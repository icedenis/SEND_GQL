from rest_framework import generics, permissions
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta
from ..models import Event
from ..serializers import EventSerializer


class EventUpcomingView(generics.ListAPIView):
    """View for listing upcoming events for the next 30 days."""
    serializer_class = EventSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Return upcoming events for the next 30 days."""
        user_id = self.request.user.id
        today = timezone.now()
        thirty_days_later = today + timedelta(days=30)
        
        return Event.objects.filter(
            user_id=user_id,
            start_date__gte=today,
            start_date__lte=thirty_days_later
        ).order_by('start_date')