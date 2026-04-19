from rest_framework import serializers
from .models import Vehicle

class VehicleSerializer(serializers.ModelSerializer):
    """
    Serializer for Vehicle model
    """
    class Meta:
        model = Vehicle
        fields = [
            'id', 'make', 'model', 'year', 'registration_number', 
            'vin', 'image_url', 'user', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']

class VehicleCreateSerializer(serializers.ModelSerializer):
    """
    Serializer for creating vehicles
    """
    class Meta:
        model = Vehicle
        fields = [
            'make', 'model', 'year', 'registration_number', 'vin'
        ]
    
    def validate_registration_number(self, value):
        """
        Validate that registration number is unique
        """
        if Vehicle.objects.filter(registration_number=value).exists():
            raise serializers.ValidationError("Vehicle with this registration number already exists.")
        return value
    
    def validate_year(self, value):
        """
        Validate year is reasonable
        """
        if value < 1900 or value > 2030:
            raise serializers.ValidationError("Year must be between 1900 and 2030.")
        return value