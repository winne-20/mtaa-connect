from rest_framework.permissions import BasePermission


class IsCustomer(BasePermission):
    message = 'Only customers can do this.'

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_customer


class IsProvider(BasePermission):
    message = 'Only service providers can do this.'

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_provider


class IsAdminRole(BasePermission):
    message = 'Only admins can do this.'

    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_admin_role
