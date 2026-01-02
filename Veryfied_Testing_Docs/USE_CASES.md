# Smart Contract AI - Real Estate Contract Management System

## System Overview

This B2B system helps **real estate companies** automate contract generation for their clients. The system eliminates manual data entry by allowing clients to fill forms themselves or by importing existing client data from Excel, Google Drive, or databases. Built-in RAG search helps staff quickly find and manage contracts and client information.

## Business Problem

Real estate companies deal with numerous transactions (purchases, sales, rentals) and need to generate contracts for each. Manually entering client information for every contract is:
- **Time-consuming** - Staff spend hours on data entry
- **Error-prone** - Manual typing leads to mistakes
- **Inefficient** - Same client data is entered multiple times
- **Hard to manage** - Finding old contracts and updating client info is difficult

## Our Solution

### 1. Multi-Tenant Organization System
- Each real estate company is an **Organization**
- Organizations have their own staff (owners, admins, managers, staff)
- All data is isolated per organization
- Role-based permissions control who can do what

### 2. Template Management
- Companies create **contract templates** for their specific needs
- Templates support real estate categories:
  - Purchase/Sale Agreements
  - Lease Agreements (Residential & Commercial)
  - Rental Agreements
  - Listing Agreements
  - Agency Agreements
  - Property Management Agreements
  - Disclosures, Deeds, Offers, Counter-offers

### 3. Client Data Management
- Store client information (buyers, sellers, tenants, landlords, agents)
- Import clients from:
  - **Excel/CSV files** - Bulk import from existing databases
  - **Google Drive/Sheets** - Connect to company's Google Workspace
  - **External databases** - Direct database connections
  - **Web forms** - Clients fill their own information
  - **Manual entry** - Staff can add clients directly

### 4. One-Click Contract Generation
- **Search for existing client** by name, email, or phone
- **Select a template** (e.g., "Purchase Agreement")
- **Click generate** - Contract is created with all client data filled in
- **Download** as PDF or DOCX

### 5. RAG-Powered Search
- **Find contracts** by client name, property address, date, amount
- **Find clients** by any field (name, email, phone, address)
- **View client history** - See all contracts for a specific client
- **Analytics** - Track contract volume, values, and trends

## User Roles & Workflows

### Owner/Admin
**Responsibilities**: Manage organization, users, and templates

**Workflow**:
1. Set up organization profile
2. Create contract templates for company
3. Invite staff members (assign roles)
4. Configure data sources (Excel files, Google Drive)
5. Monitor contract generation and analytics

### Manager
**Responsibilities**: Manage templates, contracts, and clients

**Workflow**:
1. Create/edit contract templates
2. Import client data from various sources
3. Generate contracts for clients
4. Review and approve contracts
5. Manage client information
6. Run reports and analytics

### Staff
**Responsibilities**: Generate contracts and manage clients

**Workflow**:
1. Search for client by name/email
2. If not found, add new client or import from Excel
3. Select appropriate contract template
4. Generate contract with one click
5. Review generated contract
6. Send to client or download

### Client (End User)
**Responsibilities**: Provide their information

**Workflow**:
1. Receive form link from real estate company
2. Fill in personal information (name, address, contact info)
3. Submit form
4. Company staff generates contract using submitted data

## Core Use Cases

### Use Case 1: First-Time Setup
**Actor**: Owner/Admin

**Flow**:
1. Register organization account
2. Set up company profile (name, address, branding)
3. Create contract templates:
   - Purchase Agreement template with placeholders
   - Lease Agreement template
   - Rental Agreement template
4. Invite staff members with appropriate roles
5. Import existing clients from Excel spreadsheet

**Outcome**: System is ready for daily use

---

### Use Case 2: Generate Contract for New Client (Form Input)
**Actor**: Staff Member

**Scenario**: New buyer wants to purchase a property

**Flow**:
1. Staff searches for client "John Doe" - not found
2. Staff sends web form link to John
3. John fills form with his info (name, email, phone, address, ID)
4. Form submission creates Client record automatically
5. Staff selects "Purchase Agreement" template
6. Staff selects John Doe as client
7. Staff adds property details (address, price, terms)
8. Click "Generate Contract"
9. System fills template with John's data + property details
10. Contract is generated and ready to download

