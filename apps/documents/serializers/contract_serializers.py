from rest_framework import serializers
from apps.documents.models import GeneratedContract

class GeneratedContractSerializer(serializers.ModelSerializer):
    generated_by_email = serializers.EmailField(source='generated_by.email', read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    template_name = serializers.CharField(source='template.name', read_only=True)
    client_name = serializers.SerializerMethodField()
    download_urls = serializers.SerializerMethodField()
    
    class Meta:
        model = GeneratedContract
        fields = [
            'id', 'organization', 'organization_name', 'generated_by', 'generated_by_email',
            'template', 'template_name', 'client', 'client_name',
            'source_type', 'source_data', 'client_data', 'title', 'content',
            'variables_used', 'placeholders_missing', 'property_address',
            'contract_amount', 'status', 'notes',
            'generated_at', 'last_modified', 'sent_at', 'signed_at',
            'pdf_file', 'docx_file', 'download_urls'
        ]
        read_only_fields = ['id', 'generated_by', 'generated_at', 'last_modified']
    
    def get_client_name(self, obj):
        return obj.client.get_full_name() if obj.client else None
    
    def get_download_urls(self, obj):
        return obj.get_download_urls()

class ContractGenerationSerializer(serializers.Serializer):
    template_id = serializers.CharField(required=True)
    source_type = serializers.ChoiceField(
        choices=['database', 'google_drive', 'excel', 'manual'],
        required=True
    )
    source_data = serializers.JSONField(required=False)
    client_data = serializers.JSONField(required=False)
    file_id = serializers.CharField(required=False)  # For google_drive or document id
    
    def validate(self, data):
        source_type = data.get('source_type')
        
        if source_type == 'manual' and not data.get('client_data'):
            raise serializers.ValidationError(
                {"client_data": "Client data is required for manual source type"}
            )
        
        if source_type in ['google_drive', 'excel'] and not data.get('file_id'):
            raise serializers.ValidationError(
                {"file_id": f"File ID is required for {source_type} source type"}
            )
        
        return data

class DocumentSearchSerializer(serializers.Serializer):
    """Serializer for document search requests"""
    query = serializers.CharField(
        required=True,
        allow_blank=False,
        help_text="Search query - searches in title, content, and summary"
    )
    document_type = serializers.ChoiceField(
        choices=['contract', 'invoice', 'report', 'letter', 'other'],
        required=False,
        allow_null=True,
        help_text="Filter by document type"
    )
    status = serializers.ChoiceField(
        choices=['pending', 'processing', 'processed', 'failed'],
        required=False,
        allow_null=True,
        help_text="Filter by processing status"
    )
    date_from = serializers.DateField(
        required=False,
        allow_null=True,
        help_text="Filter documents uploaded from this date (YYYY-MM-DD)"
    )
    date_to = serializers.DateField(
        required=False,
        allow_null=True,
        help_text="Filter documents uploaded until this date (YYYY-MM-DD)"
    )
    
    def validate(self, data):
        """Validate date range"""
        date_from = data.get('date_from')
        date_to = data.get('date_to')
        
        if date_from and date_to and date_from > date_to:
            raise serializers.ValidationError({
                'date_from': 'Start date must be before end date'
            })
        
        return data