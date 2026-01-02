from celery import shared_task
import logging

logger = logging.getLogger(__name__)

@shared_task
def generate_contract_task(template_id, source_type, source_data, client_data, contract_id=None):
    """
    Generate contract from template and data
    """
    from apps.documents.models import ContractTemplate, GeneratedContract
    from apps.ai.services import get_gemini_client
    
    try:
        template = ContractTemplate.objects.get(id=template_id)
        
        # Get AI client
        ai_client = get_gemini_client()
        
        # Generate contract using AI
        result = ai_client.generate_contract(
            template=template.content,
            client_data=client_data or source_data,
            context={'source_type': source_type}
        )
        
        if contract_id:
            # Update existing contract
            contract = GeneratedContract.objects.get(id=contract_id)
            contract.content = result['content']
            contract.variables_used = result.get('variables_used', [])
            contract.placeholders_missing = result.get('placeholders_missing', [])
            contract.status = 'generated'
            contract.save()
        else:
            # Create new contract
            contract = GeneratedContract.objects.create(
                template=template,
                source_type=source_type,
                source_data=source_data,
                client_data=client_data,
                content=result['content'],
                variables_used=result.get('variables_used', []),
                placeholders_missing=result.get('placeholders_missing', []),
                status='generated'
            )
        
        # Increment template usage
        template.increment_usage()
        
        logger.info(f"Contract generated successfully: {contract.id}")
        
        return {
            'success': True,
            'contract_id': str(contract.id),
            'template_used': template.name,
        }
        
    except Exception as e:
        logger.error(f"Error generating contract: {str(e)}")
        
        if contract_id:
            GeneratedContract.objects.filter(id=contract_id).update(status='failed')
        
        return {
            'success': False,
            'error': str(e)
        }