# apps/core/services/contract_search_service.py
"""
RAG-based search service for finding contracts and client information.
Uses semantic search to help users quickly find contracts and update client info.
"""
from typing import List, Dict, Any, Optional
from django.db.models import Q
from apps.documents.models import GeneratedContract
from apps.core.models import Client
import logging

logger = logging.getLogger(__name__)


class ContractSearchService:
    """
    Service for searching contracts and client information.
    Implements RAG (Retrieval-Augmented Generation) capabilities.
    """
    
    def __init__(self, organization):
        self.organization = organization
    
    def search_contracts(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
        limit: int = 20
    ) -> List[GeneratedContract]:
        """
        Search contracts using natural language query.
        
        Args:
            query: Search query (client name, property address, contract type, etc.)
            filters: Additional filters (status, date_range, etc.)
            limit: Maximum results to return
        
        Returns:
            List of matching contracts
        """
        contracts = GeneratedContract.objects.filter(
            organization=self.organization,
            is_searchable=True
        )
        
        # Apply filters
        if filters:
            if 'status' in filters:
                contracts = contracts.filter(status=filters['status'])
            
            if 'client_id' in filters:
                contracts = contracts.filter(client_id=filters['client_id'])
            
            if 'template_id' in filters:
                contracts = contracts.filter(template_id=filters['template_id'])
            
            if 'date_from' in filters:
                contracts = contracts.filter(contract_date__gte=filters['date_from'])
            
            if 'date_to' in filters:
                contracts = contracts.filter(contract_date__lte=filters['date_to'])
            
            if 'min_amount' in filters:
                contracts = contracts.filter(contract_amount__gte=filters['min_amount'])
            
            if 'max_amount' in filters:
                contracts = contracts.filter(contract_amount__lte=filters['max_amount'])
            
            if 'property_address' in filters:
                contracts = contracts.filter(property_address__icontains=filters['property_address'])
        
        # Text search in multiple fields
        if query:
            contracts = contracts.filter(
                Q(title__icontains=query) |
                Q(property_address__icontains=query) |
                Q(client__first_name__icontains=query) |
                Q(client__last_name__icontains=query) |
                Q(client__email__icontains=query) |
                Q(content__icontains=query) |
                Q(notes__icontains=query) |
                Q(search_keywords__contains=[query])
            )
        
        # Order by relevance (most recent first)
        contracts = contracts.order_by('-generated_at')
        
        return contracts[:limit]
    
    def search_contracts_by_client(
        self,
        client_name: str = None,
        client_email: str = None,
        client_phone: str = None,
        limit: int = 20
    ) -> List[GeneratedContract]:
        """
        Search contracts by client information.
        """
        contracts = GeneratedContract.objects.filter(
            organization=self.organization
        )
        
        if client_name:
            contracts = contracts.filter(
                Q(client__first_name__icontains=client_name) |
                Q(client__last_name__icontains=client_name)
            )
        
        if client_email:
            contracts = contracts.filter(client__email__iexact=client_email)
        
        if client_phone:
            contracts = contracts.filter(
                Q(client__phone__contains=client_phone) |
                Q(client__alternate_phone__contains=client_phone)
            )
        
        return contracts.order_by('-generated_at')[:limit]
    
    def search_contracts_by_property(
        self,
        address: str = None,
        city: str = None,
        state: str = None,
        postal_code: str = None,
        limit: int = 20
    ) -> List[GeneratedContract]:
        """
        Search contracts by property information.
        """
        contracts = GeneratedContract.objects.filter(
            organization=self.organization
        )
        
        if address:
            contracts = contracts.filter(property_address__icontains=address)
        
        if city:
            contracts = contracts.filter(property_details__city__iexact=city)
        
        if state:
            contracts = contracts.filter(property_details__state__iexact=state)
        
        if postal_code:
            contracts = contracts.filter(property_details__postal_code=postal_code)
        
        return contracts.order_by('-generated_at')[:limit]
    
    def get_contract_analytics(self) -> Dict[str, Any]:
        """
        Get analytics about contracts for the organization.
        """
        contracts = GeneratedContract.objects.filter(organization=self.organization)
        
        return {
            'total_contracts': contracts.count(),
            'by_status': {
                status[0]: contracts.filter(status=status[0]).count()
                for status in GeneratedContract.STATUS_CHOICES
            },
            'this_month': contracts.filter(
                generated_at__month=self._current_month(),
                generated_at__year=self._current_year()
            ).count(),
            'by_template': self._get_contracts_by_template(),
            'total_value': self._get_total_contract_value(contracts),
        }
    
    def get_client_history(self, client_id: str) -> Dict[str, Any]:
        """
        Get complete history of a client including all contracts.
        """
        try:
            client = Client.objects.get(
                id=client_id,
                organization=self.organization
            )
        except Client.DoesNotExist:
            return {'error': 'Client not found'}
        
        contracts = GeneratedContract.objects.filter(
            client=client
        ).order_by('-generated_at')
        
        return {
            'client': {
                'id': str(client.id),
                'name': client.get_full_name(),
                'email': client.email,
                'phone': client.phone,
                'type': client.client_type,
                'created_at': client.created_at,
                'last_contract_date': client.last_contract_date,
            },
            'contracts': [
                {
                    'id': str(contract.id),
                    'title': contract.title or f"{contract.template.name if contract.template else 'Contract'}",
                    'status': contract.status,
                    'property_address': contract.property_address,
                    'amount': float(contract.contract_amount) if contract.contract_amount else None,
                    'generated_at': contract.generated_at,
                    'contract_date': contract.contract_date,
                }
                for contract in contracts
            ],
            'total_contracts': contracts.count(),
            'total_value': sum(
                float(c.contract_amount) for c in contracts 
                if c.contract_amount
            ),
        }
    
    def suggest_similar_contracts(
        self,
        contract_id: str,
        limit: int = 5
    ) -> List[GeneratedContract]:
        """
        Find similar contracts based on template, client type, and property details.
        Useful for finding comparable transactions.
        """
        try:
            contract = GeneratedContract.objects.get(
                id=contract_id,
                organization=self.organization
            )
        except GeneratedContract.DoesNotExist:
            return []
        
        similar = GeneratedContract.objects.filter(
            organization=self.organization
        ).exclude(id=contract_id)
        
        # Prioritize same template
        if contract.template:
            similar = similar.filter(template=contract.template)
        
        # Same status or nearby statuses
        similar = similar.filter(
            Q(status=contract.status) |
            Q(template__category=contract.template.category if contract.template else None)
        )
        
        # Similar price range (±20%)
        if contract.contract_amount:
            min_amount = contract.contract_amount * 0.8
            max_amount = contract.contract_amount * 1.2
            similar = similar.filter(
                contract_amount__gte=min_amount,
                contract_amount__lte=max_amount
            )
        
        return similar.order_by('-generated_at')[:limit]
    
    def _current_month(self):
        from datetime import datetime
        return datetime.now().month
    
    def _current_year(self):
        from datetime import datetime
        return datetime.now().year
    
    def _get_contracts_by_template(self):
        """Get contract count grouped by template"""
        from django.db.models import Count
        contracts = GeneratedContract.objects.filter(
            organization=self.organization
        ).values('template__name').annotate(count=Count('id'))
        
        return {item['template__name']: item['count'] for item in contracts}
    
    def _get_total_contract_value(self, queryset):
        """Calculate total value of contracts"""
        from django.db.models import Sum
        result = queryset.aggregate(total=Sum('contract_amount'))
        return float(result['total']) if result['total'] else 0


