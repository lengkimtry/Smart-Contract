from django.db import models
from django.utils import timezone
from django.core.validators import FileExtensionValidator
from django.conf import settings
import uuid

def document_upload_path(instance, filename):
    """Generate upload path for documents"""
    ext = filename.split('.')[-1]
    date = timezone.now().strftime('%Y/%m/%d')
    unique_id = str(uuid.uuid4())[:8]
    return f'documents/user_{instance.user.id}/{date}/{unique_id}.{ext}'

class Document(models.Model):
    DOCUMENT_TYPES = [
        ('contract', 'Contract'),
        ('invoice', 'Invoice'),
        ('proposal', 'Proposal'),
        ('agreement', 'Agreement'),
        ('report', 'Report'),
        ('other', 'Other'),
    ]
    
    STATUS_CHOICES = [
        ('uploaded', 'Uploaded'),
        ('processing', 'Processing'),
        ('processed', 'Processed'),
        ('failed', 'Failed'),
    ]
    
    STORAGE_TYPES = [
        ('local', 'Local Storage'),
        ('google_drive', 'Google Drive'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='documents')
    
    # Basic info
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    document_type = models.CharField(max_length=20, choices=DOCUMENT_TYPES, default='other')
    tags = models.JSONField(default=list, blank=True)  # Store as list of strings
    
    # File details
    original_file = models.FileField(
        upload_to=document_upload_path,
        validators=[
            FileExtensionValidator(['pdf', 'docx', 'doc', 'xlsx', 'xls', 'txt'])
        ]
    )
    file_name = models.CharField(max_length=255)
    file_type = models.CharField(max_length=50)  # pdf, docx, etc.
    file_size = models.PositiveIntegerField()  # in bytes
    
    # Storage
    storage_type = models.CharField(max_length=20, choices=STORAGE_TYPES, default='local')
    storage_path = models.TextField(blank=True)
    google_drive_id = models.CharField(max_length=255, blank=True)
    
    # Content
    extracted_text = models.TextField(blank=True)
    summary = models.TextField(blank=True)
    
    # Metadata
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='uploaded')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    processed_at = models.DateTimeField(null=True, blank=True)
    last_accessed = models.DateTimeField(auto_now=True)
    
    # AI embeddings
    is_embedded = models.BooleanField(default=False)
    embedding_updated_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-uploaded_at']
        indexes = [
            models.Index(fields=['user', 'status']),
            models.Index(fields=['document_type']),
            models.Index(fields=['uploaded_at']),
        ]
    
    def __str__(self):
        return f"{self.title} ({self.user.email})"
    
    def save(self, *args, **kwargs):
        if not self.file_name and self.original_file:
            self.file_name = self.original_file.name
        super().save(*args, **kwargs)
    
    def get_file_extension(self):
        return self.file_name.split('.')[-1].lower() if '.' in self.file_name else ''
    
    def get_file_size_mb(self):
        return round(self.file_size / (1024 * 1024), 2)
    
    def get_preview_url(self):
        if self.original_file:
            return self.original_file.url
        return None

class DocumentMetadata(models.Model):
    """Additional metadata extracted from documents"""
    document = models.OneToOneField(Document, on_delete=models.CASCADE, related_name='metadata')
    
    # Extracted data
    extracted_data = models.JSONField(default=dict, blank=True)
    entities = models.JSONField(default=list, blank=True)  # Named entities
    keywords = models.JSONField(default=list, blank=True)
    
    # Contract specific
    parties = models.JSONField(default=list, blank=True)
    dates = models.JSONField(default=list, blank=True)
    amounts = models.JSONField(default=list, blank=True)
    terms = models.JSONField(default=list, blank=True)
    
    # Processing info
    processing_time = models.FloatField(null=True, blank=True)  # seconds
    extraction_method = models.CharField(max_length=50, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"Metadata for {self.document.title}"

class ContractTemplate(models.Model):
    """
    Template for contract generation.
    Templates belong to organizations and can be used by all members.
    """
    CATEGORIES = [
        # Real Estate specific categories
        ('purchase', 'Purchase Agreement'),
        ('sale', 'Sale Agreement'),
        ('lease_residential', 'Residential Lease'),
        ('lease_commercial', 'Commercial Lease'),
        ('rental', 'Rental Agreement'),
        ('property_management', 'Property Management Agreement'),
        ('listing', 'Listing Agreement'),
        ('buyer_agency', 'Buyer Agency Agreement'),
        ('seller_agency', 'Seller Agency Agreement'),
        ('option_to_purchase', 'Option to Purchase'),
        ('land_contract', 'Land Contract'),
        ('deed', 'Deed'),
        ('disclosure', 'Property Disclosure'),
        ('offer', 'Offer to Purchase'),
        ('counteroffer', 'Counter Offer'),
        # General legal
        ('nda', 'Non-Disclosure Agreement'),
        ('service', 'Service Agreement'),
        ('partnership', 'Partnership Agreement'),
        ('custom', 'Custom'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        'core.Organization',
        on_delete=models.CASCADE,
        related_name='contract_templates',
        null=True,  # For backward compatibility
        blank=True
    )
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_templates'
    )
    
    # Template info
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=50, choices=CATEGORIES, default='custom')
    
    # Content
    content = models.TextField()  # The template with placeholders
    variables = models.JSONField(default=list, blank=True)  # List of variable names
    example_data = models.JSONField(default=dict, blank=True)  # Example data for preview
    
    # Version control
    version = models.CharField(max_length=20, default='1.0')
    is_latest = models.BooleanField(default=True)
    parent_template = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='versions'
    )
    
    # Metadata
    is_active = models.BooleanField(default=True)
    is_system_template = models.BooleanField(default=False)  # System-provided templates
    usage_count = models.PositiveIntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['organization', 'category']),
            models.Index(fields=['organization', 'is_active']),
        ]
    
    def __str__(self):
        org_name = self.organization.name if self.organization else 'No Org'
        return f"{self.name} - {org_name}"
    
    def increment_usage(self):
        self.usage_count += 1
        self.save(update_fields=['usage_count'])
    
    def get_variable_list(self):
        """Extract variables from template content"""
        import re
        # Match patterns like {{variable}}, [VARIABLE], ${variable}
        patterns = [
            r'\{\{([a-zA-Z0-9_]+)\}\}',
            r'\[([A-Z0-9_]+)\]',
            r'\$([a-zA-Z0-9_]+)'
        ]
        
        variables = []
        for pattern in patterns:
            matches = re.findall(pattern, self.content)
            variables.extend(matches)
        
        return list(set(variables))  # Remove duplicates


