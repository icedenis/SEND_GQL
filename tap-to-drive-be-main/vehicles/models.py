# vehicles/models.py
from django.db import models
from core.models import User  # Updated to import from core instead of authentication
import os
from django.conf import settings

def vehicle_image_path(instance, filename):
   # File will be uploaded to MEDIA_ROOT/uploads/{user_id}/vehicles/<filename>
   return os.path.join('uploads', str(instance.user.id), 'vehicles', filename)

class Vehicle(models.Model):  # Changed from Car
   make = models.CharField(max_length=100)
   model = models.CharField(max_length=100)
   year = models.PositiveIntegerField()
   registration_number = models.CharField(max_length=20, unique=True)
   vin = models.CharField(max_length=20, blank=True, null=True)
   image_url = models.CharField(max_length=255, blank=True, null=True)
   user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='vehicles')
   created_at = models.DateTimeField(auto_now_add=True)
   updated_at = models.DateTimeField(auto_now=True)

   class Meta:
       db_table = 'vehicles'  # This tells Django to use the existing table name

   def __str__(self):
       return f"{self.make} {self.model} ({self.registration_number})"

   def save_image(self, image_file):
       """Save image to media directory and update image_url"""
       if image_file:
           # Create directory if it doesn't exist
           upload_dir = os.path.join('media', 'uploads', 'vehicles', str(self.registration_number))  # Changed 'cars' to 'vehicles'
           os.makedirs(upload_dir, exist_ok=True)

           # Save file
           filename = os.path.join(upload_dir, image_file.name)
           with open(filename, 'wb+') as destination:
               for chunk in image_file.chunks():
                   destination.write(chunk)

           # Update image_url to relative path
           relative_path = os.path.join('uploads', 'vehicles', str(self.registration_number), image_file.name)  # Changed 'cars' to 'vehicles'
           self.image_url = f"/media/{relative_path}"
           self.save()