# Quick Start Guide - Real Estate Contract System

## Overview

This system helps real estate companies automate contract generation for their clients by:
1. Storing client information (buyers, sellers, tenants)
2. Creating reusable contract templates
3. Importing client data from Excel/Google Drive
4. Generating contracts with one click
5. Searching contracts using RAG

---

## Installation

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Database

Edit `contractai/settings.py` if needed (default is SQLite for development):

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}
```

### 3. Run Migrations

```bash
python manage.py makemigrations
python manage.py migrate
```

### 4. Create Superuser

```bash
python manage.py createsuperuser
# Enter email: admin@example.com
# Enter password: (your password)
```

### 5. Start Server

```bash
python manage.py runserver
```

Visit:
- Django Admin: http://localhost:8000/admin/
- API Swagger: http://localhost:8000/api/swagger/

---

## Initial Setup

### Step 1: Create Your Organization

1. Go to http://localhost:8000/admin/
2. Log in with superuser credentials
3. Navigate to **Core → Organizations**
4. Click **Add Organization**
5. Fill in:
   - Name: Your Company Name (e.g., "Sunset Realty")
   - Email: company@example.com
   - Subscription Plan: Professional
   - Max Users: 10
   - Max Templates: 50
   - Max Contracts Per Month: 500
6. Save

### Step 2: Link User to Organization

1. Go to **Core → Organization Members**
2. Click **Add Organization Member**
3. Select:
   - Organization: Your organization
   - User: Your superuser
   - Role: Owner
4. Save

Now your user can access all organization features!

---

## Create Your First Template

### Via Django Admin

1. Go to **Documents → Contract Templates**
2. Click **Add Contract Template**
3. Fill in:

**Name**: Residential Purchase Agreement

**Category**: Purchase

**Organization**: Select your organization

**Description**: Standard residential property purchase agreement

**Content**: (Copy this template)

```
RESIDENTIAL PURCHASE AGREEMENT

This Purchase Agreement is made on {{contract_date}} between:

BUYER:
Name: {{client_full_name}}
Email: {{client_email}}
Phone: {{client_phone}}
Address: {{client_address}}

SELLER:
Name: {{seller_name}}

PROPERTY:
Address: {{property_address}}
Legal Description: {{property_legal_description}}

PURCHASE PRICE: ${{purchase_price}}
EARNEST MONEY: ${{earnest_money}}
CLOSING DATE: {{closing_date}}

TERMS:
{{additional_terms}}

BUYER SIGNATURE: _________________________
Date: ______________

SELLER SIGNATURE: _________________________
Date: ______________
```

4. Save

---

## Add Clients

### Option 1: Manually via Admin

1. Go to **Core → Clients**
2. Click **Add Client**
3. Fill in:
   - Organization: Your organization
   - Client Type: Buyer
   - First Name: John
   - Last Name: Doe
   - Email: john.doe@example.com
   - Phone: (555) 123-4567
   - Address Line 1: 123 Main Street
   - City: Los Angeles
   - State: CA
   - Postal Code: 90001
4. Save

### Option 2: Import from Excel

**Prepare Excel file** (e.g., `clients.xlsx`):

| First Name | Last Name | Email | Phone | Address | City | State | Zip | Client Type |
|------------|-----------|-------|-------|---------|------|-------|-----|-------------|
| Jane | Smith | jane@email.com | 555-234-5678 | 456 Oak St | LA | CA | 90002 | Seller |
| Bob | Johnson | bob@email.com | 555-345-6789 | 789 Pine Ave | LA | CA | 90003 | Buyer |

**Import using Django Shell**:

```bash
python manage.py shell
```

```python
from apps.core.services.data_import_service import DataImportService
from apps.core.models import Organization

# Get your organization
org = Organization.objects.get(name="Your Company Name")

# Create import service
service = DataImportService(org)

