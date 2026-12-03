# 🏥 MediCare Health — Smart Hospital Appointment Booking &amp; Rule Triage

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Flask 3.1](https://img.shields.io/badge/framework-Flask%203.1-black.svg)](https://flask.palletsprojects.com/)
[![SQLite 3](https://img.shields.io/badge/database-SQLite%203-003B57.svg)](https://www.sqlite.org/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![CI Tests](https://img.shields.io/badge/tests-14%20passed%20%28100%25%29-brightgreen.svg)](test_app.py)

A professional-grade hospital appointment booking web application built with **Python Flask**, **SQLite 3**, and a **Rule-Based Triage Engine**. The system analyzes patient complaints and symptoms in real time, automatically segregates them to the concerned medical specialist, generates hospital OPD access passes with digital check-in codes, and provides a powerful administration suite for clinical operations.

---

## 📋 Table of Contents
- [Architecture &amp; Design Overview](#-architecture--design-overview)
- [Rule-Based Clinical Triage Engine](#-rule-based-clinical-triage-engine)
- [Key Features](#-key-features)
  - [Patient Experience](#patient-experience)
  - [Hospital Administration Portal](#hospital-administration-portal)
- [Project Directory Layout](#-project-directory-layout)
- [Database Schema](#-database-schema)
- [Getting Started](#-getting-started)
- [Admin Demo Credentials](#-admin-demo-credentials)
- [Automated Testing &amp; Verification](#-automated-testing--verification)

---

## 🏛 Architecture &amp; Design Overview

```
                      +------------------------------------------+
                      |         Patient Complaint Input          |
                      |  (Symptoms, Demographics, Description)   |
                      +--------------------+---------------------+
                                           |
                                           v
                      +------------------------------------------+
                      |        Rule-Based Triage Engine          |
                      |           (rule_engine.py)               |
                      |  - Weighted Multi-Word Pattern Matching  |
                      |  - Age-Based Pediatric Priority (Age<14) |
                      |  - Clinical Rationale Explanation        |
                      +--------------------+---------------------+
                                           |
                                           v
             +-----------------------------+-----------------------------+
             |                                                           |
             v                                                           v
+--------------------------+                               +--------------------------+
|   Specialty Allocation   |                               |    Doctor Assignment     |
| (10 Clinical Divisions)  |                               |   (On-Duty Availability) |
+------------+-------------+                               +-------------+------------+
             |                                                           |
             +-----------------------------+-----------------------------+
                                           |
                                           v
                      +------------------------------------------+
                      |       SQLite 3 Relational Database       |
                      |    (patients, doctors, appointments)     |
                      +--------------------+---------------------+
                                           |
                         +-----------------+-----------------+
                         |                                   |
                         v                                   v
             +-----------------------+           +-----------------------+
             |  Patient OPD Pass     |           |  Admin Control Suite  |
             |  - QR Code & Barcode  |           |  - Sorting & Filter   |
             |  - Print Optimization |           |  - Doctor Reassign    |
             |  - Prep Instructions  |           |  - CSV Roster Export  |
             +-----------------------+           +-----------------------+
```

---

## 🧠 Rule-Based Clinical Triage Engine

The system uses an expert knowledge base (`rule_engine.py`) with clinical rules mapping symptoms to **10 hospital departments**:

| Specialty | Sample Symptom Triggers | Clinical Focus |
|:---|:---|:---|
| **Cardiology** | Chest pain, heart palpitations, shortness of breath, angina, high BP | Heart diseases, circulation &amp; blood pressure |
| **Dermatology** | Skin rash, itching, eczema, severe acne, hair fall, dermatitis, fungal | Skin conditions, allergies &amp; aesthetic health |
| **Neurology** | Migraine, severe headache, dizziness, seizures, numbness, tremors | Nervous system, brain conditions &amp; nerve pain |
| **Orthopedics** | Joint pain, knee pain, fractures, backache, spine issues, arthritis | Musculoskeletal system &amp; joint mobility |
| **Pediatrics** | Infant fever, toddler cold, growth check, or **Patient Age &lt; 14** | Specialized infant, child &amp; adolescent health |
| **ENT** | Earache, hearing loss, sinus/sinusitis, sore throat, tonsillitis | Ear, nose, throat &amp; hearing disorders |
| **Gastroenterology** | Stomach pain, acid reflux, heartburn, ulcers, vomiting, liver issues | Digestive health &amp; gastroenterological illness |
| **Ophthalmology** | Eye pain, blurred vision, cataract, glaucoma, redness, eye strain | Vision care, refractive conditions &amp; eye health |
| **Pulmonology** | Chronic cough, asthma, bronchitis, wheezing, chest congestion | Respiratory illnesses &amp; lung conditions |
| **General Medicine** | Viral fever, fatigue, body aches, routine checkup, general malaise | Primary care &amp; comprehensive assessment |

---

## ✨ Key Features

### Patient Experience
- **Interactive 3-Step Wizard**: Progressively guides the patient through information entry, symptom description, and time selection.
- **Real-Time Live Assistant**: As the patient types, an AJAX preview evaluates the text and displays the predicted department, match confidence, humanized rationale, and active specialists.
- **Authentic OPD Hospital Pass**: Includes a printable digital pass with QR code and simulated barcode for reception kiosks, consultation room info, and prep checklist.
- **Booking Tracker**: Fast lookup using phone number or appointment reference number (`APT-2026...`).

### Hospital Administration Portal
- **Role-Based Access**: Protected session authentication for hospital administrative staff.
- **Executive Analytics Dashboard**: Visual department patient segregation distribution, status pills, and live activity feeds.
- **Flexible Appointment Sorting**: Sort by appointment date, patient name, doctor, department, or status (ascending/descending).
- **Specialty Segregation &amp; Filters**: Filter by medical department, doctor, status, or search keywords.
- **Dynamic Doctor Reassignment**: Reassign any patient appointment to another specialist with a single click.
- **CSV Data Export**: One-click download of the complete or filtered appointment list as a CSV file.
- **Medical Staff Management**: Add new doctors, remove doctors safely, and toggle real-time availability (*Available* vs *Unavailable / On Leave*).
- **Patient Directory**: Track unique registered patients, contact info, total visits, and appointment histories.

---

## 📁 Project Directory Layout

```
hospital_booking_app/
├── .github/
│   ├── workflows/
│   │   └── ci.yml               # Automated GitHub Actions test pipeline
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md        # Bug reporting format
│   │   └── feature_request.md   # Feature suggestions format
│   └── pull_request_template.md # PR guidelines and checklist
├── static/
│   ├── css/
│   │   └── styles.css           # Plus Jakarta Sans styling, cards, and print styles
│   └── js/
│       └── app.js               # Toast notifications, modal shortcuts, and client scripts
├── templates/
│   ├── base.html                # Navigation, flash toast alerts, and footer
│   ├── index.html               # Hero with patient storytelling and doctor cards
│   ├── book.html                # 3-step booking flow with live triage assistant
│   ├── confirmation.html        # Hospital OPD pass with QR code and barcode
│   ├── status.html              # Searchable appointment tracker
│   └── admin/
│       ├── login.html           # Admin authentication
│       ├── dashboard.html       # Analytics overview with department segregation bars
│       ├── appointments.html    # Sortable/filterable table with doctor change modal
│       ├── doctors.html         # Staff management & one-click availability toggle
│       └── patients.html        # Registered patient directory & history
├── app.py                       # Core Flask application, APIs, and routes
├── database.py                  # SQLite 3 schema, migrations, and seed data
├── rule_engine.py               # Rule-based clinical triage engine
├── test_app.py                  # 14 unit and integration tests
├── verify_pages.py              # Automated route verification
├── pyproject.toml               # Package configuration
├── requirements.txt             # Project dependencies
├── CONTRIBUTING.md              # Contribution standards
├── LICENSE                      # Permissive open source license
└── README.md                    # Project documentation
```

---

## 🗄 Database Schema

The application uses an SQLite 3 database (`hospital.db`) with relational integrity:

- **`admins`**: `id`, `username`, `password_hash`, `created_at`
- **`doctors`**: `id`, `name`, `department`, `specialization`, `qualification`, `experience_years`, `phone`, `email`, `fee`, `is_available`, `rating`, `reviews_count`, `languages`, `room_no`, `created_at`
- **`patients`**: `id`, `name`, `age`, `gender`, `phone`, `email`, `address`, `created_at`
- **`appointments`**: `id`, `appointment_number` (UNIQUE), `patient_id` (FK), `doctor_id` (FK), `department`, `problem_description`, `triage_reason`, `appointment_date`, `time_slot`, `status`, `created_at`

---

## 🚀 Getting Started

### Prerequisites
- Python 3.10 or higher
- PowerShell (Windows) or Terminal (macOS/Linux)

### Installation

1. Navigate to the project directory:
   ```bash
   cd hospital_booking_app
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Launch the application:
   ```bash
   python app.py
   ```

4. Open in your browser:
   - **Patient Home**: [http://127.0.0.1:5000](http://127.0.0.1:5000)
   - **Book Appointment**: [http://127.0.0.1:5000/book](http://127.0.0.1:5000/book)
   - **Track Status**: [http://127.0.0.1:5000/status](http://127.0.0.1:5000/status)
   - **Admin Portal**: [http://127.0.0.1:5000/admin/login](http://127.0.0.1:5000/admin/login)

---

## 🔐 Admin Demo Credentials

| Role | Username | Password |
|:---|:---|:---|
| **Hospital Administrator** | `lucky` | `123` |

*(A quick auto-fill button is provided on the admin login page for demonstration ease).*

---

## 🧪 Automated Testing &amp; Verification

Run the test suite:
```bash
python test_app.py
```
*Output: 14 tests covering rule triage, age triggers, booking flow, doctor reassignment, availability toggling, and CSV export pass with 100% success.*

Verify all web endpoints:
```bash
python verify_pages.py
```
*Output: All 10 public and administrative endpoints respond with HTTP 200 OK.*
