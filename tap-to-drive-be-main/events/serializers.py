from rest_framework import serializers
from .models import Event


class EventSerializer(serializers.ModelSerializer):
    """Serializer for Event model."""
    
    class Meta:
        model = Event
        fields = [
            'id', 
            'title', 
            'description', 
            'start_date', 
            'end_date', 
            'location', 
            'user_id',
            'is_public',
            'reminder_minutes',
            'color',
            'created_at', 
            'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at','user_id']
    
    def create(self, validated_data):
        """Create and return a new event."""
        # Get the authenticated user's ID from the request
        user_id = self.context['request'].user.id
        validated_data['user_id'] = user_id
        return Event.objects.create(**validated_data)