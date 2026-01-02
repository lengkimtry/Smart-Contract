import logging
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class ContractGeneratorService:
    """
    Service for generating contract content using AI and templates.
    
    This service handles the core business logic for contract generation:
    
    1. Template Processing: Takes contract templates with placeholders
    2. Variable Extraction: Identifies all variables in templates
    3. Data Substitution: Replaces placeholders with actual client data
    4. Validation: Ensures all required data is provided
    
    Supported Variable Formats:
        - {{variable}}    : Double curly braces (Jinja2-style)
        - [VARIABLE]      : Square brackets with uppercase
        - $variable       : Dollar sign prefix
        - {variable}      : Single curly braces
    
    Example Usage:
        template = "NDA between {{company}} and {{client}}"
        client_data = {"company": "TechCorp", "client": "John Doe"}
        
        result = ContractGeneratorService.generate_from_template(
            template, client_data
        )
        # Result: "NDA between TechCorp and John Doe"
    """
    
    @staticmethod
    def generate_from_template(
        template_content: str,
        client_data: Dict[str, Any],
        source_data: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Generate contract content from template and data
        
        This is the main method for contract generation. It takes a template
        with placeholders and replaces them with actual data.
        
        Args:
            template_content: The contract template content with placeholders
                             e.g., "Agreement between {{party1}} and {{party2}}"
            client_data: Client information for variable substitution
                        e.g., {"party1": "Company A", "party2": "Company B"}
            source_data: Additional source data (optional)
                        Can include metadata or supplementary information
            
        Returns:
            Generated contract content with all variables replaced
            
        Raises:
            Exception: If there's an error during generation
            
        Example:
            >>> template = "Client: {{name}}, Email: {{email}}"
            >>> data = {"name": "John", "email": "john@example.com"}
            >>> ContractGeneratorService.generate_from_template(template, data)
            'Client: John, Email: john@example.com'
        """
        try:
            generated_content = template_content
            
            # Simple variable substitution
            for key, value in client_data.items():
                patterns = [
                    f'{{{{{key}}}}}',  # {{variable}}
                    f'[{key.upper()}]',  # [VARIABLE]
                    f'${key}',  # $variable
                    f'{{{key}}}'  # {variable}
                ]
                for pattern in patterns:
                    generated_content = generated_content.replace(pattern, str(value))
            
            # Process source data if provided
            if source_data:
                for key, value in source_data.items():
                    patterns = [
                        f'{{{{{key}}}}}',
                        f'[{key.upper()}]',
                        f'${key}',
                        f'{{{key}}}'
                    ]
                    for pattern in patterns:
                        generated_content = generated_content.replace(pattern, str(value))
            
            return generated_content
            
        except Exception as e:
            logger.error(f"Error generating contract: {str(e)}")
            raise
    
    @staticmethod
    def extract_variables(template_content: str) -> list:
        """
        Extract variable names from template
        
        Scans the template content and identifies all placeholders,
        supporting multiple formats. Returns unique variable names.
        
        Args:
            template_content: The template content to scan
            
        Returns:
            Sorted list of unique variable names found in the template
            
        Example:
            >>> template = "{{name}} works at [COMPANY] earning $salary"
            >>> ContractGeneratorService.extract_variables(template)
            ['COMPANY', 'name', 'salary']
        """
        import re
        
        variables = set()
        
        # Find {{variable}} patterns
        variables.update(re.findall(r'\{\{(\w+)\}\}', template_content))
        
        # Find [VARIABLE] patterns
        variables.update(re.findall(r'\[([A-Z_]+)\]', template_content))
        
        # Find $variable patterns
        variables.update(re.findall(r'\$(\w+)', template_content))
        
        # Find {variable} patterns
        variables.update(re.findall(r'\{(\w+)\}', template_content))
        
        return sorted(list(variables))
    
    @staticmethod
    def validate_required_fields(
        required_fields: list,
        provided_data: Dict[str, Any]
    ) -> tuple[bool, list]:
        """
        Validate that all required fields are provided
        
        Checks if the provided data contains all required fields
        and that they have non-empty values.
        
        Args:
            required_fields: List of required field names
            provided_data: Data provided by user
            
        Returns:
            Tuple of (is_valid, missing_fields) where:
                - is_valid: True if all required fields are present
                - missing_fields: List of missing field names
                
        Example:
            >>> required = ["name", "email", "date"]
            >>> data = {"name": "John", "email": "john@example.com"}
            >>> is_valid, missing = ContractGeneratorService.validate_required_fields(required, data)
            >>> print(is_valid, missing)
            False ['date']
        """
        missing_fields = [
            field for field in required_fields 
            if field not in provided_data or not provided_data[field]
        ]
        
        return len(missing_fields) == 0, missing_fields
