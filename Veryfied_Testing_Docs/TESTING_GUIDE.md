# Testing Guide - Real Estate Contract Management System

## System Overview

This is a **B2B multi-tenant system** for real estate companies. Before testing, understand:
- Each **Organization** (real estate company) has isolated data
- Users belong to one organization with specific roles (Owner, Admin, Manager, Staff)
- Templates and clients belong to organizations
- Contracts are generated from templates using client data

---

## Setup

1. Make sure you have migrations applied:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

2. Create a superuser:
   ```bash
   python manage.py createsuperuser
   ```

3. Start the development server:
   ```bash
   python manage.py runserver
   ```

4. Access Swagger UI:
   ```
   http://localhost:8000/api/swagger/
   ```

5. Access Django Admin (for data setup):
   ```
   http://localhost:8000/admin/
   ```

---

## Complete Testing Workflow

Follow this sequence to test the full real estate workflow:

---

### Phase 1: Organization & User Setup

#### Step 1.1: Create Organization (Django Admin)

Since this is B2B, start by creating an organization in Django Admin:

1. Go to `http://localhost:8000/admin/`
2. Log in with superuser credentials
3. Navigate to **Core → Organizations**
4. Click **Add Organization**

**Test Data**:
```
Name: Sunset Realty
Legal Name: Sunset Realty LLC
Email: info@sunsetrealty.com
Phone: (555) 123-4567
Address Line 1: 123 Business Park Drive
City: Los Angeles
State: CA
Postal Code: 90001
Country: USA
Subscription Plan: Professional
Max Users: 10
Max Templates: 50
Max Contracts Per Month: 500
```

**What to Check**:
- ✅ Organization created with UUID
- ✅ All fields saved correctly
- ✅ `is_active` is True

---

#### Step 1.2: Create Users and Assign to Organization

**Option A: Django Admin**
1. Go to **Users → Users**
2. Add users: manager@sunsetrealty.com, staff@sunsetrealty.com
3. Go to **Core → Organization Members**
4. Link users to "Sunset Realty"
5. Assign roles:
   - Manager: role="manager"
   - Staff: role="staff"

**Option B: Use API** (if implemented):
```json
POST /api/users/register/
{
  "email": "manager@sunsetrealty.com",
  "password": "SecurePass123!",
  "first_name": "Sarah",
  "last_name": "Manager"
}
```

Then admin assigns them to organization.

---

### Phase 2: Client Management

#### Step 2.1: Create Clients Manually (Django Admin)

Before testing imports, create a few clients manually:

1. Go to **Core → Clients**
2. Click **Add Client**

**Test Data - Buyer**:
```
Organization: Sunset Realty
Client Type: Buyer
First Name: John
Last Name: Doe
Email: john.doe@example.com
Phone: (555) 234-5678
Address Line 1: 456 Oak Street
City: Los Angeles
State: CA
Postal Code: 90002
Source: Manual Entry
```

**Test Data - Seller**:
```
Organization: Sunset Realty
Client Type: Seller
First Name: Jane
Last Name: Smith
Email: jane.smith@example.com
Phone: (555) 345-6789
Address Line 1: 789 Pine Avenue
City: Beverly Hills
State: CA
Postal Code: 90210
Source: Manual Entry
```

**What to Check**:
- ✅ Clients created successfully
- ✅ Belong to correct organization
- ✅ All contact info saved
- ✅ `is_active` is True

---

#### Step 2.2: Import Clients from Excel

**Prepare Test Excel File** (`test_clients.xlsx`):

| First Name | Last Name | Email | Phone | Address | City | State | Zip | Client Type |
|------------|-----------|-------|-------|---------|------|-------|-----|-------------|
| Michael | Brown | michael.b@email.com | 555-111-2222 | 111 First St | LA | CA | 90003 | Buyer |
| Sarah | Johnson | sarah.j@email.com | 555-222-3333 | 222 Second St | LA | CA | 90004 | Tenant |
| Robert | Wilson | robert.w@email.com | 555-333-4444 | 333 Third St | LA | CA | 90005 | Seller |

