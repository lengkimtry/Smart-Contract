from django.urls import path, include
from rest_framework.routers import DefaultRouter

# If you have contract-specific views, import them here
# from .views import SomeContractViewSet

router = DefaultRouter()
# router.register(r'something', SomeContractViewSet, basename='something')

urlpatterns = [
    path('', include(router.urls)),
    # DO NOT include 'api/documents/' here - that creates the circular URL
]