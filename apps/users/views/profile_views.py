# apps/users/views/profile_views.py
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from apps.users.models import User, UserProfile
from apps.users.serializers import (
    UserSerializer,
    UserProfileSerializer,
    UserWithProfileSerializer
)

class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    User Profile Management
    
    Retrieve or update the current user's profile information.
    """
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return UserWithProfileSerializer
        return UserWithProfileSerializer
    
    def get_object(self):
        return self.request.user
    
    @swagger_auto_schema(
        operation_summary="Get user profile",
        operation_description="Retrieve the current authenticated user's profile with extended information",
        responses={
            200: UserWithProfileSerializer,
            401: "Unauthorized - Invalid or missing token"
        },
        tags=['User Profile']
    )
    def get(self, request, *args, **kwargs):
        return super().get(request, *args, **kwargs)
    
    @swagger_auto_schema(
        operation_summary="Update user profile",
        operation_description="Update the current authenticated user's profile",
        request_body=UserWithProfileSerializer,
        responses={
            200: UserWithProfileSerializer,
            400: "Bad Request - Invalid data",
            401: "Unauthorized - Invalid or missing token"
        },
        tags=['User Profile']
    )
    def put(self, request, *args, **kwargs):
        user = self.get_object()
        
        # Update user fields
        user_serializer = UserSerializer(
            user, 
            data=request.data, 
            partial=True,
            context={'request': request}
        )
        
        # Update profile fields
        profile_serializer = UserProfileSerializer(
            user.profile,
            data=request.data,
            partial=True,
            context={'request': request}
        )
        
        if user_serializer.is_valid() and profile_serializer.is_valid():
            user_serializer.save()
            profile_serializer.save()
            
            # Return updated user with profile
            return Response(
                UserWithProfileSerializer(user, context={'request': request}).data,
                status=status.HTTP_200_OK
            )
        
        # Combine errors
        errors = {}
        if not user_serializer.is_valid():
            errors.update(user_serializer.errors)
        if not profile_serializer.is_valid():
            errors.update(profile_serializer.errors)
        
        return Response(errors, status=status.HTTP_400_BAD_REQUEST)
    
    @swagger_auto_schema(
        operation_summary="Partially update user profile",
        operation_description="Partially update the current authenticated user's profile",
        request_body=UserWithProfileSerializer,
        responses={
            200: UserWithProfileSerializer,
            400: "Bad Request - Invalid data",
            401: "Unauthorized - Invalid or missing token"
        },
        tags=['User Profile']
    )
    def patch(self, request, *args, **kwargs):
        return self.put(request, *args, **kwargs)