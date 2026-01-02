from rest_framework import viewsets, permissions, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.db.models import Q

from apps.documents.models import ContractTemplate
from apps.documents.serializers import ContractTemplateSerializer

class ContractTemplateViewSet(viewsets.ModelViewSet):
    """
    Contract template management
    """
    serializer_class = ContractTemplateSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'is_active', 'is_system_template']
    search_fields = ['name', 'description', 'content']
    ordering_fields = ['created_at', 'updated_at', 'usage_count']
    ordering = ['-created_at']
    
    def get_queryset(self):
        """Get templates - organization templates and system templates"""
        # Handle swagger schema generation
        if getattr(self, 'swagger_fake_view', False):
            return ContractTemplate.objects.none()
        
        # Show organization's templates + system templates
        user_org = self.request.user.organization if hasattr(self.request.user, 'organization') else None
        if user_org:
            return ContractTemplate.objects.filter(
                Q(organization=user_org) | Q(is_system_template=True)
            ).distinct()
        return ContractTemplate.objects.filter(is_system_template=True)
    
    def perform_create(self, serializer):
        user_org = self.request.user.organization if hasattr(self.request.user, 'organization') else None
        serializer.save(created_by=self.request.user, organization=user_org)
    
    @action(detail=True, methods=['post'])
    def duplicate(self, request, pk=None):
        """Duplicate a template"""
        template = self.get_object()
        user_org = request.user.organization if hasattr(request.user, 'organization') else None
        
        # Create a copy
        new_template = ContractTemplate.objects.create(
            organization=user_org,
            created_by=request.user,
            name=f"{template.name} (Copy)",
            description=template.description,
            category=template.category,
            content=template.content,
            variables=template.variables,
            example_data=template.example_data,
            is_active=True,
            is_system_template=False
        )
        
        serializer = self.get_serializer(new_template)
        return Response(serializer.data, status=201)
    
    @action(detail=False, methods=['get'])
    def categories(self, request):
        """Get available template categories"""
        categories = [choice[0] for choice in ContractTemplate.CATEGORIES]
        return Response(categories)