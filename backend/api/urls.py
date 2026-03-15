from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (UserViewSet, LocationViewSet, CompanyOwnerViewSet, 
    AdminViewSet, ManagerViewSet)

router = DefaultRouter()
router.register(r'users', UserViewSet, basename='user')
router.register(r'locations', LocationViewSet, basename='location')
router.register(r'companyowners', CompanyOwnerViewSet, basename='companyowner')
router.register(r'admins', AdminViewSet, basename='admin')
router.register(r'managers', ManagerViewSet, basename='manager')

urlpatterns = [
    path('', include(router.urls)),
]
