import logging
from typing import Dict, Any
from django.conf import settings

# Only import if API key is available
GEMINI_AVAILABLE = bool(getattr(settings, 'GEMINI_API_KEY', ''))

if GEMINI_AVAILABLE:
    try:
        import google.generativeai as genai
        genai.configure(api_key=settings.GEMINI_API_KEY)
    except Exception as e:
        GEMINI_AVAILABLE = False
        logging.warning(f"Gemini AI not available: {e}")

logger = logging.getLogger(__name__)

class GeminiClient:
    """
    Client for AI operations using Google Gemini API
    Falls back to simple text processing if API is not configured
    """
    
    def __init__(self):
        """Initialize the client"""
        self.ai_enabled = GEMINI_AVAILABLE
        
        if self.ai_enabled:
            try:
                self.model = genai.GenerativeModel('gemini-pro')
                logger.info("GeminiClient initialized with AI")
            except Exception as e:
                logger.error(f"Failed to initialize Gemini: {e}")
                self.ai_enabled = False
                logger.info("GeminiClient fallback to simple mode")
        else:
            logger.info("GeminiClient initialized in simple mode (no API key)")
    
    def summarize_document(self, text: str, max_length: int = 200) -> str:
        """
        Generate document summary using AI or simple truncation
        
        Args:
            text: Document text to summarize
            max_length: Maximum length of summary in words (for AI) or characters (for simple mode)
            
        Returns:
            Summary text
        """
        try:
            if not text:
                return ""
            
            if self.ai_enabled:
                # Use Gemini AI for intelligent summarization
                try:
                    prompt = f"""Summarize the following document in approximately {max_length} words. 
                    Focus on key points, parties involved, important dates, and main terms.
                    
                    Document:
                    {text[:8000]}
                    """
                    
                    response = self.model.generate_content(prompt)
                    summary = response.text.strip()
                    
                    logger.info(f"AI summary generated: {len(summary)} chars from {len(text)} chars")
                    return summary
                    
                except Exception as e:
                    logger.error(f"Gemini API error, falling back to simple mode: {e}")
                    # Fall through to simple mode
            
            # Simple truncation fallback
            summary = text[:max_length].strip()
            
            if len(text) > max_length:
                last_period = summary.rfind('.')
                if last_period > max_length * 0.7:
                    summary = summary[:last_period + 1]
                else:
                    summary += "..."
            
            logger.info(f"Simple summary generated: {len(summary)} chars from {len(text)} chars")
            return summary
            
        except Exception as e:
            logger.error(f"Error generating summary: {str(e)}")
            return ""
    
    def generate_contract(self, template: str, client_data: dict, context: dict = None) -> dict:
        """
        Generate contract from template
        
        Args:
            template: Contract template content
            client_data: Client data for variable substitution
            context: Additional context (optional)
            
        Returns:
            Dictionary with generated content and metadata
        """
        try:
            from .contract_generator import ContractGeneratorService
            
            # Extract variables
            all_variables = ContractGeneratorService.extract_variables(template)
            
            # Generate content using template service
            content = ContractGeneratorService.generate_from_template(
                template,
                client_data,
                context.get('source_data') if context else None
            )
            
            # Categorize variables
            variables_used = []
            placeholders_missing = []
            
            for var in all_variables:
                if var in client_data and client_data[var]:
                    variables_used.append(var)
                else:
                    placeholders_missing.append(var)
            
            # Optionally enhance with AI (if enabled)
            if self.ai_enabled and not placeholders_missing:
                try:
                    prompt = f"""Review and slightly improve this contract for clarity and professionalism.
                    Keep all the original information and structure. Only fix grammar and improve readability.
                    
                    Contract:
                    {content[:6000]}
                    """
                    
                    response = self.model.generate_content(prompt)
                    enhanced_content = response.text.strip()
                    
                    if enhanced_content and len(enhanced_content) > len(content) * 0.8:
                        content = enhanced_content
                        logger.info("Contract enhanced with AI")
                    
                except Exception as e:
                    logger.warning(f"AI enhancement failed, using template output: {e}")
            
            logger.info(f"Contract generated: {len(variables_used)} vars used, {len(placeholders_missing)} missing")
            
            return {
                'content': content,
                'variables_used': variables_used,
                'placeholders_missing': placeholders_missing
            }
            
        except Exception as e:
            logger.error(f"Error generating contract: {str(e)}")
            raise

def get_gemini_client():
    """
    Get Gemini client instance
    
    Returns:
        GeminiClient: Initialized client instance
    """
    return GeminiClient()