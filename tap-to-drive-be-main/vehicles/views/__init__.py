# vehicles/views.py
from .vehicle_list import VehicleListView       # Changed from CarListView
from .vehicle_retrieve import VehicleRetrieveView # Changed from CarRetrieveView
from .vehicle_create import VehicleCreateView    # Changed from CarCreateView
from .vehicle_update import VehicleUpdateView    # Changed from CarUpdateView
from .vehicle_delete import VehicleDeleteView    # Changed from CarDeleteView
from .vehicle_viewset import VehicleViewSet     # Changed from CarViewSet

__all__ = [
    'VehicleListView',       # Changed from CarListView
    'VehicleRetrieveView',   # Changed from CarRetrieveView
    'VehicleCreateView',     # Changed from CarCreateView
    'VehicleUpdateView',     # Changed from CarUpdateView
    'VehicleDeleteView',     # Changed from CarDeleteView
    'VehicleViewSet'         # Changed from CarViewSet
]