# Define field mapping
field_mapping = {
    'First Name': 'first_name',
    'Last Name': 'last_name',
    'Email': 'email',
    'Phone': 'phone',
    'Address': 'address_line1',
    'City': 'city',
    'State': 'state',
    'Zip': 'postal_code',
    'Client Type': 'client_type',
}

# Import
results = service.import_from_excel(
    file_path='path/to/clients.xlsx',
    field_mapping=field_mapping
)

print(f"Success: {results['success']}")
print(f"Failed: {results['failed']}")
if results['errors']:
    print("Errors:", results['errors'])
```

---

## Generate Your First Contract

### Using Django Shell

```bash
python manage.py shell
```

```python
from apps.documents.models import ContractTemplate, GeneratedContract
from apps.core.models import Client, Organization
from apps.core.services.data_import_service import DataImportService
from datetime import date, timedelta

# Get data
org = Organization.objects.get(name="Your Company Name")
template = ContractTemplate.objects.get(name="Residential Purchase Agreement")
client = Client.objects.get(email="john.doe@example.com")

# Get client data formatted for contract
service = DataImportService(org)
client_data = service.get_client_data_for_contract(client)

# Add property and transaction details
full_data = {
    **client_data,
    'contract_date': date.today().strftime('%B %d, %Y'),
    'seller_name': 'ABC Realty LLC',
    'property_address': '555 Dream Home Lane, Los Angeles, CA 90001',
    'property_legal_description': 'Lot 42, Block 5, Sunset Hills',
    'purchase_price': '450,000',
    'earnest_money': '15,000',
    'closing_date': (date.today() + timedelta(days=45)).strftime('%B %d, %Y'),
    'additional_terms': 'Subject to home inspection and financing approval.',
}

# Generate contract by replacing placeholders
content = template.content
for key, value in full_data.items():
    placeholder = '{{' + key + '}}'
    content = content.replace(placeholder, str(value))

# Create GeneratedContract
contract = GeneratedContract.objects.create(
    organization=org,
    template=template,
    client=client,
    source_type='client_search',
    source_data={'method': 'client_search'},
    client_data=full_data,
    content=content,
    title=f"Purchase Agreement - {client.get_full_name()}",
    property_address=full_data['property_address'],
    contract_amount=450000.00,
    contract_date=date.today(),
    status='generated',
)

print(f"✅ Contract created: {contract.id}")
print(f"Title: {contract.title}")
print("\n--- Generated Content ---")
print(content)
```

---

## Search Contracts

### Using Django Shell

```python
from apps.core.services.contract_search_service import ContractSearchService
from apps.core.models import Organization

org = Organization.objects.get(name="Your Company Name")
search_service = ContractSearchService(org)

# Search by client name
results = search_service.search_contracts(query="John Doe")
print(f"Found {len(results)} contracts for John Doe")
for contract in results:
    print(f"  - {contract.title} | {contract.status} | ${contract.contract_amount}")

# Search by property address
results = search_service.search_contracts(query="Dream Home")
print(f"\nFound {len(results)} contracts for 'Dream Home'")

# Get analytics
analytics = search_service.get_contract_analytics()
print(f"\n📊 Analytics:")
print(f"Total Contracts: {analytics['total_contracts']}")
print(f"This Month: {analytics['this_month']}")
print(f"Total Value: ${analytics['total_value']:,.2f}")
```

---

## Search Clients

```python
from apps.core.services.data_import_service import DataImportService
from apps.core.models import Organization

org = Organization.objects.get(name="Your Company Name")
service = DataImportService(org)

# Search by name
clients = service.search_clients(query="John")
print(f"Found {len(clients)} clients")
for client in clients:
    print(f"  - {client.get_full_name()} ({client.email}) - {client.client_type}")

# Search buyers only
buyers = service.search_clients(query="", client_type="buyer")
print(f"\nTotal Buyers: {len(buyers)}")
```

---

## View Client History

```python
from apps.core.services.contract_search_service import ContractSearchService

client = Client.objects.get(email="john.doe@example.com")
history = search_service.get_client_history(str(client.id))

