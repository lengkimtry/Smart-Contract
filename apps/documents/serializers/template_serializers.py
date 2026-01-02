from rest_framework import serializers
from apps.documents.models import ContractTemplate

class ContractTemplateSerializer(serializers.ModelSerializer):
    created_by_email = serializers.EmailField(source='created_by.email', read_only=True)
    organization_name = serializers.CharField(source='organization.name', read_only=True)
    variables_list = serializers.SerializerMethodField()
    
    class Meta:
        model = ContractTemplate
        fields = [
            'id', 'organization', 'organization_name', 'created_by', 'created_by_email',
            'name', 'description', 'category', 'content', 'variables', 'variables_list',
            'example_data', 'version', 'is_active', 'is_system_template', 'usage_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_by', 'usage_count', 'created_at', 'updated_at']
    
    def get_variables_list(self, obj):
        return obj.get_variable_list()
    
    def validate(self, data):
        # Ensure content is provided
        if 'content' in data and not data['content'].strip():
            raise serializers.ValidationError({"content": "Template content cannot be empty"})
        
        return data