**Test Import** (via Django shell or custom management command):
```python
from apps.core.services.data_import_service import DataImportService
from apps.core.models import Organization

org = Organization.objects.get(name="Sunset Realty")
import_service = DataImportService(org)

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

results = import_service.import_from_excel(
    file_path='test_clients.xlsx',
    field_mapping=field_mapping
)

print(f"Success: {results['success']}")
print(f"Failed: {results['failed']}")
print(f"Errors: {results['errors']}")
```

**What to Check**:
- ✅ All 3 clients imported successfully
- ✅ Data matches Excel file
- ✅ Source is set to 'excel'
- ✅ Clients belong to correct organization

---

#### Step 2.3: Search for Clients

**Test API** (if implemented):
```
GET /api/clients/?search=John
GET /api/clients/?client_type=buyer
GET /api/clients/?city=Los%20Angeles
```

**Test via Django Shell**:
```python
from apps.core.services.data_import_service import DataImportService
from apps.core.models import Organization

org = Organization.objects.get(name="Sunset Realty")
service = DataImportService(org)

# Search by name
clients = service.search_clients(query="John", limit=10)
print(f"Found {len(clients)} clients")
for client in clients:
    print(f"- {client.get_full_name()} ({client.email})")

# Search by client type
clients = service.search_clients(query="", client_type="buyer", limit=10)
print(f"Found {len(clients)} buyers")
```

**What to Check**:
- ✅ Search returns correct results
- ✅ Partial name matches work
- ✅ Filters work correctly
- ✅ Only shows organization's clients

---

### Phase 3: Contract Template Management

#### Step 3.1: Create Real Estate Templates

Go to **Documents → Contract Templates** in Django Admin

**Template 1: Purchase Agreement**

```
Name: Residential Purchase Agreement
Category: Purchase
Description: Standard residential property purchase agreement
Organization: Sunset Realty
```

**Content**:
```
RESIDENTIAL PURCHASE AGREEMENT

This Purchase Agreement ("Agreement") is made on {{contract_date}} between:

BUYER:
Name: {{client_full_name}}
Address: {{client_address}}
Email: {{client_email}}
Phone: {{client_phone}}

SELLER:
Name: {{seller_name}}
Address: {{seller_address}}

PROPERTY DESCRIPTION:
Address: {{property_address}}
Legal Description: {{property_legal_description}}
Parcel Number: {{property_parcel_number}}

PURCHASE TERMS:
Purchase Price: ${{purchase_price}}
Earnest Money Deposit: ${{earnest_money}}
Down Payment: ${{down_payment}}
Financing Amount: ${{financing_amount}}

IMPORTANT DATES:
Inspection Deadline: {{inspection_deadline}}
Financing Contingency: {{financing_contingency_date}}
Closing Date: {{closing_date}}

ADDITIONAL TERMS:
{{additional_terms}}

BUYER SIGNATURE:
_________________________________
{{client_full_name}}
Date: _______________

SELLER SIGNATURE:
_________________________________
{{seller_name}}
Date: _______________
```

---

**Template 2: Residential Lease Agreement**

```
Name: Residential Lease Agreement
Category: Lease (Residential)
Description: Month-to-month and fixed-term residential lease
Organization: Sunset Realty
```

