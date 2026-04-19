# vehicles/admin.py
from django.contrib import admin

# Register your models here.
from .models import Vehicle  # Changed from Car

admin.site.register(Vehicle)  # Changed from Car