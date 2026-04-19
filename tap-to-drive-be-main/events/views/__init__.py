# events/views/__init__.py
from .event_list import EventListView
from .event_retrieve import EventRetrieveView
from .event_create import EventCreateView
from .event_update import EventUpdateView
from .event_delete import EventDeleteView
from .event_upcoming import EventUpcomingView
from .event_viewset import EventViewSet

__all__ = [
    'EventListView',
    'EventRetrieveView',
    'EventCreateView',
    'EventUpdateView',
    'EventDeleteView',
    'EventUpcomingView',
    'EventViewSet'
]