**Content**:
```
RESIDENTIAL LEASE AGREEMENT

This Lease Agreement is made on {{contract_date}} between:

LANDLORD:
Name: {{landlord_name}}
Address: {{landlord_address}}
Phone: {{landlord_phone}}

TENANT:
Name: {{client_full_name}}
Address: {{client_address}}
Email: {{client_email}}
Phone: {{client_phone}}

PROPERTY:
Address: {{property_address}}
Type: {{property_type}}
Bedrooms: {{bedrooms}}
Bathrooms: {{bathrooms}}
Square Feet: {{square_feet}}

LEASE TERMS:
Monthly Rent: ${{monthly_rent}}
Security Deposit: ${{security_deposit}}
Lease Start Date: {{lease_start_date}}
Lease End Date: {{lease_end_date}}
Lease Term: {{lease_term}} months

RENT PAYMENT:
Due Date: {{rent_due_date}} of each month
Late Fee: ${{late_fee}} after {{grace_period}} days
Payment Method: {{payment_method}}

UTILITIES INCLUDED:
{{utilities_included}}

TENANT RESPONSIBILITIES:
{{tenant_responsibilities}}

LANDLORD RESPONSIBILITIES:
{{landlord_responsibilities}}

ADDITIONAL PROVISIONS:
{{additional_provisions}}

TENANT SIGNATURE:
_________________________________
{{client_full_name}}
Date: _______________

LANDLORD SIGNATURE:
_________________________________
{{landlord_name}}
Date: _______________
```

---

**Template 3: Property Listing Agreement**

```
Name: Exclusive Listing Agreement
Category: Listing
Description: Exclusive right to sell agreement
Organization: Sunset Realty
```

**Content**:
```
EXCLUSIVE RIGHT TO SELL LISTING AGREEMENT

This Agreement is made on {{contract_date}} between:

SELLER (Property Owner):
Name: {{client_full_name}}
Address: {{client_address}}
Phone: {{client_phone}}
Email: {{client_email}}

BROKER/AGENT:
Company: {{company_name}}
Agent Name: {{agent_name}}
License #: {{agent_license}}
Phone: {{agent_phone}}
Email: {{agent_email}}

PROPERTY TO BE LISTED:
Address: {{property_address}}
Legal Description: {{property_legal_description}}
Property Type: {{property_type}}

LISTING TERMS:
List Price: ${{list_price}}
Listing Period: From {{listing_start_date}} to {{listing_end_date}}
Commission Rate: {{commission_rate}}%
Commission Amount: ${{commission_amount}}

INCLUDED IN SALE:
{{included_items}}

EXCLUDED FROM SALE:
{{excluded_items}}

MARKETING PLAN:
{{marketing_plan}}

SELLER OBLIGATIONS:
{{seller_obligations}}

BROKER OBLIGATIONS:
{{broker_obligations}}

SELLER SIGNATURE:
_________________________________
{{client_full_name}}
Date: _______________

BROKER SIGNATURE:
_________________________________
{{agent_name}}, {{company_name}}
Date: _______________
```

---

#### Step 3.2: Test Variable Extraction

For each template, the system should auto-detect variables.

**Test in Django Shell**:
```python
from apps.documents.models import ContractTemplate

template = ContractTemplate.objects.get(name="Residential Purchase Agreement")
variables = template.get_variable_list()
print(f"Found {len(variables)} variables:")
for var in sorted(variables):
    print(f"  - {var}")
```

**Expected Variables** (Purchase Agreement):
- additional_terms
- client_address
- client_email
- client_full_name
- client_phone
- closing_date
- contract_date
- down_payment
- earnest_money
- financing_amount
- financing_contingency_date
- inspection_deadline
- property_address
- property_legal_description
- property_parcel_number
- purchase_price
- seller_address
- seller_name

---

### Phase 4: Contract Generation

#### Step 4.1: Generate Purchase Agreement

**Scenario**: John Doe (buyer) wants to purchase a property

