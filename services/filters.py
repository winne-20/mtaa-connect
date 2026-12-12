import django_filters

from .models import Service


class ServiceFilter(django_filters.FilterSet):
    """
    Lets the frontend filter services, e.g.
      /api/services/?category=2&min_price=100&max_price=500&location=westlands
    """
    min_price = django_filters.NumberFilter(field_name='price', lookup_expr='gte')
    max_price = django_filters.NumberFilter(field_name='price', lookup_expr='lte')
    location = django_filters.CharFilter(field_name='location', lookup_expr='icontains')
    category_name = django_filters.CharFilter(field_name='category__name', lookup_expr='iexact')

    class Meta:
        model = Service
        fields = ['category', 'provider', 'is_available']
