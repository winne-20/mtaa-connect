from rest_framework import serializers

from services.models import Service

from .models import Order


class OrderSerializer(serializers.ModelSerializer):
    customer_name = serializers.CharField(source='customer.username', read_only=True)
    customer_phone = serializers.CharField(source='customer.phone', read_only=True)
    provider_name = serializers.CharField(source='provider.username', read_only=True)
    provider_phone = serializers.CharField(source='provider.phone', read_only=True)
    service_title = serializers.CharField(source='service.title', read_only=True)
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'service', 'service_title',
            'customer', 'customer_name', 'customer_phone',
            'provider', 'provider_name', 'provider_phone',
            'quantity', 'unit_price', 'total_price', 'address', 'notes',
            'status', 'status_display', 'customer_confirmed', 'provider_confirmed',
            'created_at', 'accepted_at', 'arrived_at', 'completed_at',
        ]
        # The customer only chooses: service, quantity, address, notes.
        # Everything else is set by the server.
        read_only_fields = [
            'customer', 'provider', 'unit_price', 'total_price', 'status',
            'customer_confirmed', 'provider_confirmed',
            'created_at', 'accepted_at', 'arrived_at', 'completed_at',
        ]

    def validate_service(self, service: Service):
        if not service.is_available:
            raise serializers.ValidationError('This service is not available right now.')
        return service

    def create(self, validated_data):
        service = validated_data['service']
        quantity = validated_data.get('quantity', 1)
        validated_data['provider'] = service.provider
        validated_data['unit_price'] = service.price
        validated_data['total_price'] = service.price * quantity
        return super().create(validated_data)