**Create GeneratedContract via Django Shell**:
```python
from apps.documents.models import ContractTemplate, GeneratedContract
from apps.core.models import Client, Organization
from apps.core.services.data_import_service import DataImportService
from datetime import date, timedelta

# Get data
org = Organization.objects.get(name="Sunset Realty")
template = ContractTemplate.objects.get(name="Residential Purchase Agreement")
client = Client.objects.get(email="john.doe@example.com")

# Get formatted client data
import_service = DataImportService(org)
client_data = import_service.get_client_data_for_contract(client)

# Add property and transaction specific data
full_data = {
    **client_data,
    'contract_date': date.today().strftime('%B %d, %Y'),
    'seller_name': 'ABC Property Holdings LLC',
    'seller_address': '999 Seller Street, Los Angeles, CA 90010',
    'property_address': '123 Dream Home Lane, Los Angeles, CA 90001',
    'property_legal_description': 'Lot 42, Block 5, Sunset Hills Subdivision',
    'property_parcel_number': 'APN: 1234-567-890',
    'purchase_price': '750,000',
    'earnest_money': '25,000',
    'down_payment': '150,000',
    'financing_amount': '600,000',
    'inspection_deadline': (date.today() + timedelta(days=10)).strftime('%B %d, %Y'),
    'financing_contingency_date': (date.today() + timedelta(days=30)).strftime('%B %d, %Y'),
    'closing_date': (date.today() + timedelta(days=45)).strftime('%B %d, %Y'),
    'additional_terms': 'Sale contingent upon satisfactory home inspection and buyer obtaining financing.',
}

# Generate contract content (simple replacement)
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
    source_data={'method': 'client_search', 'client_id': str(client.id)},
    client_data=full_data,
    content=content,
    title=f"Purchase Agreement - {client.get_full_name()}",
    property_address=full_data['property_address'],
    contract_amount=750000.00,
    contract_date=date.today(),
    closing_date=date.today() + timedelta(days=45),
    status='generated',
)

print(f"Contract created: {contract.id}")
print(f"Title: {contract.title}")
print(f"\nGenerated Content Preview:")
print(content[:500] + "...")
```

**What to Check**:
- ✅ All placeholders replaced
- ✅ Client data properly filled
- ✅ Property data correct
- ✅ Dates formatted properly
- ✅ No {{variables}} remaining

---

#### Step 4.2: Generate Lease Agreement

**Scenario**: Sarah Johnson (tenant) wants to rent an apartment

```python
template = ContractTemplate.objects.get(name="Residential Lease Agreement")
client = Client.objects.get(email="sarah.j@email.com")

client_data = import_service.get_client_data_for_contract(client)

full_data = {
    **client_data,
    'contract_date': date.today().strftime('%B %d, %Y'),
    'landlord_name': 'Metro Property Management',
    'landlord_address': '555 Manager Ave, Los Angeles, CA 90020',
    'landlord_phone': '(555) 999-8888',
    'property_address': '222 Second Street, Apt 204, Los Angeles, CA 90004',
    'property_type': 'Apartment',
    'bedrooms': '2',
    'bathrooms': '1',
    'square_feet': '950',
    'monthly_rent': '2,500',
    'security_deposit': '2,500',
    'lease_start_date': (date.today() + timedelta(days=15)).strftime('%B %d, %Y'),
    'lease_end_date': (date.today() + timedelta(days=380)).strftime('%B %d, %Y'),
    'lease_term': '12',
    'rent_due_date': '1st',
    'late_fee': '50',
    'grace_period': '5',
    'payment_method': 'Electronic Transfer or Check',
    'utilities_included': 'Water and Trash',
    'tenant_responsibilities': 'Tenant shall maintain cleanliness, pay utilities (electric, gas, internet), and follow community rules.',
    'landlord_responsibilities': 'Landlord shall maintain building structure, common areas, and make necessary repairs.',
    'additional_provisions': 'No smoking. No pets without written approval. Quiet hours 10 PM - 8 AM.',
}

content = template.content
for key, value in full_data.items():
    content = content.replace('{{' + key + '}}', str(value))

contract = GeneratedContract.objects.create(
    organization=org,
    template=template,
    client=client,
    source_type='client_search',
    source_data={'method': 'client_search'},
    client_data=full_data,
    content=content,
    title=f"Lease Agreement - {client.get_full_name()}",
    property_address=full_data['property_address'],
    contract_amount=2500.00,  # monthly rent
    contract_date=date.today(),
    status='generated',
)

print(f"Lease created: {contract.id}")
```

