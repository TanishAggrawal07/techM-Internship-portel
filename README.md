# Tech Mahindra Internship Referral Portal

An enterprise-grade Internship Referral Portal developed during the Tech Mahindra Internship. The application digitizes the complete internship lifecycle, from candidate registration to internship completion, following the official Tech Mahindra SOP.

---

## Overview

The portal manages the complete internship workflow for:

- Technical Internships
- Non-Technical Internships
- Offshore Internships
- Onshore Internships
- Paid & Unpaid Internship Programs

The workflow includes candidate registration, compliance validation, automated routing, approvals, interview management, onboarding, performance evaluation, and internship closure.

---

## Features

### Candidate Portal
- Candidate Registration
- Candidate Application Form (CAF)
- Document Upload
- Application Tracking
- Offer Acceptance
- Profile Management

### Workflow Management
- Compliance Validation
- Region & Country Rules
- Application Window Validation
- Automated Routing
- Multi-Level Approvals
- SME Evaluation
- Campus QC
- Offer Generation
- Onboarding
- 30-Day Performance Review
- Internship Exit Management

### Mock Enterprise Integrations
- GID Generation
- Asset Allocation
- Email Notifications
- Audit Logs

### Dashboards
- Candidate
- WFM SPOC
- WFM Service Line Head
- Campus Head
- COO
- CPO
- Campus Team
- Offer Desk
- HR Associate Services
- RPA Team
- Reporting Manager
- HUB/TIM Team

---

## Technology Stack

### Frontend
- HTML5
- Bootstrap 5.3
- JavaScript
- CSS3

### Backend
- Python
- Django 4.2

### Database
- SQLite (Development)
- MySQL / Cloud SQL (Production)

### Cloud
- Google Cloud Run
- Google Cloud Storage
- Docker

---

## Project Structure

```
accounts/
approvals/
campus_qc/
candidates/
dashboard/
feedback/
interviews/
notifications/
offers/
onboarding/
static/
templates/
techm_internship/
manage.py
Dockerfile
cloudbuild.yaml
requirements.txt
```

---

## Installation

Clone the repository

```bash
git clone https://github.com/TanishAggrawal07/techM-Internship-portel.git
```

Move into the project

```bash
cd techM-Internship-portel
```

Create Virtual Environment

```bash
python -m venv venv
```

Activate Virtual Environment

### Windows

```bash
venv\Scripts\activate
```

Install Dependencies

```bash
pip install -r requirements.txt
```

Run Migrations

```bash
python manage.py migrate
```

Seed Sample Data

```bash
python manage.py seed_data
```

Run the Server

```bash
python manage.py runserver
```

Open

```
http://127.0.0.1:8000
```

---

## Default Login Credentials

Password for all users

```
Pass@123
```

Available Users

| Role | Username |
|------|----------|
| Candidate | candidate |
| WFM SPOC | wfm_spoc |
| WFM Service Line Head | wfm_sl_head |
| Campus Head | campus_head |
| COO | coo_approver |
| CPO | cpo_approver |
| Campus Team | campus_team |
| Offer Desk | offer_desk |
| HR Associate Services | hras |
| RPA Team | rpa_team |
| Reporting Manager | reporting_manager |
| HUB/TIM Team | hub_tim |

---

## Deployment

The application is production-ready for Google Cloud Platform.

Includes:

- Dockerfile
- cloudbuild.yaml
- Cloud SQL Support
- Google Cloud Storage Support
- Environment Variable Configuration
- Cloud Run Deployment Ready

---

## Verification

The project has undergone:

- Django System Checks
- Database Migration Verification
- End-to-End Workflow Validation
- Production Readiness Verification
- Docker Build Validation
- Cloud Run Configuration Validation
- Automated Test Suite Execution

Production readiness improvements included security/configuration hardening, CAF validation fixes, Docker build fixes, and Cloud Run compatibility updates. :contentReference[oaicite:0]{index=0}

---

## Internship Workflow

```
Candidate Registration
        ↓
CAF Submission
        ↓
Compliance Validation
        ↓
Automated Routing
        ↓
WFM Review
        ↓
Approval Workflow
        ↓
SME Evaluation
        ↓
Campus QC
        ↓
Offer Generation
        ↓
Offer Acceptance
        ↓
Onboarding
        ↓
30-Day Review
        ↓
Internship Completion
```

---

## Developed For

**Tech Mahindra Internship Project**

Enterprise Internship Referral Portal following the official SOP and workflow guidelines.

---

## Author

**Tanish Aggrawal**

B.Tech CSE
