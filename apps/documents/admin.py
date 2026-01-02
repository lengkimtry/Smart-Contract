from django.contrib import admin
from .models import Document, DocumentMetadata, ContractTemplate, GeneratedContract

@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    list_display = ['title', 'user', 'document_type', 'status', 'uploaded_at']
    list_filter = ['document_type', 'status', 'uploaded_at']
    search_fields = ['title', 'description', 'user__email']
    readonly_fields = ['uploaded_at', 'processed_at']

@admin.register(ContractTemplate)
class ContractTemplateAdmin(admin.ModelAdmin):
    list_display = ['name', 'organization', 'category', 'is_active', 'usage_count']
    list_filter = ['category', 'is_active', 'is_system_template']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at', 'usage_count']

@admin.register(GeneratedContract)
class GeneratedContractAdmin(admin.ModelAdmin):
    list_display = ['title', 'organization', 'template', 'client', 'status', 'generated_at']
    list_filter = ['source_type', 'status', 'generated_at']
    search_fields = ['title', 'client__first_name', 'client__last_name', 'property_address']
    readonly_fields = ['generated_at', 'last_modified', 'sent_at', 'signed_at']