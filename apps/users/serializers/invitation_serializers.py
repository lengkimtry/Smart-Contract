# apps/users/serializers/invitation_serializers.py
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from django.utils import timezone
from apps.users.models import UserAccessRequest, User, UserProfile

class UserAccessRequestSerializer(serializers.ModelSerializer):
    """
    Serializer for user access requests
    """
    status_display = serializers.CharField(source='get_status_display', read_only=True)
    days_pending = serializers.SerializerMethodField()
    
    class Meta:
        model = UserAccessRequest
        fields = [
            'id', 'email', 'first_name', 'last_name', 
            'company_name', 'phone_number', 'job_title',
            'reason_for_access', 'requested_at', 'reviewed_at',
            'reviewed_by', 'status', 'status_display',
            'admin_notes', 'days_pending'
        ]
        read_only_fields = ['id', 'requested_at', 'reviewed_at', 'reviewed_by', 'status']
    
    def get_days_pending(self, obj):
        if obj.status == 'pending':
            delta = timezone.now() - obj.requested_at
            return delta.days
        return 0
    
    def validate_email(self, value):
        # Check if email already has an account
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists")
        
        # Check if there's already a pending request for this email
        if UserAccessRequest.objects.filter(email=value, status='pending').exists():
            raise serializers.ValidationError("A pending request already exists for this email")
        
        return value

class UserAccessRequestAdminSerializer(serializers.ModelSerializer):
    """
    Admin serializer for access requests
    """
    reviewer_email = serializers.EmailField(source='reviewed_by.email', read_only=True)
    
    class Meta:
        model = UserAccessRequest
        fields = [
            'id', 'email', 'first_name', 'last_name',
            'company_name', 'phone_number', 'job_title',
            'reason_for_access', 'requested_at', 'reviewed_at',
            'reviewed_by', 'reviewer_email', 'status',
            'admin_notes', 'invitation_token', 'invitation_expires_at'
        ]
        read_only_fields = ['id', 'requested_at', 'invitation_token']

class InvitationActivationSerializer(serializers.Serializer):
    """
    Serializer for activating account via invitation
    """
    invitation_token = serializers.CharField(max_length=64, required=True)
    password = serializers.CharField(
        min_length=8,
        validators=[validate_password],
        write_only=True,
        style={'input_type': 'password'}
    )
    confirm_password = serializers.CharField(
        write_only=True,
        style={'input_type': 'password'}
    )
    
    def validate(self, data):
        if data['password'] != data['confirm_password']:
            raise serializers.ValidationError({"confirm_password": "Passwords do not match"})
        
        # Validate invitation token
        try:
            request = UserAccessRequest.objects.get(
                invitation_token=data['invitation_token'],
                status='approved'
            )
            
            if not request.is_invitation_valid():
                raise serializers.ValidationError({"invitation_token": "Invitation has expired or is invalid"})
            
            data['access_request'] = request
        except UserAccessRequest.DoesNotExist:
            raise serializers.ValidationError({"invitation_token": "Invalid invitation token"})
        
        return data

class PasswordResetRequestSerializer(serializers.Serializer):
    """
    Serializer for requesting password reset (admin-initiated)
    """
    email = serializers.EmailField(required=True)
    
    def validate_email(self, value):
        if not User.objects.filter(email=value, is_active=True).exists():
            raise serializers.ValidationError("No active user found with this email")
        return value