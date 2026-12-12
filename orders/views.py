from rest_framework import mixins, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.response import Response

from accounts.permissions import IsCustomer

from .models import Order
from .serializers import OrderSerializer


class OrderViewSet(mixins.CreateModelMixin,
                   mixins.ListModelMixin,
                   mixins.RetrieveModelMixin,
                   viewsets.GenericViewSet):
    """
    /api/orders/                 GET  list my orders (?status=pending to filter)
    /api/orders/                 POST place an order (customers)
    /api/orders/<id>/            GET  order details
    /api/orders/<id>/accept/     POST provider accepts  -> "accepted" (on the way)
    /api/orders/<id>/reject/     POST provider rejects  -> "rejected"
    /api/orders/<id>/arrive/     POST provider arrived  -> "on_site"
    /api/orders/<id>/complete/   POST customer/provider confirm the job is done
    /api/orders/<id>/cancel/     POST customer cancels a pending order

    Orders are never edited or deleted directly - only moved through the
    actions above, so the history stays correct.
    """
    serializer_class = OrderSerializer
    filterset_fields = ['status', 'service']
    ordering_fields = ['created_at', 'total_price']

    def get_queryset(self):
        user = self.request.user
        qs = Order.objects.select_related('customer', 'provider', 'service')
        if user.is_admin_role:
            return qs                              # admins see every order
        if user.is_provider:
            return qs.filter(provider=user)        # providers see orders sent to them
        return qs.filter(customer=user)            # customers see their own orders

    def get_permissions(self):
        if self.action == 'create':
            return [IsCustomer()]
        return super().get_permissions()

    def perform_create(self, serializer):
        serializer.save(customer=self.request.user)

    # ---------------- helpers ----------------

    def _change_status(self, order, method, *args):
        """Run a model status method and turn its errors into a 400 response."""
        try:
            method(*args)
        except ValueError as e:
            raise ValidationError({'detail': str(e)})
        return Response(self.get_serializer(order).data)

    def _only_provider(self, order):
        if order.provider != self.request.user:
            raise PermissionDenied('Only the provider of this order can do this.')

    def _only_customer(self, order):
        if order.customer != self.request.user:
            raise PermissionDenied('Only the customer who placed this order can do this.')

    # ---------------- provider actions ----------------

    @action(detail=True, methods=['post'])
    def accept(self, request, pk=None):
        order = self.get_object()
        self._only_provider(order)
        return self._change_status(order, order.accept)

    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        order = self.get_object()
        self._only_provider(order)
        return self._change_status(order, order.reject)

    @action(detail=True, methods=['post'])
    def arrive(self, request, pk=None):
        order = self.get_object()
        self._only_provider(order)
        return self._change_status(order, order.arrive)

    # ---------------- customer actions ----------------

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        order = self.get_object()
        self._only_customer(order)
        return self._change_status(order, order.cancel)

    # ---------------- both ----------------

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        order = self.get_object()
        if request.user not in (order.customer, order.provider):
            raise PermissionDenied('Only the customer or provider of this order can do this.')
        return self._change_status(order, order.confirm_completed, request.user)
