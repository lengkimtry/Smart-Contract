# apps/users/views/invitation_views.py
from rest_framework import generics, status
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated, IsAdminUser
from rest_framework_simplejwt.tokens import RefreshToken
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi
from django.utils import timezone
from django.contrib.auth.hashers import make_password
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator

from apps.users.models import User, UserAccessRequest, UserProfile
from apps.users.serializers import (
    UserAccessRequestSerializer,
    InvitationActivationSerializer,
    PasswordResetRequestSerializer,
    UserSerializer
)
from apps.users.utils.email_utils import send_access_request_email, send_invitation_email, send_password_reset_email

@method_decorator(csrf_exempt, name='dispatch')
class RequestAccessView(generics.CreateAPIView):
    """
    Request Access Endpoint
    
    Submit a request for access to the system. 
    Admin will review and approve/reject the request.
    """
    queryset = UserAccessRequest.objects.all()
    serializer_class = UserAccessRequestSerializer
    permission_classes = [AllowAny]
    authentication_classes = []
    
    @swagger_auto_schema(
        operation_summary="Request access",
        operation_description="Submit a request for system access",
        request_body=UserAccessRequestSerializer,
        responses={
            201: openapi.Response(
                description="Access request submitted successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'request_id': openapi.Schema(type=openapi.TYPE_STRING),
                    }
                )
            ),
            400: "Bad Request - Invalid data"
        },
        tags=['Access Requests']
    )
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        # Save access request
        access_request = serializer.save()
        
        # Send emails
        send_access_request_email(access_request)
        
        return Response({
            'message': 'Access request submitted successfully. An admin will review your request.',
            'request_id': str(access_request.id)
        }, status=status.HTTP_201_CREATED)

@method_decorator(csrf_exempt, name='dispatch')
class ActivateInvitationView(APIView):
    """
    Activate Invitation Endpoint
    
    Activate user account using invitation token and set password.
    """
    permission_classes = [AllowAny]
    authentication_classes = []
    
    @swagger_auto_schema(
        operation_summary="Activate invitation",
        operation_description="Activate user account using invitation token",
        request_body=InvitationActivationSerializer,
        responses={
            201: openapi.Response(
                description="Account activated successfully",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'user': openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            ref='#/components/schemas/User'
                        ),
                        'tokens': openapi.Schema(
                            type=openapi.TYPE_OBJECT,
                            properties={
                                'refresh': openapi.Schema(type=openapi.TYPE_STRING),
                                'access': openapi.Schema(type=openapi.TYPE_STRING),
                            }
                        )
                    }
                )
            ),
            400: "Bad Request - Invalid data"
        },
        tags=['Access Requests']
    )
    def post(self, request):
        serializer = InvitationActivationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        access_request = data['access_request']
        password = data['password']
        
        # Check if user already exists
        if User.objects.filter(email=access_request.email).exists():
            return Response(
                {"error": "User already exists"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Create user account
        user = User.objects.create_user(
            email=access_request.email,
            password=password,
            first_name=access_request.first_name,
            last_name=access_request.last_name,
            company_name=access_request.company_name,
            is_verified=True,
            verified_at=timezone.now()
        )
        
        # Create user profile
        UserProfile.objects.create(
            user=user,
            phone_number=access_request.phone_number,
            job_title=access_request.job_title,
            company_name=access_request.company_name
        )
        
        # Update access request status
        access_request.status = 'completed'
        access_request.save()
        
        # Generate tokens
        refresh = RefreshToken.for_user(user)
        
        return Response({
            "message": "Account activated successfully",
            "user": UserSerializer(user).data,
            "tokens": {
                "refresh": str(refresh),
                "access": str(refresh.access_token),
            }
        }, status=status.HTTP_201_CREATED)

class AdminPasswordResetView(APIView):
    """
    Admin Password Reset Endpoint
    
    Admin can initiate password reset for any user.
    """
    permission_classes = [IsAdminUser]
    
    @swagger_auto_schema(
        operation_summary="Admin password reset",
        operation_description="Admin can initiate password reset for any user",
        request_body=PasswordResetRequestSerializer,
        responses={
            200: openapi.Response(
                description="Password reset initiated",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'message': openapi.Schema(type=openapi.TYPE_STRING),
                        'email': openapi.Schema(type=openapi.TYPE_STRING),
                    }
                )
            ),
            400: "Bad Request - Invalid data",
            403: "Forbidden - Admin permission required"
        },
        tags=['Admin']
    )
    def post(self, request):
        serializer = PasswordResetRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        email = serializer.validated_data['email']
        
        try:
            user = User.objects.get(email=email, is_active=True)
            
            # Generate reset token
            from django.utils.crypto import get_random_string
            reset_token = get_random_string(64)
            user.verification_token = reset_token
            user.profile.password_change_required = True
            user.save()
            
            # Send reset email
            send_password_reset_email(user, reset_token)
            
            return Response({
                "message": "Password reset email sent",
                "email": email
            })
            
        except User.DoesNotExist:
            return Response(
                {"error": "User not found"},
                status=status.HTTP_404_NOT_FOUND
            )

class CheckInvitationView(APIView):
    """
    Check Invitation Validity
    
    Check if an invitation token is valid.
    """
    permission_classes = [AllowAny]
    authentication_classes = []
    
    @swagger_auto_schema(
        operation_summary="Check invitation",
        operation_description="Check if an invitation token is valid",
        manual_parameters=[
            openapi.Parameter(
                'token',
                openapi.IN_QUERY,
                description="Invitation token",
                type=openapi.TYPE_STRING,
                required=True
            )
        ],
        responses={
            200: openapi.Response(
                description="Invitation details",
                schema=openapi.Schema(
                    type=openapi.TYPE_OBJECT,
                    properties={
                        'valid': openapi.Schema(type=openapi.TYPE_BOOLEAN),
                        'email': openapi.Schema(type=openapi.TYPE_STRING),
                        'name': openapi.Schema(type=openapi.TYPE_STRING),
                        'expires_at': openapi.Schema(type=openapi.TYPE_STRING),
                    }
                )
            ),
            400: "Bad Request - Token required"
        },
        tags=['Access Requests']
    )
    def get(self, request):
        token = request.query_params.get('token')
        
        if not token:
            return Response(
                {"error": "Token is required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            access_request = UserAccessRequest.objects.get(
                invitation_token=token,
                status='approved'
            )
            
            return Response({
                'valid': access_request.is_invitation_valid(),
                'email': access_request.email,
                'name': f"{access_request.first_name} {access_request.last_name}",
                'expires_at': access_request.invitation_expires_at,
                'message': 'Invitation is valid' if access_request.is_invitation_valid() else 'Invitation has expired'
            })
            
        except UserAccessRequest.DoesNotExist:
            return Response({
                'valid': False,
                'message': 'Invalid invitation token'
            })