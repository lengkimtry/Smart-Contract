from rest_framework import viewsets, status, permissions, filters, generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q
from django.utils import timezone
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from apps.documents.models import Document
from apps.documents.serializers import (
    DocumentSerializer,
    DocumentUploadSerializer,
    DocumentSearchSerializer
)
from apps.documents.tasks import process_document_task

class DocumentViewSet(viewsets.ModelViewSet):
    """
    Document management endpoints
    """
    serializer_class = DocumentSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['document_type', 'status']
    search_fields = ['title', 'description', 'extracted_text']
    ordering_fields = ['uploaded_at', 'file_size', 'title']
    ordering = ['-uploaded_at']
    
    def get_queryset(self):
        """Get documents for current user"""
        # Handle swagger schema generation
        if getattr(self, 'swagger_fake_view', False):
            return Document.objects.none()
        
        return Document.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        if self.action == 'create':
            return DocumentUploadSerializer
        return DocumentSerializer
    
    def perform_create(self, serializer):
        document = serializer.save()
        
        # Trigger async processing
        process_document_task.delay(str(document.id))
    
    @action(detail=True, methods=['post'])
    def reprocess(self, request, pk=None):
        """Reprocess a document"""
        document = self.get_object()
        
        # Reset status and trigger processing
        document.status = 'uploaded'
        document.save(update_fields=['status'])
        
        process_document_task.delay(str(document.id))
        
        return Response(
            {"message": "Document reprocessing started"},
            status=status.HTTP_200_OK
        )

class DocumentUploadView(generics.CreateAPIView):
    """Upload and process documents"""
    serializer_class = DocumentUploadSerializer
    permission_classes = [permissions.IsAuthenticated]
    parser_classes = [MultiPartParser, FormParser]  # Add these parsers for file upload
    
    @swagger_auto_schema(
        operation_description="Upload a document (PDF, DOCX, or XLSX) for processing",
        request_body=DocumentUploadSerializer,
        responses={
            201: openapi.Response(
                description="Document uploaded successfully",
                schema=DocumentSerializer
            ),
            400: "Bad Request - Invalid file or missing required fields"
        },
        consumes=['multipart/form-data'],  # Explicitly set content type
    )
    def post(self, request, *args, **kwargs):
        return super().post(request, *args, **kwargs)
    
    def perform_create(self, serializer):
        """Save document and trigger processing"""
        document = serializer.save(user=self.request.user)
        
        # Trigger async processing
        from apps.documents.tasks import process_document_task
        process_document_task.delay(str(document.id))
        
        return document
class DocumentSearchView(APIView):
    """
    Search documents using natural language or filters
    """
    permission_classes = [permissions.IsAuthenticated]
    
    @swagger_auto_schema(
        operation_description="Search documents by query, type, date range, etc.",
        request_body=DocumentSearchSerializer,
        responses={
            200: openapi.Response(
                description="Search results",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'count': openapi.Schema(type=openapi.TYPE_INTEGER),
                        'results': openapi.Schema(
                            type=openapi.TYPE_ARRAY,
                            items=openapi.Schema(type=openapi.TYPE_OBJECT)
                        )
                    }
                )
            ),
            400: 'Bad Request - Invalid search parameters'
        },
        tags=['documents']
    )
    def post(self, request):
        """Search documents"""
        serializer = DocumentSearchSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST
            )
        
        query = serializer.validated_data.get('query', '')
        document_type = serializer.validated_data.get('document_type')
        date_from = serializer.validated_data.get('date_from')
        date_to = serializer.validated_data.get('date_to')
        status_filter = serializer.validated_data.get('status')
        
        # Base queryset - user's documents only
        documents = Document.objects.filter(user=request.user)
        
        # Apply filters
        if query:
            documents = documents.filter(
                Q(title__icontains=query) |
                Q(extracted_text__icontains=query) |
                Q(summary__icontains=query)
            )
        
        if document_type:
            documents = documents.filter(document_type=document_type)
        
        if status_filter:
            documents = documents.filter(status=status_filter)
        
        if date_from:
            documents = documents.filter(uploaded_at__gte=date_from)
        
        if date_to:
            documents = documents.filter(uploaded_at__lte=date_to)
        
        # Order by relevance (most recent first)
        documents = documents.order_by('-uploaded_at')
        
        # Serialize results
        result_serializer = DocumentSerializer(documents, many=True)
        
        return Response({
            'count': documents.count(),
            'results': result_serializer.data
        })

class DocumentReprocessView(APIView):
    """
    Reprocess a specific document
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request, document_id):
        try:
            document = Document.objects.get(id=document_id, user=request.user)
            
            # Reset status
            document.status = 'uploaded'
            document.save(update_fields=['status'])
            
            # Trigger processing
            process_document_task.delay(str(document.id))
            
            return Response(
                {"message": "Document reprocessing started"},
                status=status.HTTP_200_OK
            )
            
        except Document.DoesNotExist:
            return Response(
                {"error": "Document not found"},
                status=status.HTTP_404_NOT_FOUND
            )