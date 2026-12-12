from rest_framework import serializers

from .models import Category, Service


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description']


class ServiceSerializer(serializers.ModelSerializer):
    # Extra read-only fields so the frontend doesn't need extra requests
    provider_name = serializers.CharField(source='provider.username', read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    # Explicit default: with form data, a missing checkbox would otherwise count as False
    is_available = serializers.BooleanField(default=True)

    class Meta:
        model = Service
        fields = [
            'id', 'provider', 'provider_name', 'category', 'category_name',
            'title', 'description', 'price', 'location', 'is_available',
            'created_at', 'updated_at',
        ]
        # The provider is always the logged-in user, never sent by the client
        read_only_fields = ['provider', 'created_at', 'updated_at']

    def validate_price(self, value):
        if value <= 0:
            raise serializers.ValidationError('Price must be greater than 0.')
        return value
