# Vendora360

### Vendor Management & E-Invoicing System

Vendora360 is a multi-tenant Vendor Management and E-Invoicing platform designed to streamline vendor onboarding, invoice processing, financial approvals, and payment tracking.

The platform aims to help organizations manage their vendor relationships and financial workflows through a centralized system with role-based access control, organization-level data isolation, and AI-assisted invoice processing.

**Project Status:** 🚧 Under Active Development

---

## Project Overview

Vendora360 is being developed as a full-stack web application using Python, Django REST Framework, React.js, and PostgreSQL.

The system is designed around a multi-company architecture, allowing multiple organizations to manage their vendors, invoices, approvals, and payments independently.

The long-term objective is to incorporate AI and machine learning capabilities to improve invoice data extraction, duplicate detection, anomaly identification, and financial analytics.

## Key Objectives

- Centralize vendor registration and management.
- Digitize invoice submission and processing.
- Implement role-based access control.
- Maintain secure organization-level data isolation.
- Streamline invoice review and approval workflows.
- Track full and partial vendor payments.
- Provide financial dashboards and reporting.
- Introduce AI-assisted document processing and analytics.

---

## User Roles

Vendora360 is designed to support the following roles:

| Role            | Responsibilities                                            |
| --------------- | ----------------------------------------------------------- |
| Super Admin     | Platform-wide administration and organization management    |
| Company Admin   | Organization administration and user management             |
| Finance Manager | Financial review and invoice approval                       |
| Finance Staff   | Vendor management and invoice processing                    |
| Vendor          | Vendor profile management and invoice submission            |
| Auditor         | Read-only access to financial records and audit information |

Organization-specific membership roles are maintained separately from the global user account, allowing users to have different permissions across organizations.

---

## Core Features

### 1. Organization Management

- Organization registration and management.
- Organization-specific user memberships.
- Multi-tenant architecture.
- Organization-level access permissions.

### 2. Vendor Management

- Vendor registration and onboarding.
- Vendor contact and business information.
- Tax registration details.
- Vendor approval status tracking.
- Organization-specific vendor records.

### 3. Invoice Management — Planned

- Invoice submission and document upload.
- Invoice item and tax information.
- Invoice validation.
- Duplicate invoice detection.
- Invoice status tracking.

### 4. Approval Workflow — Planned

- Finance review.
- Manager approval and rejection.
- Approval history.
- Audit trail of financial actions.

### 5. Payment Management — Planned

- Full and partial payment recording.
- Payment history.
- Outstanding balance tracking.
- Payment status management.

### 6. AI and Machine Learning — Planned

- OCR-based invoice data extraction.
- AI-assisted invoice validation.
- Duplicate invoice identification.
- Invoice anomaly detection.
- Financial analytics and predictive insights.

AI-generated results will support human review rather than automatically determine fraud or financial misconduct.

### 7. Analytics and Reporting — Planned

- Organization-level financial dashboards.
- Invoice and payment summaries.
- Vendor performance insights.
- Exportable reports.

---

## Technology Stack

### Backend

- Python
- Django
- Django REST Framework
- Django ORM
- PostgreSQL
- RESTful API architecture

### Frontend

- React.js
- JavaScript
- Bootstrap
- React Router
- Axios

### Authentication and Security

- Custom Django User Model
- Role-Based Access Control (RBAC)
- Organization-level permissions
- JWT Authentication (planned)
- Tenant data isolation

### AI and Data Analytics

- Pandas
- NumPy
- Scikit-learn
- Tesseract OCR / Document AI (planned)

### Background Processing and Deployment

- Celery (planned)
- Redis (planned)
- Docker (planned)
- Cloud deployment (planned)

---

## Project Architecture

```text
Vendora360/
│
├── backend/
│   ├── config/
│   ├── accounts/
│   ├── organizations/
│   ├── vendors/
│   └── manage.py
│
├── frontend/
│
├── ai_ml/
│
├── docs/
│
├── .gitignore
├── .env
├── requirements.txt
└── README.md
```

### Backend Applications

| Application   | Responsibility                         |
| ------------- | -------------------------------------- |
| accounts      | User accounts and authentication       |
| organizations | Organization and membership management |
| vendors       | Vendor registration and management     |
| invoices      | Invoice processing (planned)           |
| approvals     | Invoice approval workflow (planned)    |
| payments      | Payment tracking (planned)             |
| auditlogs     | Audit history (planned)                |
| analytics     | Financial analytics (planned)          |
| ai_services   | AI and ML functionality (planned)      |

---

## Current Development Progress

