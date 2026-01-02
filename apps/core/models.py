# apps/core/models.py
from django.db import models
from django.conf import settings
import uuid


class Organization(models.Model):
    """
    Represents a real estate company using the system.
    Each organization can have multiple users and manage their own contracts.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Company Info
    name = models.CharField(max_length=255)
    legal_name = models.CharField(max_length=255, blank=True)
    registration_number = models.CharField(max_length=100, blank=True)
    
    # Contact Details
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    website = models.URLField(blank=True)
    
    # Address
    address_line1 = models.CharField(max_length=255, blank=True)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, default='USA')
    
    # Settings
    is_active = models.BooleanField(default=True)
    subscription_plan = models.CharField(
        max_length=50,
        choices=[
            ('trial', 'Trial'),
            ('basic', 'Basic'),
            ('professional', 'Professional'),
            ('enterprise', 'Enterprise'),
        ],
        default='trial'
    )
    subscription_expires = models.DateTimeField(null=True, blank=True)
    
    # Limits
    max_users = models.PositiveIntegerField(default=5)
    max_templates = models.PositiveIntegerField(default=10)
    max_contracts_per_month = models.PositiveIntegerField(default=100)
    
    # Metadata
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['name']
        verbose_name = 'Organization'
        verbose_name_plural = 'Organizations'
    
    def __str__(self):
        return self.name
    
    def get_user_count(self):
        """Get number of users in this organization"""
        return self.members.count()
    
    def can_add_user(self):
        """Check if organization can add more users"""
        return self.get_user_count() < self.max_users
    
    def get_template_count(self):
        """Get number of templates created by this organization"""
        return self.contract_templates.count()
    
    def can_add_template(self):
        """Check if organization can create more templates"""
        return self.get_template_count() < self.max_templates


class OrganizationMember(models.Model):
    """
    Links users to organizations with specific roles.
    A user can belong to one organization.
    """
    ROLE_CHOICES = [
        ('owner', 'Owner'),  # Full access, can manage everything
        ('admin', 'Admin'),  # Can manage users and settings
        ('manager', 'Manager'),  # Can manage templates and contracts
        ('staff', 'Staff'),  # Can generate contracts and view data
        ('viewer', 'Viewer'),  # Read-only access
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='members'
    )
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='organization_membership'
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='staff')
    
    # Permissions
    can_create_templates = models.BooleanField(default=False)
    can_edit_templates = models.BooleanField(default=False)
    can_delete_templates = models.BooleanField(default=False)
    can_generate_contracts = models.BooleanField(default=True)
    can_view_all_contracts = models.BooleanField(default=False)
    can_manage_clients = models.BooleanField(default=False)
    can_manage_datasources = models.BooleanField(default=False)
    
    # Status
    is_active = models.BooleanField(default=True)
    joined_at = models.DateTimeField(auto_now_add=True)
    invited_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='invited_members'
    )
    
    class Meta:
        unique_together = ['organization', 'user']
        ordering = ['-joined_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.organization.name} ({self.role})"
    
    def save(self, *args, **kwargs):
        # Auto-set permissions based on role
        if self.role == 'owner' or self.role == 'admin':
            self.can_create_templates = True
            self.can_edit_templates = True
            self.can_delete_templates = True
            self.can_generate_contracts = True
            self.can_view_all_contracts = True
            self.can_manage_clients = True
            self.can_manage_datasources = True
        elif self.role == 'manager':
            self.can_create_templates = True
            self.can_edit_templates = True
            self.can_generate_contracts = True
            self.can_view_all_contracts = True
            self.can_manage_clients = True
            self.can_manage_datasources = True
        elif self.role == 'staff':
            self.can_generate_contracts = True
            self.can_manage_clients = True
        
        super().save(*args, **kwargs)


class Client(models.Model):
    """
    Stores client information for contract generation.
    Clients belong to an organization.
    """
    CLIENT_TYPE_CHOICES = [
        ('buyer', 'Buyer'),
        ('seller', 'Seller'),
        ('tenant', 'Tenant'),
        ('landlord', 'Landlord'),
        ('agent', 'Agent'),
        ('other', 'Other'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='clients'
    )
    
    # Basic Info
    client_type = models.CharField(max_length=20, choices=CLIENT_TYPE_CHOICES)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    
    # Contact Info
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True)
    alternate_phone = models.CharField(max_length=20, blank=True)
    
    # Address
    address_line1 = models.CharField(max_length=255, blank=True)
    address_line2 = models.CharField(max_length=255, blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    postal_code = models.CharField(max_length=20, blank=True)
    country = models.CharField(max_length=100, default='USA')
    
    # Identification
    id_type = models.CharField(
        max_length=50,
        choices=[
            ('passport', 'Passport'),
            ('drivers_license', 'Driver\'s License'),
            ('national_id', 'National ID'),
            ('other', 'Other'),
        ],
        blank=True
    )
    id_number = models.CharField(max_length=100, blank=True)
    
    # Additional Data (flexible JSON for extra fields)
    additional_data = models.JSONField(default=dict, blank=True)
    
    # Source tracking
    source = models.CharField(
        max_length=50,
        choices=[
            ('manual', 'Manual Entry'),
            ('excel', 'Excel Import'),
            ('database', 'Database Import'),
            ('google_drive', 'Google Drive'),
            ('form', 'Web Form'),
        ],
        default='manual'
    )
    source_reference = models.CharField(max_length=255, blank=True)  # Original file or reference
    
    # Metadata
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_clients'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_contract_date = models.DateTimeField(null=True, blank=True)
    
    # Status
    is_active = models.BooleanField(default=True)
    notes = models.TextField(blank=True)
    tags = models.JSONField(default=list, blank=True)  # For categorization
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['organization', 'email']),
            models.Index(fields=['organization', 'last_name', 'first_name']),
            models.Index(fields=['client_type']),
        ]
        unique_together = ['organization', 'email']
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.client_type})"
    
    def get_full_name(self):
        """Get client's full name"""
        parts = [self.first_name, self.middle_name, self.last_name]
        return ' '.join([p for p in parts if p]).strip()
    
    def get_contract_count(self):
        """Get number of contracts generated for this client"""
        return self.contracts.count()


