# apps/users/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from .models import User, UserProfile, UserAccessRequest
from .utils.email_utils import send_invitation_email, send_rejection_email  # Make sure these exist

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'company_name', 'job_title', 'department']
    list_filter = ['department', 'industry']
    search_fields = ['user__email', 'user__first_name', 'user__last_name', 'company_name']

@admin.register(UserAccessRequest)
class UserAccessRequestAdmin(admin.ModelAdmin):
    list_display = ['email', 'first_name', 'last_name', 'company_name', 
                    'status', 'requested_at', 'reviewed_at', 'action_buttons']  # CHANGED: Renamed to action_buttons
    list_filter = ['status', 'requested_at', 'reviewed_at']
    search_fields = ['email', 'first_name', 'last_name', 'company_name']
    readonly_fields = ['requested_at', 'reviewed_at', 'invitation_token']
    
    # ADD THIS: Class-level actions attribute (list of action method names)
    actions = ['approve_selected_requests', 'reject_selected_requests']
    
    fieldsets = (
        ('User Information', {
            'fields': ('email', 'first_name', 'last_name', 'company_name',
                      'phone_number', 'job_title', 'reason_for_access')
        }),
        ('Request Status', {
            'fields': ('status', 'admin_notes', 'reviewed_by', 
                      'reviewed_at', 'invitation_token', 
                      'invitation_expires_at')
        }),
    )
    
    # RENAMED: Changed from 'actions' to 'action_buttons'
    def action_buttons(self, obj):
        if obj.status == 'pending':
            return format_html(
                '<a class="button" href="{}">Approve</a>&nbsp;'
                '<a class="button" href="{}">Reject</a>',
                f'{obj.id}/approve/',  # Note: These URLs need proper view implementation
                f'{obj.id}/reject/'
            )
        return ''
    action_buttons.short_description = 'Actions'  # Updated to match new method name
    
    # ADD THESE: Bulk action methods referenced in the 'actions' list
    def approve_selected_requests(self, request, queryset):
        """
        Admin action to approve selected access requests
        """
        approved_count = 0
        for access_request in queryset:
            if access_request.status == 'pending':
                access_request.status = 'approved'
                access_request.reviewed_by = request.user
                access_request.save()
                
                # Send invitation email
                try:
                    send_invitation_email(access_request)
                    approved_count += 1
                except Exception as e:
                    self.message_user(request, f"Failed to send email to {access_request.email}: {str(e)}", level='error')
        
        if approved_count > 0:
            self.message_user(request, f"Successfully approved {approved_count} request(s) and sent invitation emails.")
    approve_selected_requests.short_description = "✓ Approve selected requests"
    
    def reject_selected_requests(self, request, queryset):
        """
        Admin action to reject selected access requests
        """
        rejected_count = 0
        for access_request in queryset:
            if access_request.status == 'pending':
                access_request.status = 'rejected'
                access_request.reviewed_by = request.user
                access_request.save()
                
                # Send rejection email
                try:
                    send_rejection_email(access_request)
                    rejected_count += 1
                except Exception as e:
                    self.message_user(request, f"Failed to send email to {access_request.email}: {str(e)}", level='error')
        
        if rejected_count > 0:
            self.message_user(request, f"Successfully rejected {rejected_count} request(s).")
    reject_selected_requests.short_description = "✗ Reject selected requests"

class CustomUserAdmin(UserAdmin):
    list_display = ('email', 'first_name', 'last_name', 'company_name', 
                    'is_staff', 'is_active', 'is_verified', 'date_joined')
    list_filter = ('is_staff', 'is_active', 'is_verified', 'registered_via')
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal Info', {'fields': ('first_name', 'last_name', 'company_name', 'phone_number')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 
                                   'is_verified', 'verified_at', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields': ('email', 'password1', 'password2', 'is_staff', 'is_active')}
        ),
    )
    search_fields = ('email', 'first_name', 'last_name')
    ordering = ('email',)

# Register User model with CustomUserAdmin
admin.site.register(User, CustomUserAdmin)