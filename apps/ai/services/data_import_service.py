# apps/core/services/data_import_service.py
"""
Service for importing client data from various sources:
- Excel files
- CSV files
- Google Sheets
- External databases
"""
import pandas as pd
from typing import Dict, List, Any, Optional
from django.core.exceptions import ValidationError
from apps.core.models import Client, DataSource, Organization
import logging

logger = logging.getLogger(__name__)


class DataImportService:
    """Handle data import from various sources"""
    
    def __init__(self, organization: Organization):
        self.organization = organization
    
    def import_from_excel(
        self,
        file_path: str,
        field_mapping: Dict[str, str],
        sheet_name: str = None,
        header_row: int = 0,
        created_by_user = None
    ) -> Dict[str, Any]:
        """
        Import client data from Excel file.
        
        Args:
            file_path: Path to Excel file
            field_mapping: Dict mapping Excel columns to Client model fields
            sheet_name: Name of sheet to read (None = first sheet)
            header_row: Row index for headers (0-based)
            created_by_user: User creating the import
        
        Returns:
            Dict with import results: {
                'success': int,
                'failed': int,
                'errors': List[dict],
                'clients': List[Client]
            }
        """
        try:
            # Read Excel file
            df = pd.read_excel(file_path, sheet_name=sheet_name, header=header_row)
            
            # Remove empty rows
            df = df.dropna(how='all')
            
            results = {
                'success': 0,
                'failed': 0,
                'errors': [],
                'clients': []
            }
            
            for index, row in df.iterrows():
                try:
                    client_data = self._map_row_to_client(row, field_mapping)
                    client = self._create_or_update_client(
                        client_data,
                        source='excel',
                        source_reference=file_path,
                        created_by=created_by_user
                    )
                    results['clients'].append(client)
                    results['success'] += 1
                    
                except Exception as e:
                    results['failed'] += 1
                    results['errors'].append({
                        'row': index + header_row + 1,
                        'error': str(e),
                        'data': row.to_dict()
                    })
                    logger.error(f"Failed to import row {index}: {e}")
            
            return results
            
        except Exception as e:
            logger.error(f"Failed to read Excel file: {e}")
            raise ValidationError(f"Failed to import Excel file: {str(e)}")
    
    def import_from_csv(
        self,
        file_path: str,
        field_mapping: Dict[str, str],
        delimiter: str = ',',
        created_by_user = None
    ) -> Dict[str, Any]:
        """
        Import client data from CSV file.
        
        Similar to import_from_excel but for CSV files.
        """
        try:
            df = pd.read_csv(file_path, delimiter=delimiter)
            df = df.dropna(how='all')
            
            results = {
                'success': 0,
                'failed': 0,
                'errors': [],
                'clients': []
            }
            
            for index, row in df.iterrows():
                try:
                    client_data = self._map_row_to_client(row, field_mapping)
                    client = self._create_or_update_client(
                        client_data,
                        source='excel',  # Using excel as generic for CSV too
                        source_reference=file_path,
                        created_by=created_by_user
                    )
                    results['clients'].append(client)
                    results['success'] += 1
                    
                except Exception as e:
                    results['failed'] += 1
                    results['errors'].append({
                        'row': index + 2,  # +2 for header + 0-based index
                        'error': str(e),
                        'data': row.to_dict()
                    })
            
            return results
            
        except Exception as e:
            raise ValidationError(f"Failed to import CSV file: {str(e)}")
    
    def import_from_google_sheets(
        self,
        spreadsheet_id: str,
        sheet_name: str,
        field_mapping: Dict[str, str],
        range_notation: str = None,
        google_credentials = None,
        created_by_user = None
    ) -> Dict[str, Any]:
        """
        Import client data from Google Sheets.
        
        Requires google-auth and gspread libraries.
        """
        try:
            import gspread
            from google.oauth2.credentials import Credentials
            
            # Authenticate
            gc = gspread.authorize(google_credentials)
            
            # Open spreadsheet
            spreadsheet = gc.open_by_key(spreadsheet_id)
            worksheet = spreadsheet.worksheet(sheet_name)
            
            # Get data
            if range_notation:
                data = worksheet.get(range_notation)
            else:
                data = worksheet.get_all_records()
            
            # Convert to DataFrame for consistent processing
            df = pd.DataFrame(data)
            
            results = {
                'success': 0,
                'failed': 0,
                'errors': [],
                'clients': []
            }
            
            for index, row in df.iterrows():
                try:
                    client_data = self._map_row_to_client(row, field_mapping)
                    client = self._create_or_update_client(
                        client_data,
                        source='google_drive',
                        source_reference=f"{spreadsheet_id}/{sheet_name}",
                        created_by=created_by_user
                    )
                    results['clients'].append(client)
                    results['success'] += 1
                    
                except Exception as e:
                    results['failed'] += 1
                    results['errors'].append({
                        'row': index + 2,
                        'error': str(e)
                    })
            
            return results
            
        except Exception as e:
            raise ValidationError(f"Failed to import from Google Sheets: {str(e)}")
    
    def import_from_datasource(
        self,
        datasource: DataSource,
        created_by_user = None
    ) -> Dict[str, Any]:
        """
        Import data using a configured DataSource.
        """
        if datasource.organization != self.organization:
            raise ValidationError("DataSource does not belong to this organization")
        
        if datasource.source_type == 'excel' or datasource.source_type == 'csv':
            file_path = datasource.configuration.get('file_path')
            if datasource.source_type == 'excel':
                sheet_name = datasource.configuration.get('sheet_name')
                header_row = datasource.configuration.get('header_row', 0)
                return self.import_from_excel(
                    file_path,
                    datasource.field_mapping,
                    sheet_name,
                    header_row,
                    created_by_user
                )
            else:
                delimiter = datasource.configuration.get('delimiter', ',')
                return self.import_from_csv(
                    file_path,
                    datasource.field_mapping,
                    delimiter,
                    created_by_user
                )
        
        elif datasource.source_type == 'google_sheets':
            return self.import_from_google_sheets(
                datasource.configuration.get('spreadsheet_id'),
                datasource.configuration.get('sheet_name'),
                datasource.field_mapping,
                datasource.configuration.get('range'),
                None,  # TODO: Get Google credentials
                created_by_user
            )
        
        else:
            raise ValidationError(f"Unsupported datasource type: {datasource.source_type}")
    
    def _map_row_to_client(self, row: pd.Series, field_mapping: Dict[str, str]) -> Dict[str, Any]:
        """
        Map a data row to Client model fields using field_mapping.
        
        Args:
            row: Pandas Series representing a row
            field_mapping: Dict mapping source column names to Client fields
        
        Returns:
            Dict with Client model fields
        """
        client_data = {}
        
        for source_field, client_field in field_mapping.items():
            if source_field in row and pd.notna(row[source_field]):
                value = row[source_field]
                
                # Handle special field types
                if client_field in ['additional_data', 'tags']:
                    # Store in additional_data if not a direct field
                    if 'additional_data' not in client_data:
                        client_data['additional_data'] = {}
                    client_data['additional_data'][source_field] = value
                else:
                    client_data[client_field] = str(value).strip()
        
        return client_data
    
    def _create_or_update_client(
        self,
        client_data: Dict[str, Any],
        source: str,
        source_reference: str,
        created_by = None
    ) -> Client:
        """
        Create or update a client record.
        
        If a client with the same email exists, update it.
        Otherwise, create a new client.
        """
        email = client_data.get('email')
        
        if not email:
            raise ValidationError("Email is required for client import")
        
        # Ensure required fields
        if 'first_name' not in client_data or 'last_name' not in client_data:
            raise ValidationError("First name and last name are required")
        
        # Set defaults
        if 'client_type' not in client_data:
            client_data['client_type'] = 'other'
        
        # Try to find existing client
        try:
            client = Client.objects.get(
                organization=self.organization,
                email=email
            )
            # Update existing client
            for field, value in client_data.items():
                if field != 'additional_data':
                    setattr(client, field, value)
                else:
                    # Merge additional_data
                    client.additional_data.update(value)
            
            client.source = source
            client.source_reference = source_reference
            client.save()
            
        except Client.DoesNotExist:
            # Create new client
            client = Client.objects.create(
                organization=self.organization,
                source=source,
                source_reference=source_reference,
                created_by=created_by,
                **client_data
            )
        
        return client
    
    def search_clients(
        self,
        query: str,
        client_type: Optional[str] = None,
        limit: int = 20
    ) -> List[Client]:
        """
        Search for clients by name, email, or phone.
        Used for quick client lookup when generating contracts.
        """
        clients = Client.objects.filter(
            organization=self.organization,
            is_active=True
        )
        
        if client_type:
            clients = clients.filter(client_type=client_type)
        
        # Search in name, email, phone
        if query:
            from django.db.models import Q
            clients = clients.filter(
                Q(first_name__icontains=query) |
                Q(last_name__icontains=query) |
                Q(email__icontains=query) |
                Q(phone__icontains=query)
            )
        
        return clients[:limit]
    
    def get_client_data_for_contract(self, client: Client) -> Dict[str, Any]:
        """
        Format client data for contract generation.
        Returns a dict with all client information formatted for template substitution.
        """
        data = {
            'client_full_name': client.get_full_name(),
            'client_first_name': client.first_name,
            'client_last_name': client.last_name,
            'client_middle_name': client.middle_name,
            'client_email': client.email,
            'client_phone': client.phone,
            'client_alternate_phone': client.alternate_phone,
            'client_address': f"{client.address_line1} {client.address_line2}".strip(),
            'client_address_line1': client.address_line1,
            'client_address_line2': client.address_line2,
            'client_city': client.city,
            'client_state': client.state,
            'client_postal_code': client.postal_code,
            'client_country': client.country,
            'client_type': client.get_client_type_display(),
            'client_id_type': client.get_id_type_display() if client.id_type else '',
            'client_id_number': client.id_number,
        }
        
        # Add any additional data
        if client.additional_data:
            for key, value in client.additional_data.items():
                data[f'client_{key.lower().replace(" ", "_")}'] = value
        
        return data