---

### Phase 5: Search and RAG System

#### Step 5.1: Search Contracts

**Test Contract Search**:
```python
from apps.core.services.contract_search_service import ContractSearchService

search_service = ContractSearchService(org)

# Search by client name
results = search_service.search_contracts(query="John Doe")
print(f"Found {len(results)} contracts for John Doe")

# Search by property address
results = search_service.search_contracts(query="Dream Home Lane")
print(f"Found {len(results)} contracts for Dream Home Lane")

# Search with filters
results = search_service.search_contracts(
    query="",
    filters={
        'status': 'generated',
        'min_amount': 500000,
        'max_amount': 1000000
    }
)
print(f"Found {len(results)} contracts between $500K-$1M")
```

**What to Check**:
- ✅ Search finds correct contracts
- ✅ Partial matches work
- ✅ Filters work correctly
- ✅ Only shows organization's contracts

---

#### Step 5.2: Get Client History

**Test Client History**:
```python
history = search_service.get_client_history(str(client.id))

print(f"Client: {history['client']['name']}")
print(f"Total Contracts: {history['total_contracts']}")
print(f"Total Value: ${history['total_value']:,.2f}")
print("\nContract History:")
for contract in history['contracts']:
    print(f"  - {contract['title']} | {contract['status']} | ${contract['amount']}")
```

**What to Check**:
- ✅ Shows all client contracts
- ✅ Calculates total value correctly
- ✅ Orders by date (newest first)
- ✅ Includes all relevant details

---

#### Step 5.3: Get Analytics

**Test Organization Analytics**:
```python
analytics = search_service.get_contract_analytics()

print(f"Total Contracts: {analytics['total_contracts']}")
print(f"This Month: {analytics['this_month']}")
print(f"Total Value: ${analytics['total_value']:,.2f}")
print("\nBy Status:")
for status, count in analytics['by_status'].items():
    if count > 0:
        print(f"  {status}: {count}")
print("\nBy Template:")
for template, count in analytics['by_template'].items():
    print(f"  {template}: {count}")
```

**What to Check**:
- ✅ Counts are accurate
- ✅ Grouped correctly by status
- ✅ Grouped correctly by template
- ✅ Total value calculated correctly

---

### Phase 6: End-to-End Workflow Test

**Complete Real-World Scenario**:

1. **New Client Arrives** (via web form - simulate):
   - Create client: Emily Rodriguez, buyer
   - Email: emily.rodriguez@email.com

2. **Staff Searches for Client**:
   ```python
   clients = import_service.search_clients("Emily Rodriguez")
   client = clients[0]
   ```

3. **Staff Generates Purchase Agreement**:
   - Select template
   - Fill property details
   - Generate contract
   - Status: "generated"

4. **Send to Client** (update status):
   ```python
   contract.status = 'sent_to_client'
   contract.sent_at = timezone.now()
   contract.save()
   ```

5. **Client Signs** (update status):
   ```python
   from django.utils import timezone
   contract.status = 'client_signed'
   contract.signed_at = timezone.now()
   contract.save()
   ```

6. **Later: Find Contract**:
   ```python
   results = search_service.search_contracts_by_client(
       client_email="emily.rodriguez@email.com"
   )
   ```

**What to Check**:
- ✅ Complete workflow works smoothly
- ✅ Status transitions correctly
- ✅ Timestamps updated
- ✅ Can find contract later
- ✅ Client history shows contract

---

## Testing Checklist

### Organization & Users
- [ ] Create organization
- [ ] Verify organization limits (users, templates, contracts)
- [ ] Create users with different roles
- [ ] Verify role permissions