**Outcome**: Contract created in under 2 minutes with zero manual data entry

---

### Use Case 3: Generate Contract for Existing Client
**Actor**: Staff Member

**Scenario**: Repeat client needs a new lease agreement

**Flow**:
1. Staff searches for "Jane Smith" in client database
2. System finds Jane's record with all her information
3. Staff clicks "Generate Contract" next to Jane's name
4. Selects "Residential Lease" template
5. Adds property-specific details
6. Clicks "Generate"
7. Contract is immediately ready with Jane's information filled in

**Outcome**: Contract generated in 30 seconds using existing data

---

### Use Case 4: Bulk Import Clients from Excel
**Actor**: Manager/Admin

**Scenario**: Company has 500 clients in an Excel file

**Flow**:
1. Manager goes to "Data Sources" section
2. Uploads Excel file with client information
3. System shows preview of data (columns: Name, Email, Phone, Address)
4. Manager maps columns to system fields:
   - "Full Name" → First Name + Last Name
   - "Email Address" → Email
   - "Contact Number" → Phone
   - etc.
5. Clicks "Import"
6. System processes 500 records
7. Shows results: 480 successful, 20 failed (missing required fields)
8. Manager reviews and fixes failed records

**Outcome**: 480 clients imported in 5 minutes vs. days of manual entry

---

### Use Case 5: Connect Google Drive
**Actor**: Admin

**Scenario**: Company stores client data in Google Sheets

**Flow**:
1. Admin goes to "Data Sources"
2. Selects "Connect Google Drive"
3. Authenticates with company Google account
4. Selects specific Google Sheet with client data
5. Maps columns to system fields
6. Enables auto-sync (daily)
7. System imports current data
8. Every day, system automatically checks for new rows and imports them

**Outcome**: Client database stays in sync with Google Sheets automatically

---

### Use Case 6: Search and Find Contract
**Actor**: Staff/Manager

**Scenario**: Client calls asking about their contract from 3 months ago

**Flow**:
1. Staff types client name "Robert Johnson" in search
2. System shows all contracts for Robert
3. Staff sees:
   - Purchase Agreement - 123 Main St - $450,000 - Jan 15, 2024
   - Lease Agreement - 456 Oak Ave - $2,500/mo - Mar 22, 2024
4. Staff clicks on the March lease
5. Views full contract details
6. Downloads PDF to send to client

**Outcome**: Found contract in 10 seconds vs. searching through files for 20 minutes

---

### Use Case 7: Update Client Information
**Actor**: Staff

**Scenario**: Client moved and needs address updated

**Flow**:
1. Staff searches for client
2. Clicks "Edit Client"
3. Updates address fields
4. Saves changes
5. All future contracts will use new address
6. Past contracts remain unchanged (historical record)

**Outcome**: Client data stays current and accurate

---

### Use Case 8: View Client History & Analytics
**Actor**: Manager

**Scenario**: Want to see all transactions for a client

**Flow**:
1. Manager searches for client
2. Clicks "View History"
3. System shows:
   - 5 total contracts
   - 3 purchases ($1.2M total value)
   - 2 leases
   - Timeline of all transactions
   - Documents and communications
4. Manager can generate report for client

**Outcome**: Complete client relationship view in one place

---

## Data Flow Examples

### Example 1: Purchase Agreement

**Template**:
```
REAL ESTATE PURCHASE AGREEMENT

This Agreement is made on {{contract_date}} between:

BUYER: {{client_full_name}}
Address: {{client_address}}
Email: {{client_email}}
Phone: {{client_phone}}

SELLER: {{seller_name}}

PROPERTY: {{property_address}}
Legal Description: {{property_legal_description}}

PURCHASE PRICE: ${{purchase_price}}
Earnest Money: ${{earnest_money}}
Closing Date: {{closing_date}}

Terms and Conditions:
{{additional_terms}}
```

**Client Data** (from database):
```json
{
  "client_full_name": "John Michael Doe",
  "client_address": "456 Elm Street, Springfield, IL 62701",
  "client_email": "john.doe@email.com",
  "client_phone": "(555) 123-4567"
}
```

