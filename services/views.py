from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from accounts.permissions import IsProvider

from .filters import ServiceFilter
from .models import Category, Service
from .permissions import IsAdminOrReadOnly, ServicePermission
from .serializers import CategorySerializer, ServiceSerializer


class CategoryViewSet(viewsets.ModelViewSet):
    """/api/categories/  - anyone can list, admins manage."""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [IsAdminOrReadOnly]
    pagination_class = None  # categories are a short list, return them all
    search_fields = ['name']


class ServiceViewSet(viewsets.ModelViewSet):
    """
    /api/services/
      GET    list + search + filter (anyone)
      POST   create (providers)
      GET    /api/services/<id>/
      PATCH  /api/services/<id>/  (owner or admin)
      DELETE /api/services/<id>/  (owner or admin)
      GET    /api/services/mine/  (provider's own services)

    Search:   ?search=laundry          (title, description, category, location)
    Filter:   see services/filters.py
    Ordering: ?ordering=price  or  ?ordering=-created_at
    """
    serializer_class = ServiceSerializer
    permission_classes = [ServicePermission]
    filterset_class = ServiceFilter
    search_fields = ['title', 'description', 'category__name', 'location']
    ordering_fields = ['price', 'created_at', 'title']

    def get_queryset(self):
        qs = Service.objects.select_related('provider', 'category')
        user = self.request.user
        # Customers and visitors only see services that are currently available.
        # Providers and admins see everything (so providers can re-enable theirs).
        if self.action == 'list' and not (user.is_authenticated and (user.is_provider or user.is_admin_role)):
            qs = qs.filter(is_available=True)
        return qs

    def perform_create(self, serializer):
        if not self.request.user.is_provider:
            raise PermissionDenied('Only service providers can create services.')
        serializer.save(provider=self.request.user)

    @action(detail=False, methods=['get'], permission_classes=[IsProvider])
    def mine(self, request):
        qs = self.filter_queryset(Service.objects.filter(provider=request.user))
        page = self.paginate_queryset(qs)
        serializer = self.get_serializer(page, many=True)
        return self.get_paginated_response(serializer.data)
