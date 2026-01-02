# apps/users/views/admin_views.py
from rest_framework import viewsets, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAdminUser
from django.utils import timezone
from drf_yasg.utils import swagger_auto_schema
from drf_yasg import openapi

from apps.users.models import UserAccessRequest
from apps.users.serializers import UserAccessRequestAdminSerializer
from apps.users.utils.email_utils import send_invitation_email, send_rejection_email

class UserAccessRequestAdminViewSet(viewsets.ModelViewSet):
    """
    Admin Management for Access Requests
    
    View and manage user access requests.
    """
    queryset = UserAccessRequest.objects.all()
    serializer_class = UserAccessRequestAdminSerializer
    permission_classes = [IsAdminUser]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ['email', 'first_name', 'last_name', 'company_name']
    ordering_fields = ['requested_at', 'reviewed_at']
    ordering = ['-requested_at']
    
    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """
        Approve an access request
        """
        access_request = self.get_object()
        
        if access_request.status != 'pending':
            return Response(
                {"error": "Request has already been processed"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update request status
        access_request.status = 'approved'
        access_request.reviewed_at = timezone.now()
        access_request.reviewed_by = request.user
        access_request.admin_notes = request.data.get('admin_notes', '')
        access_request.save()
        
        # Send invitation email
        send_invitation_email(access_request)
        
        return Response({
            "status": "approved",
            "message": "Request approved and invitation sent",
            "temporary_password": access_request.temporary_password,
            "invitation_token": access_request.invitation_token,
            "expires_at": access_request.invitation_expires_at
        })
    
    @action(detail=True, methods=['post'])
    def reject(self, request, pk=None):
        """
        Reject an access request
        """
        access_request = self.get_object()
        
        if access_request.status != 'pending':
            return Response(
                {"error": "Request has already been processed"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update request status
        access_request.status = 'rejected'
        access_request.reviewed_at = timezone.now()
        access_request.reviewed_by = request.user
        access_request.admin_notes = request.data.get('admin_notes', '')
        access_request.save()
        
        # Send rejection email
        send_rejection_email(access_request)
        
        return Response({
            "status": "rejected",
            "message": "Request rejected"
        })
    
    @action(detail=True, methods=['post'])
    def resend_invitation(self, request, pk=None):
        """
        Resend invitation email
        """
        access_request = self.get_object()
        
        if access_request.status != 'approved':
            return Response(
                {"error": "Only approved requests can have invitations resent"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Update expiration
        access_request.invitation_expires_at = timezone.now() + timezone.timedelta(days=7)
        access_request.save()
        
        # Resend email
        send_invitation_email(access_request)
        
        return Response({
            "message": "Invitation resent",
            "expires_at": access_request.invitation_expires_at
        })