### Client Management
- [ ] Create clients manually
- [ ] Import clients from Excel
- [ ] Search clients by name
- [ ] Filter clients by type/location
- [ ] Update client information
- [ ] View client contract history

### Template Management
- [ ] Create purchase agreement template
- [ ] Create lease agreement template
- [ ] Create listing agreement template
- [ ] Extract variables from templates
- [ ] Update templates (versioning)
- [ ] Verify template belongs to organization

### Contract Generation
- [ ] Generate purchase agreement
- [ ] Generate lease agreement
- [ ] Verify all placeholders replaced
- [ ] Verify client data merged correctly
- [ ] Test with missing data (error handling)
- [ ] Update contract status (draft → sent → signed)

### Search & RAG
- [ ] Search contracts by client name
- [ ] Search contracts by property address
- [ ] Search contracts by date range
- [ ] Search contracts by amount range
- [ ] Get client history
- [ ] Get organization analytics
- [ ] Find similar contracts

### Data Sources
- [ ] Import from Excel file
- [ ] Handle import errors gracefully
- [ ] Map columns to client fields
- [ ] Track import source

---

## Common Issues & Solutions

### Issue: Organization not showing in dropdowns
**Solution**: Make sure organization is created and `is_active=True`

### Issue: User can't create templates
**Solution**: Check OrganizationMember role and permissions

### Issue: Clients from different orgs appearing
**Solution**: Always filter by organization in queries

### Issue: Template variables not replaced
**Solution**: Ensure keys in `client_data` match placeholder names exactly

### Issue: Import fails with pandas error
**Solution**: Install pandas: `pip install pandas openpyxl`

---

## Next Steps

After completing manual testing:

1. **Create API Endpoints** for:
   - Organization management
   - Client CRUD
   - Template CRUD
   - Contract generation
   - Search functionality

2. **Add Authentication** with JWT tokens

3. **Implement File Upload** for Excel imports via API

4. **Add PDF Generation** using reportlab or weasyprint

5. **Create Frontend** for the complete workflow

6. **Write Automated Tests** using pytest

7. **Add Celery Tasks** for background processing

8. **Implement Google Drive Integration**

9. **Add Email Notifications**

10. **Deploy to Production**
- ✅ Note the `id` for next steps

---

### Step 2: List All Templates

**Endpoint**: `GET /api/templates/`

**Purpose**: Verify template was created and retrieve list of available templates

**Parameters**: None required (optional: category, search)

**Expected Response**:
- Status: 200 OK
- Array of templates
- Your newly created template should appear in the list

**What to Check**:
- ✅ Template from Step 1 is in the list
- ✅ All fields are present and correct
- ✅ Category matches what you entered

**Optional Tests**:
- Filter by category: `?category=nda`
- Search by name: `?search=Simple`

---

### Step 3: Get Template Details

**Endpoint**: `GET /api/templates/{id}/`

**Purpose**: Retrieve specific template details

**Steps**:
1. Click "Try it out"
2. Enter the template `id` from Step 1
3. Click "Execute"

**Expected Response**:
- Status: 200 OK
- Complete template details
- Content with all placeholders intact

**What to Check**:
- ✅ All fields match what you created
- ✅ Content is exactly as entered
- ✅ Timestamps are present

---

### Step 4: Extract Variables from Template

**Endpoint**: `POST /api/templates/{id}/extract-variables/`

**Purpose**: See what variables the system detected in your template

**Steps**:
1. Use the same template `id`
2. Click "Try it out"
3. Click "Execute" (no body needed)

**Expected Response**:
```json
{
  "variables": [
    "client_email",
    "client_name",
    "company_name",
    "date",
    "duration",
    "start_date"
  ]
}
```

**What to Check**:
- ✅ All variables from template are extracted
- ✅ Variables are in alphabetical order
- ✅ No duplicates
- ✅ Format matches template placeholders

---

### Step 5: Generate Contract (Success Case)