class GeneratedContract(models.Model):
    """
    Generated contracts from templates with client data.
    These are the actual contracts created for real estate transactions.
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('generated', 'Generated'),
        ('pending_review', 'Pending Review'),
        ('reviewed', 'Reviewed'),
        ('sent_to_client', 'Sent to Client'),
        ('client_signed', 'Client Signed'),
        ('fully_executed', 'Fully Executed'),
        ('cancelled', 'Cancelled'),
        ('archived', 'Archived'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        'core.Organization',
        on_delete=models.CASCADE,
        related_name='generated_contracts',
        null=True,
        blank=True
    )
    template = models.ForeignKey(
        ContractTemplate,
        on_delete=models.SET_NULL,
        null=True,
        related_name='generated_contracts'
    )
    client = models.ForeignKey(
        'core.Client',
        on_delete=models.SET_NULL,
        null=True,
        related_name='contracts'
    )
    
    # Generation info
    generated_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='generated_contracts'
    )
    
    # Source data
    source_type = models.CharField(max_length=20, choices=[
        ('manual', 'Manual Form Input'),
        ('client_search', 'Existing Client Search'),
        ('excel', 'Excel Import'),
        ('google_drive', 'Google Drive'),
        ('database', 'Database Connection'),
        ('datasource', 'Data Source Integration'),
    ])
    source_data = models.JSONField(default=dict)  # Original data used
    client_data = models.JSONField(default=dict)  # Processed client data
    
    # Generated content
    title = models.CharField(max_length=255, blank=True)  # Auto-generated or custom title
    content = models.TextField()  # Final contract text
    variables_used = models.JSONField(default=list, blank=True)
    placeholders_missing = models.JSONField(default=list, blank=True)
    
    # Property details (for real estate contracts)
    property_address = models.CharField(max_length=500, blank=True)
    property_details = models.JSONField(default=dict, blank=True)
    # Example: {"bedrooms": 3, "bathrooms": 2, "sqft": 1500, "lot_size": "0.25 acre"}
    
    # Financial details
    contract_amount = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    currency = models.CharField(max_length=3, default='USD')
    
    # Important dates
    contract_date = models.DateField(null=True, blank=True)
    effective_date = models.DateField(null=True, blank=True)
    expiration_date = models.DateField(null=True, blank=True)
    closing_date = models.DateField(null=True, blank=True)
    
    # Status and metadata
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='draft')
    notes = models.TextField(blank=True)
    internal_notes = models.TextField(blank=True)  # Private notes not shown to client
    generated_at = models.DateTimeField(auto_now_add=True)
    last_modified = models.DateTimeField(auto_now=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    signed_at = models.DateTimeField(null=True, blank=True)
    
    # Files
    pdf_file = models.FileField(upload_to='contracts/%Y/%m/%d/', null=True, blank=True)
    docx_file = models.FileField(upload_to='contracts/%Y/%m/%d/', null=True, blank=True)
    
    # Search and indexing
    is_searchable = models.BooleanField(default=True)
    search_keywords = models.JSONField(default=list, blank=True)  # For quick search
    
    class Meta:
        ordering = ['-generated_at']
        indexes = [
            models.Index(fields=['organization', 'status']),
            models.Index(fields=['organization', 'client']),
            models.Index(fields=['contract_date']),
            models.Index(fields=['generated_at']),
        ]
    
    def __str__(self):
        client_name = self.client.get_full_name() if self.client else 'Unknown'
        return f"{self.template.name if self.template else 'Contract'} - {client_name} ({self.status})"
    
    def get_download_urls(self):
        """Get URLs for downloadable files"""
        urls = {}
        if self.pdf_file:
            urls['pdf'] = self.pdf_file.url
        if self.docx_file:
            urls['docx'] = self.docx_file.url
        return urls