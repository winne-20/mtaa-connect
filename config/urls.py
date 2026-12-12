from django.contrib import admin
from django.urls import include, path
from rest_framework.permissions import AllowAny
from rest_framework.routers import APIRootView, DefaultRouter

from accounts.views import LoginView, LogoutView, MeView, RegisterView, UserAdminViewSet
from config import views
from orders.views import OrderViewSet
from services.views import CategoryViewSet, ServiceViewSet


class PublicAPIRootView(APIRootView):
    """The /api/ page is just a list of links, so anyone can see it."""
    permission_classes = [AllowAny]


class PublicRootRouter(DefaultRouter):
    APIRootView = PublicAPIRootView


router = PublicRootRouter()
router.register('users', UserAdminViewSet, basename='user')
router.register('categories', CategoryViewSet, basename='category')
router.register('services', ServiceViewSet, basename='service')
router.register('orders', OrderViewSet, basename='order')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('',views.home,name='home'),
    path('about/',views.about,name='about'),
    path('register/',views.register,name='register-home'),
    path('login/',views.login,name='login-home'),
    path('explore/',views.explore,name='explore'),
    path('api/auth/register/', RegisterView.as_view(), name='register'),
    path('api/auth/login/', LoginView.as_view(), name='login'),
    path('api/auth/logout/', LogoutView.as_view(), name='logout'),
    path('api/auth/me/', MeView.as_view(), name='me'),
    path('api/', include(router.urls)),
    # Adds a "Log in" link to the browsable API at /api/
    path('api-auth/', include('rest_framework.urls')),

]
