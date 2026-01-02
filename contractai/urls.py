"""
URL configuration for contractai project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework import permissions
from drf_yasg.views import get_schema_view
from drf_yasg import openapi
from django.views.generic import RedirectView

# Define JWT security scheme for Swagger
SWAGGER_SETTINGS = {
    'SECURITY_DEFINITIONS': {
        'Bearer': {
            'type': 'apiKey',
            'name': 'Authorization',
            'in': 'header'
        }
    }
}

schema_view = get_schema_view(
    openapi.Info(
        title="ContractAI API",
        default_version='v1',
        description="API documentation for ContractAI system",
        terms_of_service="https://www.example.com/terms/",
        contact=openapi.Contact(email="admin@contractai.com"),
        license=openapi.License(name="MIT License"),
    ),
    public=True,
    permission_classes=(permissions.AllowAny,),
    authentication_classes=[],
)

urlpatterns = [
    path('', RedirectView.as_view(url='/api/docs/', permanent=False), name='home'),
    path("admin/", admin.site.urls),
    path("api/docs/", schema_view.with_ui("swagger", cache_timeout=0), name="schema-swagger-ui"),
    path("api/docs/redoc/", schema_view.with_ui("redoc", cache_timeout=0), name="schema-redoc"),

    # API Endpoints
    path('api/auth/', include('apps.users.urls')),
    path('api/documents/', include('apps.documents.urls')),  # Should be ONLY here, not duplicated
    path('api/contracts/', include('apps.contracts.urls')),
    path('api/ai/', include('apps.ai.urls')),
    path('api/core/', include('apps.core.urls')),
    
    # Alternative API Browser (Django REST Framework)
    path('api/browse/', include('rest_framework.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
