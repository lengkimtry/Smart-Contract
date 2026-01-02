# apps/users/serializers/user_serializers.py
from rest_framework import serializers
from django.contrib.auth.password_validation import validate_password
from apps.users.models import User

class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for user profile information
    """
    is_verified = serializers.BooleanField(read_only=True)
    registered_via = serializers.CharField(read_only=True)
    
    class Meta:
        model = User
        fields = ('id', 'email', 'first_name', 'last_name', 'phone_number', 
                  'company_name', 'is_active', 'is_verified', 'registered_via', 
                  'date_joined')
        read_only_fields = ('id', 'is_active', 'is_verified', 'registered_via', 'date_joined')

class UserRegistrationSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration (if open registration is enabled)
    """
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )
    
    class Meta:
        model = User
        fields = ('email', 'password', 'password_confirm', 'first_name', 'last_name', 'phone_number', 'company_name')
        extra_kwargs = {
            'email': {'required': True},
            'first_name': {'required': True},
            'last_name': {'required': True},
        }
    
    def validate(self, attrs):
        """
        Verify that the two password entries match
        """
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("Password fields didn't match.")
        return attrs
    
    def create(self, validated_data):
        """
        Create and return a new user instance
        """
        validated_data.pop('password_confirm', None)
        
        user = User.objects.create_user(
            email=validated_data['email'],
            password=validated_data['password'],
            first_name=validated_data['first_name'],
            last_name=validated_data['last_name'],
            phone_number=validated_data.get('phone_number', ''),
            company_name=validated_data.get('company_name', ''),
            is_verified=True  # Auto-verify for open registration
        )
        return user