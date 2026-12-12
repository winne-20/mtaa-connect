from rest_framework.permissions import SAFE_METHODS, BasePermission


class ServicePermission(BasePermission):
    """
    - Anyone can browse services (GET).
    - Only providers can create a service.
    - Only the provider who owns a service (or an admin) can edit/delete it.
    """

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        user = request.user
        return user.is_authenticated and (user.is_provider or user.is_admin_role)

    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_admin_role or obj.provider == request.user


class IsAdminOrReadOnly(BasePermission):
    """Anyone can read; only admins can change (used for categories)."""

    def has_permission(self, request, view):
        if request.method in SAFE_METHODS:
            return True
        return request.user.is_authenticated and request.user.is_admin_role