| Component                         | Status      |
| --------------------------------- | ----------- |
| Python virtual environment        | Completed   |
| Django project configuration      | Completed   |
| PostgreSQL integration            | Completed   |
| Custom User Model                 | Completed   |
| Django Admin configuration        | Completed   |
| Organization Model                | Completed   |
| Membership Model                  | Completed   |
| Organization permission checks    | Completed   |
| Vendor Model                      | Completed   |
| Vendor REST API                   | Implemented |
| Organization-scoped vendor access | Implemented |
| Vendor model and API tests        | Passing     |
| JWT authentication                | Planned     |
| Invoice Management                | Planned     |
| Approval Workflow                 | Planned     |
| Payment Management                | Planned     |
| React Frontend                    | Planned     |
| AI Integration                    | Planned     |
| Docker and Deployment             | Planned     |

---

## Local Development Setup

### Prerequisites

Install the following:

- Python 3.14
- PostgreSQL
- Node.js and npm
- Git
- Visual Studio Code (recommended)

### 1. Clone the repository

```bash
git clone https://github.com/Aparna202596/Vendora360.git
cd Vendora360
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install Python dependencies

```powershell
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```dotenv
SECRET_KEY=your_django_secret_key
DEBUG=True

DB_NAME=vendora360_db
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=127.0.0.1
DB_PORT=5432
```

Use your actual PostgreSQL connection settings. Never commit `.env` to GitHub.

### 5. Create the PostgreSQL database

Connect to PostgreSQL and execute:

```sql
CREATE DATABASE vendora360_db;
```

Configure a database user with the necessary database and schema privileges.

### 6. Apply database migrations

From the backend directory:

```powershell
cd backend
python manage.py migrate
```

### 7. Create a Super Admin account

```powershell
python manage.py createsuperuser
```

### 8. Start the Django development server

```powershell
python manage.py runserver
```

Django Admin:

http://127.0.0.1:8000/admin/

Backend API base URL:

http://127.0.0.1:8000/api/v1/

---

## API Endpoints

Current vendor endpoints:

| Method | Endpoint                                                | Description               |
| ------ | ------------------------------------------------------- | ------------------------- |
| GET    | `/api/v1/organizations/{organization_id}/vendors/`      | List organization vendors |
| POST   | `/api/v1/organizations/{organization_id}/vendors/`      | Register a vendor         |
| GET    | `/api/v1/organizations/{organization_id}/vendors/{id}/` | Retrieve vendor details   |
| PUT    | `/api/v1/organizations/{organization_id}/vendors/{id}/` | Update vendor             |
| PATCH  | `/api/v1/organizations/{organization_id}/vendors/{id}/` | Partially update vendor   |
| DELETE | `/api/v1/organizations/{organization_id}/vendors/{id}/` | Delete vendor             |

Access is restricted through authentication, active organization membership, and organization-scoped querysets.

---

## Testing

Run all backend tests:

```powershell
python manage.py test
```

Run organization tests:

```powershell
python manage.py test organizations
```

Run vendor tests:

```powershell
python manage.py test vendors
```

Check Django configuration:

```powershell
python manage.py check
```

---

## Security Considerations

Vendora360 is being designed with security as a core architectural requirement.

- Organization-level data isolation.
- Server-side permission enforcement.
- Custom authentication model.
- Restricted vendor creation permissions.
- Database-level uniqueness constraints.
- Secure handling of environment variables.
- Audit logging for financial operations (planned).
- Human verification of AI-extracted financial information.

---

## Future Development Roadmap

**Phase 1 — Foundation**

- Django and PostgreSQL setup.
- User and organization management.
- Vendor management.
- Initial API development and testing.

**Phase 2 — Core Business Workflows**

- Invoice management.
- Purchase order management.
- Approval workflows.
- Payment tracking.
- Notifications and audit logs.

**Phase 3 — Frontend and Intelligence**

- React application.
- Role-specific dashboards.
- Invoice OCR integration.
- AI-assisted validation.
- Financial analytics.

**Phase 4 — Production Readiness**

- Advanced testing and security.
- Celery and Redis integration.
- Docker containerization.
- Cloud deployment.
- Documentation and demonstration.

---

## Project Purpose

Vendora360 is a portfolio-oriented full-stack development project focused on solving practical business problems through web application development, database design, API engineering, data analytics, and applied AI.

It is being developed to demonstrate end-to-end software engineering capabilities, from backend architecture and relational database management to frontend integration and intelligent business workflows.

---

## Author

**GitHub:** [Aparna202596](https://github.com/Aparna202596)

**Repository:** [Vendora360](https://github.com/Aparna202596/Vendora360)

---

_Vendora360 — Simplifying Vendor Management and Financial Operations._