print(f"Client: {history['client']['name']}")
print(f"Email: {history['client']['email']}")
print(f"Total Contracts: {history['total_contracts']}")
print(f"Total Value: ${history['total_value']:,.2f}")

print("\nContract History:")
for contract in history['contracts']:
    print(f"  {contract['generated_at'].strftime('%Y-%m-%d')} - {contract['title']}")
    print(f"    Status: {contract['status']}")
    print(f"    Amount: ${contract['amount']}")
    print()
```

---

## Next Steps

### 1. Create More Templates

Add templates for:
- Lease Agreements
- Rental Agreements
- Listing Agreements
- Seller Agency Agreements
- Property Disclosures

### 2. Import More Clients

Import your existing client database from Excel or CSV files.

### 3. Build API Endpoints

Create REST API endpoints for:
- Client CRUD
- Template CRUD
- Contract generation
- Search functionality

### 4. Add Authentication

Implement JWT authentication for API access.

### 5. Create Frontend

Build a web interface for:
- Client management
- Template creation
- Contract generation
- Search and reporting

### 6. Add Features

- PDF/DOCX export
- Email notifications
- E-signature integration
- Calendar integration
- Mobile app

---

## Common Tasks

### Add a New User to Organization

```python
from apps.users.models import User
from apps.core.models import OrganizationMember, Organization

org = Organization.objects.get(name="Your Company Name")

# Create user
user = User.objects.create_user(
    email="newstaff@company.com",
    password="SecurePassword123!",
    first_name="New",
    last_name="Staff"
)

# Add to organization
OrganizationMember.objects.create(
    organization=org,
    user=user,
    role="staff"  # or "manager", "admin"
)
```

### Update Client Information

```python
client = Client.objects.get(email="john.doe@example.com")
client.phone = "(555) 999-8888"
client.address_line1 = "789 New Address"
client.city = "Beverly Hills"
client.save()
```

### Change Contract Status

```python
contract = GeneratedContract.objects.get(id="contract-uuid-here")
contract.status = "sent_to_client"
from django.utils import timezone
contract.sent_at = timezone.now()
contract.save()
```

### Delete Old Contracts (Archive)

```python
# Archive contracts older than 2 years
from datetime import datetime, timedelta
two_years_ago = datetime.now() - timedelta(days=730)

old_contracts = GeneratedContract.objects.filter(
    organization=org,
    generated_at__lt=two_years_ago
)

for contract in old_contracts:
    contract.status = "archived"
    contract.save()

print(f"Archived {old_contracts.count()} contracts")
```

---

## Troubleshooting

### Issue: Can't create templates
**Solution**: Make sure your user is linked to organization via OrganizationMember with role="admin" or "manager"

### Issue: Clients not importing from Excel
**Solution**: 
- Check file path is correct
- Ensure pandas and openpyxl are installed: `pip install pandas openpyxl`
- Verify field_mapping matches Excel column names exactly

### Issue: Template variables not replaced
**Solution**: 
- Check placeholder format: `{{variable}}` (double curly braces)
- Ensure keys in client_data match placeholder names exactly
- Variables are case-sensitive

### Issue: Search returns no results
**Solution**:
- Verify you're searching within the correct organization
- Check that contracts have `is_searchable=True`
- Ensure data is actually in the database

---

## Support

For detailed documentation, see:
- [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture and design
- [USE_CASES.md](USE_CASES.md) - Complete use cases and workflows
- [TESTING_GUIDE.md](TESTING_GUIDE.md) - Step-by-step testing guide

---

## Development

### Run Tests
```bash
python manage.py test
```

### Create Migrations After Model Changes
```bash
python manage.py makemigrations
python manage.py migrate
```

### Access Django Shell
```bash
python manage.py shell
```

### Create Sample Data
```bash
python manage.py shell < scripts/create_sample_data.py
```

---

Enjoy your real estate contract management system! 🏠📄✨