class DataSource(models.Model):
    """
    Tracks external data sources (Excel files, Google Drive, databases)
    that can be used to import client data.
    """
    SOURCE_TYPE_CHOICES = [
        ('excel', 'Excel File'),
        ('csv', 'CSV File'),
        ('google_drive', 'Google Drive'),
        ('google_sheets', 'Google Sheets'),
        ('database', 'External Database'),
        ('api', 'External API'),
    ]
    
    STATUS_CHOICES = [
        ('active', 'Active'),
        ('inactive', 'Inactive'),
        ('error', 'Error'),
        ('syncing', 'Syncing'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(
        Organization,
        on_delete=models.CASCADE,
        related_name='data_sources'
    )
    
    # Source Details
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    source_type = models.CharField(max_length=50, choices=SOURCE_TYPE_CHOICES)
    
    # Configuration (stored as JSON for flexibility)
    configuration = models.JSONField(default=dict, blank=True)
    # Example configurations:
    # For Excel/CSV: {"file_path": "...", "sheet_name": "...", "header_row": 1}
    # For Google Sheets: {"spreadsheet_id": "...", "sheet_name": "...", "range": "A1:Z"}
    # For Database: {"host": "...", "database": "...", "table": "..."}
    
    # Field Mapping (maps source fields to Client model fields)
    field_mapping = models.JSONField(default=dict, blank=True)
    # Example: {"First Name": "first_name", "Email": "email", "Phone": "phone"}
    
    # Status
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='inactive')
    last_sync_at = models.DateTimeField(null=True, blank=True)
    last_sync_status = models.CharField(max_length=255, blank=True)
    records_imported = models.PositiveIntegerField(default=0)
    
    # Auto-sync settings
    auto_sync_enabled = models.BooleanField(default=False)
    sync_frequency = models.CharField(
        max_length=20,
        choices=[
            ('manual', 'Manual Only'),
            ('daily', 'Daily'),
            ('weekly', 'Weekly'),
            ('monthly', 'Monthly'),
        ],
        default='manual'
    )
    
    # Metadata
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        related_name='created_datasources'
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['organization', 'name']
    
    def __str__(self):
        return f"{self.name} ({self.source_type})"