**Endpoint**: `POST /api/contracts/generate/`

**Purpose**: Generate a complete contract with all required data

**Test Data**:
```json
{
  "template_id": "YOUR_TEMPLATE_ID_HERE",
  "client_data": {
    "date": "January 15, 2024",
    "company_name": "TechCorp Inc.",
    "client_name": "John Doe",
    "start_date": "2024-01-15",
    "duration": "12",
    "client_email": "john.doe@example.com"
  },
  "source_data": {
    "contract_type": "Standard NDA",
    "jurisdiction": "California"
  }
}
```

**Expected Response**:
- Status: 200 OK
- `generated_content` with all variables replaced
- `template` object with template details

**Expected Generated Content**:
```
NON-DISCLOSURE AGREEMENT

This Agreement is made on January 15, 2024 between:

1. TechCorp Inc. ("Disclosing Party")
2. John Doe ("Receiving Party")

The Receiving Party agrees to keep confidential all information shared by TechCorp Inc..

Effective Date: 2024-01-15
Duration: 12 months

Contact: john.doe@example.com
```

**What to Check**:
- ✅ All {{variable}} placeholders are replaced
- ✅ No placeholders remain in the output
- ✅ Text formatting is preserved
- ✅ Data is substituted correctly

---

### Step 6: Generate Contract (Missing Data)

**Endpoint**: `POST /api/contracts/generate/`

**Purpose**: Test error handling when required data is missing

**Test Data** (intentionally missing `client_name`):
```json
{
  "template_id": "YOUR_TEMPLATE_ID_HERE",
  "client_data": {
    "date": "January 15, 2024",
    "company_name": "TechCorp Inc.",
    "start_date": "2024-01-15"
  }
}
```

**Expected Response**:
- Status: 400 Bad Request
- Error message indicating what's wrong
- May show unreplaced placeholders in generated content

**What to Check**:
- ✅ System handles missing data gracefully
- ✅ Error message is clear
- ✅ No server crash

---

### Step 7: Update Template

**Endpoint**: `PUT /api/templates/{id}/` or `PATCH /api/templates/{id}/`

**Purpose**: Modify existing template

**Test Data** (using PUT for complete update):
```json
{
  "name": "Enhanced NDA",
  "category": "nda",
  "description": "Enhanced Non-Disclosure Agreement with more details",
  "content": "NON-DISCLOSURE AGREEMENT\n\nThis Agreement is made on {{date}} between:\n\n1. {{company_name}} (\"Disclosing Party\")\n   Address: {{company_address}}\n2. {{client_name}} (\"Receiving Party\")\n   Email: {{client_email}}\n\nThe Receiving Party agrees to keep confidential all information shared by {{company_name}}.\n\nEffective Date: {{start_date}}\nDuration: {{duration}} months"
}
```

**Expected Response**:
- Status: 200 OK
- Updated template data
- `updated_at` timestamp changed

**What to Check**:
- ✅ Changes are saved
- ✅ `updated_at` is newer than `created_at`
- ✅ New variable `company_address` is added

---

### Step 8: Test Different Variable Formats

**Endpoint**: `POST /api/templates/`

**Purpose**: Verify system handles multiple placeholder formats

**Test Data**:
```json
{
  "name": "Multi-Format Test",
  "category": "test",
  "description": "Tests different variable formats",
  "content": "Company: {{company_name}}\nClient: [CLIENT_NAME]\nAmount: $amount\nDate: {date}"
}
```

Then extract variables and generate:

**Extract Variables**:
- Should return: `["CLIENT_NAME", "amount", "company_name", "date"]`

**Generate Contract** with:
```json
{
  "template_id": "NEW_TEMPLATE_ID",
  "client_data": {
    "company_name": "TestCorp",
    "CLIENT_NAME": "Jane Smith",
    "amount": "5000",
    "date": "2024-01-20"
  }
}
```

