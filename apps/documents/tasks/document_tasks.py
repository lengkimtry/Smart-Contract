from celery import shared_task
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)

@shared_task
def process_document_task(document_id: str):
    """
    Process uploaded document: extract text, create embeddings, etc.
    """
    from apps.documents.models import Document, DocumentMetadata
    from apps.documents.parsers import DocumentParser
    from apps.ai.services import get_gemini_client
    
    try:
        document = Document.objects.get(id=document_id)
        document.status = 'processing'
        document.save(update_fields=['status'])
        
        logger.info(f"Processing document: {document.title}")
        
        # Step 1: Extract text from file
        parser_result = DocumentParser.parse(
            document.original_file.path,
            document.get_file_extension()
        )
        
        if parser_result['success']:
            document.extracted_text = parser_result['content']
            
            # Step 2: Generate summary using AI
            ai_client = get_gemini_client()
            if document.extracted_text:
                summary = ai_client.summarize_document(
                    document.extracted_text[:10000],  # Limit text length
                    max_length=200
                )
                document.summary = summary
            
            # Step 3: Create metadata
            metadata, _ = DocumentMetadata.objects.update_or_create(
                document=document,
                defaults={
                    'extracted_data': parser_result.get('metadata', {}),
                    'processing_time': None,  # Will be calculated
                }
            )
            
            # Step 4: Create embeddings (optional - implement later)
            # document.is_embedded = True
            # document.embedding_updated_at = timezone.now()
        
        # Update document status
        document.status = 'processed'
        document.processed_at = timezone.now()
        document.save()
        
        logger.info(f"Document processed successfully: {document.title}")
        
        return {
            'success': True,
            'document_id': document_id,
            'text_length': len(document.extracted_text),
            'has_summary': bool(document.summary),
        }
        
    except Exception as e:
        logger.error(f"Error processing document {document_id}: {str(e)}")
        
        # Update document status to failed
        Document.objects.filter(id=document_id).update(status='failed')
        
        return {
            'success': False,
            'document_id': document_id,
            'error': str(e)
        }