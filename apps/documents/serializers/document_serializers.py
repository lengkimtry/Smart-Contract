from rest_framework import serializers
from apps.documents.models import Document, DocumentMetadata
from django.db import connection

class DocumentMetadataSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentMetadata
        fields = [
            'extracted_data', 'entities', 'keywords', 
            'parties', 'dates', 'amounts', 'terms', 
            'processing_time'
        ]

class DocumentSerializer(serializers.ModelSerializer):
    user_email = serializers.EmailField(source='user.email', read_only=True)
    metadata = DocumentMetadataSerializer(read_only=True)
    file_url = serializers.SerializerMethodField()
    file_size_mb = serializers.SerializerMethodField()
    
    class Meta:
        model = Document
        fields = [
            'id', 'user', 'user_email', 'title', 'description', 
            'document_type', 'tags', 'original_file', 'file_url',
            'file_name', 'file_type', 'file_size', 'file_size_mb',
            'storage_type', 'extracted_text', 'summary', 'status',
            'uploaded_at', 'processed_at', 'is_embedded', 'metadata'
        ]
        read_only_fields = ['id', 'user', 'uploaded_at', 'processed_at', 
                           'is_embedded', 'metadata']
    
    def get_file_url(self, obj):
        if obj.original_file:
            request = self.context.get('request')
            if request:
                return request.build_absolute_uri(obj.original_file.url)
        return None
    
    def get_file_size_mb(self, obj):
        return obj.get_file_size_mb()

class DocumentUploadSerializer(serializers.ModelSerializer):
    """Serializer for document upload"""
    file = serializers.FileField(write_only=True, required=True)
    
    class Meta:
        model = Document
        fields = ['title', 'description', 'document_type', 'file']
    
    def create(self, validated_data):
        """Create document with file upload"""
        file = validated_data.pop('file')
        
        # Create document instance
        document = Document.objects.create(
            **validated_data,
            original_file=file,
            file_name=file.name,
            file_size=file.size,
            status='pending'
        )
        
        return document
    
    def validate_file(self, value):
        """Validate uploaded file"""
        # Check file size (10MB limit from settings)
        from django.conf import settings
        max_size = getattr(settings, 'MAX_UPLOAD_SIZE', 10 * 1024 * 1024)
        
        if value.size > max_size:
            raise serializers.ValidationError(
                f"File size exceeds maximum allowed size of {max_size / (1024*1024)}MB"
            )
        
        # Check file type
        allowed_types = getattr(settings, 'ALLOWED_FILE_TYPES', [
            'application/pdf',
            'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
            'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        ])
        
        if value.content_type not in allowed_types:
            raise serializers.ValidationError(
                f"File type {value.content_type} is not allowed"
            )
        
        return value