# apps/users/serializers/profile_serializers.py
from rest_framework import serializers
from apps.users.models import User, UserProfile

class UserProfileSerializer(serializers.ModelSerializer):
    """
    Serializer for user profile extension
    """
    class Meta:
        model = UserProfile
        fields = (
            'phone_number', 'job_title', 'department',
            'company_name', 'company_size', 'industry',
            'email_notifications', 'sms_notifications',
            'language', 'timezone', 'last_password_change',
            'password_change_required'
        )
        read_only_fields = ('last_password_change',)

class UserWithProfileSerializer(serializers.ModelSerializer):
    """
    Combined serializer for user and profile
    """
    profile = UserProfileSerializer()
    
    class Meta:
        model = User
        fields = (
            'id', 'email', 'first_name', 'last_name',
            'is_active', 'is_verified', 'registered_via',
            'date_joined', 'profile'
        )
        read_only_fields = ('id', 'is_active', 'is_verified', 'registered_via', 'date_joined')