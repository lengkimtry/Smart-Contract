from rest_framework import viewsets, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404

from apps.documents.models import GeneratedContract, ContractTemplate
from apps.documents.serializers import (
    GeneratedContractSerializer,
    ContractGenerationSerializer
)
from apps.documents.tasks.contract_tasks import generate_contract_task

class GeneratedContractViewSet(viewsets.ModelViewSet):
    """
    Generated contracts management
    """
    serializer_class = GeneratedContractSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        """Get contracts for current user"""
        # Handle swagger schema generation
        if getattr(self, 'swagger_fake_view', False):
            return GeneratedContract.objects.none()
        
        return GeneratedContract.objects.filter(user=self.request.user)
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def regenerate(self, request, pk=None):
        """Regenerate a contract"""
        contract = self.get_object()
        
        # Trigger regeneration
        generate_contract_task.delay(
            str(contract.template.id) if contract.template else None,
            contract.source_type,
            contract.source_data,
            contract.client_data,
            str(contract.id)  # Update existing contract
        )
        
        return Response(
            {"message": "Contract regeneration started"},
            status=status.HTTP_200_OK
        )
    
    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        """Update contract status"""
        contract = self.get_object()
        new_status = request.data.get('status')
        
        if new_status in dict(GeneratedContract.STATUS_CHOICES):
            contract.status = new_status
            contract.save(update_fields=['status'])
            
            return Response(
                {"message": f"Status updated to {new_status}"},
                status=status.HTTP_200_OK
            )
        
        return Response(
            {"error": "Invalid status"},
            status=status.HTTP_400_BAD_REQUEST
        )

class GenerateContractView(APIView):
    """
    Generate a new contract
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        serializer = ContractGenerationSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data = serializer.validated_data
        
        # Get template
        try:
            template = ContractTemplate.objects.get(
                id=data['template_id'],
                user=request.user
            )
        except ContractTemplate.DoesNotExist:
            return Response(
                {"error": "Template not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Create initial contract record
        contract = GeneratedContract.objects.create(
            user=request.user,
            template=template,
            source_type=data['source_type'],
            source_data=data.get('source_data', {}),
            client_data=data.get('client_data', {}),
            status='processing'
        )
        
        # Trigger async generation
        generate_contract_task.delay(
            str(template.id),
            data['source_type'],
            data.get('source_data', {}),
            data.get('client_data', {}),
            str(contract.id)
        )
        
        return Response(
            {
                "message": "Contract generation started",
                "contract_id": str(contract.id)
            },
            status=status.HTTP_202_ACCEPTED
        )

class ContractPreviewView(APIView):
    """
    Preview contract generation without saving
    """
    permission_classes = [permissions.IsAuthenticated]
    
    def post(self, request):
        template_id = request.data.get('template_id')
        client_data = request.data.get('client_data', {})
        
        if not template_id or not client_data:
            return Response(
                {"error": "Template ID and client data are required"},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            template = ContractTemplate.objects.get(
                id=template_id,
                user=request.user
            )
        except ContractTemplate.DoesNotExist:
            return Response(
                {"error": "Template not found"},
                status=status.HTTP_404_NOT_FOUND
            )
        
        # Generate preview (simple variable substitution)
        preview_content = template.content
        
        # Replace variables
        for variable in template.get_variable_list():
            value = client_data.get(variable, f'[{variable}]')
            # Replace all patterns
            patterns = [f'{{{{{variable}}}}}', f'[{variable.upper()}]', f'${variable}']
            for pattern in patterns:
                preview_content = preview_content.replace(pattern, str(value))
        
        return Response(
            {
                "preview": preview_content,
                "variables_found": template.get_variable_list(),
                "variables_provided": list(client_data.keys())
            },
            status=status.HTTP_200_OK
        )