class ClientSearchService:
    """
    Service for searching and managing client information.
    """
    
    def __init__(self, organization):
        self.organization = organization
    
    def search_clients(
        self,
        query: str,
        filters: Optional[Dict[str, Any]] = None,
        limit: int = 20
    ) -> List[Client]:
        """
        Search clients with flexible criteria.
        """
        clients = Client.objects.filter(
            organization=self.organization,
            is_active=True
        )
        
        # Apply filters
        if filters:
            if 'client_type' in filters:
                clients = clients.filter(client_type=filters['client_type'])
            
            if 'city' in filters:
                clients = clients.filter(city__icontains=filters['city'])
            
            if 'state' in filters:
                clients = clients.filter(state__iexact=filters['state'])
            
            if 'source' in filters:
                clients = clients.filter(source=filters['source'])
            
            if 'tags' in filters:
                # Search in tags array
                for tag in filters['tags']:
                    clients = clients.filter(tags__contains=[tag])
        
        # Text search
        if query:
            clients = clients.filter(
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(email__icontains=query) |
                Q(phone__icontains=query) |
                Q(address_line1__icontains=query) |
                Q(city__icontains=query)
            )
        
        return clients.order_by('-created_at')[:limit]
    
    def get_clients_needing_update(self) -> List[Client]:
        """
        Find clients with incomplete information.
        """
        clients = Client.objects.filter(
            organization=self.organization,
            is_active=True
        )
        
        # Find clients missing critical info
        incomplete = clients.filter(
            Q(email='') |
            Q(phone='') |
            Q(address_line1='') |
            Q(city='') |
            Q(state='')
        )
        
        return incomplete.order_by('-created_at')