**What to Check**:
- ✅ All format types are recognized: {{var}}, [VAR], $var, {var}
- ✅ All are replaced in generated content
- ✅ Case sensitivity is handled correctly

---

### Step 9: Delete Template

**Endpoint**: `DELETE /api/templates/{id}/`

**Purpose**: Remove a template

**Steps**:
1. Use a test template ID
2. Click "Try it out"
3. Enter the ID
4. Click "Execute"

**Expected Response**:
- Status: 204 No Content
- Empty response body

**Verify Deletion**:
- Try GET /api/templates/{id}/ - should return 404

**What to Check**:
- ✅ Template is deleted
- ✅ Cannot retrieve deleted template
- ✅ Doesn't appear in template list

---

## Common Issues & Solutions

### Issue: 400 Bad Request on Template Creation
**Solution**: Check JSON formatting, ensure all required fields are present

### Issue: Template ID not found (404)
**Solution**: Verify you're using the correct UUID from the creation response

### Issue: Variables not replaced in generated contract
**Solution**: 
- Check variable names match exactly (case-sensitive)
- Verify client_data keys match template placeholders
- Ensure no typos in variable names

### Issue: "Template not found" when generating
**Solution**: Template might be deleted. Create a new one or check the ID

---

## Testing Checklist

Use this checklist to ensure complete testing:

- [ ] Create template successfully
- [ ] List templates returns created template
- [ ] Get single template by ID
- [ ] Extract variables from template
- [ ] Generate contract with complete data
- [ ] Generate contract with missing data (error case)
- [ ] Update template (PUT or PATCH)
- [ ] Test all variable formats ({{, [, $, {)
- [ ] Filter templates by category
- [ ] Search templates by name
- [ ] Delete template
- [ ] Verify deleted template returns 404

---

## Sample Test Scenarios

### Scenario 1: Employment Contract
```json
{
  "name": "Employment Agreement",
  "category": "employment",
  "content": "EMPLOYMENT AGREEMENT\n\nEmployer: {{company_name}}\nEmployee: {{employee_name}}\nPosition: {{position}}\nSalary: ${{salary}} per year\nStart Date: {{start_date}}"
}
```

### Scenario 2: Service Agreement
```json
{
  "name": "Service Agreement",
  "category": "service",
  "content": "SERVICE AGREEMENT\n\nProvider: {{provider_name}}\nClient: {{client_name}}\nServices: {{service_description}}\nFee: ${{fee}}\nPayment Terms: {{payment_terms}}"
}
```

### Scenario 3: Lease Agreement
```json
{
  "name": "Lease Agreement",
  "category": "lease",
  "content": "LEASE AGREEMENT\n\nLandlord: {{landlord_name}}\nTenant: {{tenant_name}}\nProperty: {{property_address}}\nRent: ${{monthly_rent}}/month\nLease Term: {{lease_term}} months"
}
```

---

## API Response Codes Reference

- **200 OK**: Request successful (GET, PUT, PATCH)
- **201 Created**: Resource created successfully (POST)
- **204 No Content**: Resource deleted successfully (DELETE)
- **400 Bad Request**: Invalid data or missing required fields
- **404 Not Found**: Resource doesn't exist
- **500 Internal Server Error**: Server-side error

---

## Tips for Effective Testing

1. **Test in order**: Follow the step-by-step sequence above
2. **Save IDs**: Keep track of created template IDs for subsequent tests
3. **Check responses**: Always verify the response matches expectations
4. **Test edge cases**: Try empty strings, very long text, special characters
5. **Test errors**: Intentionally make mistakes to see error handling
6. **Document findings**: Note any unexpected behavior
7. **Use realistic data**: Test with real-world contract scenarios

---

## Next Steps After Manual Testing

Once manual testing is complete:
1. Document any bugs or unexpected behavior
2. Consider writing automated tests
3. Set up continuous integration testing
4. Create user acceptance test scenarios
5. Performance testing with large templates