**Property Data** (entered by staff):
```json
{
  "property_address": "123 Oak Avenue, Springfield, IL 62704",
  "property_legal_description": "Lot 15, Block 3, Oak Hills Subdivision",
  "purchase_price": "425000",
  "earnest_money": "10000",
  "closing_date": "2024-03-15",
  "seller_name": "ABC Realty LLC",
  "additional_terms": "Subject to financing approval within 30 days"
}
```

**Generated Contract**:
```
REAL ESTATE PURCHASE AGREEMENT

This Agreement is made on 2024-02-01 between:

BUYER: John Michael Doe
Address: 456 Elm Street, Springfield, IL 62701
Email: john.doe@email.com
Phone: (555) 123-4567

SELLER: ABC Realty LLC

PROPERTY: 123 Oak Avenue, Springfield, IL 62704
Legal Description: Lot 15, Block 3, Oak Hills Subdivision

PURCHASE PRICE: $425,000
Earnest Money: $10,000
Closing Date: 2024-03-15

Terms and Conditions:
Subject to financing approval within 30 days
```

---

## System Components

### 1. Organizations & Multi-Tenancy
- Each real estate company is isolated
- Own users, templates, clients, contracts
- Subscription-based (trial, basic, professional, enterprise)
- Usage limits (users, templates, contracts per month)

### 2. User Management & Roles
- **Owner**: Full control
- **Admin**: Manage users and settings
- **Manager**: Create templates, manage contracts
- **Staff**: Generate contracts, manage clients
- **Viewer**: Read-only access

### 3. Client Database
- Store all client information
- Track source (Excel, Google Drive, manual, form)
- Flexible additional_data field for custom fields
- Tag and categorize clients
- Track contract history per client

### 4. Data Source Integrations
- **Excel/CSV Import**: Upload files, map columns
- **Google Sheets**: Real-time sync
- **Google Drive**: Access files
- **External Databases**: Direct connections
- **Web Forms**: Client self-service

### 5. Template System
- Rich text templates with placeholders
- Support for {{variable}} syntax
- Real estate specific categories
- Version control for templates
- Preview with example data

### 6. Contract Generation Engine
- Parse templates
- Extract variables
- Substitute with client + property data
- Generate PDF and DOCX
- Track generation history

### 7. RAG Search System
- Full-text search across contracts
- Search by client, property, date, amount
- Fuzzy matching for names
- Filter by status, template, date range
- Quick access to contract history

### 8. Analytics & Reporting
- Contract volume by time period
- Total contract values
- Most used templates
- Client acquisition sources
- Staff productivity metrics

---

## Technical Architecture

### Backend (Django)
- **apps/core**: Organizations, Clients, DataSources
- **apps/documents**: Templates, Generated Contracts
- **apps/users**: User authentication, profiles
- **apps/ai**: RAG search, text extraction

### Services
- **DataImportService**: Import from Excel, CSV, Google Sheets
- **ContractSearchService**: RAG-powered search
- **ContractGeneratorService**: Template processing
- **ClientSearchService**: Client lookup and management

### Database Models
- Organization (real estate company)
- OrganizationMember (user roles)
- Client (buyers, sellers, tenants)
- DataSource (Excel, Google Drive connections)
- ContractTemplate (reusable templates)
- GeneratedContract (actual contracts)

---

## Future Enhancements

1. **E-Signature Integration**: DocuSign, HelloSign
2. **Email Automation**: Auto-send contracts to clients
3. **Mobile App**: Generate contracts on-the-go
4. **AI Clause Suggestions**: Recommend clauses based on transaction type
5. **Compliance Checking**: Validate contracts against regulations
6. **Multi-language Support**: Generate contracts in different languages
7. **Advanced Analytics**: Predictive insights
8. **CRM Integration**: Sync with Salesforce, HubSpot
9. **Calendar Integration**: Track important dates
10. **Notification System**: Alert staff about pending contracts

---

## Security & Compliance

- Multi-tenant data isolation
- Role-based access control (RBAC)
- Encrypted data storage
- Audit logs for all actions
- GDPR compliance
- SOC 2 compliance ready
- Regular backups
- Secure file storage
