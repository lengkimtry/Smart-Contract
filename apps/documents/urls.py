from django.urls import path, include
from rest_framework.routers import DefaultRouter

from apps.documents.views import (
    DocumentViewSet,
    DocumentUploadView,
    DocumentSearchView,
    DocumentReprocessView,
    ContractTemplateViewSet,
    GeneratedContractViewSet,
    GenerateContractView,
    ContractPreviewView
)

router = DefaultRouter()
router.register(r'documents', DocumentViewSet, basename='document')
router.register(r'templates', ContractTemplateViewSet, basename='template')
router.register(r'contracts', GeneratedContractViewSet, basename='contract')

urlpatterns = [
    path('', include(router.urls)),
    
    # Additional endpoints
    path('upload/', DocumentUploadView.as_view(), name='document-upload'),
    path('search/', DocumentSearchView.as_view(), name='document-search'),
    path('documents/<uuid:document_id>/reprocess/', DocumentReprocessView.as_view(), name='document-reprocess'),
    path('generate/', GenerateContractView.as_view(), name='generate-contract'),
    path('preview/', ContractPreviewView.as_view(), name='contract-preview'),
]