from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import Document, DocumentMetadata

@receiver(post_save, sender=Document)
def create_document_metadata(sender, instance, created, **kwargs):
    """Create document metadata when document is created"""
    if created:
        DocumentMetadata.objects.create(document=instance)