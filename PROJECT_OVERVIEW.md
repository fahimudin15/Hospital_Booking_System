# Hospital Management Backend API – Project Overview

## 1. Purpose

This project is a production-style RESTful backend for a Hospital Management System, built with Flask and SQLAlchemy. It manages:

- **Authentication & Authorization** (admin, doctor, patient)
- **Patients** (profiles, listing)
- **Doctors** (profiles, specialties, availability)
- **Appointments** (booking, statuses, double-booking protection)
- **Medical Records** (doctor-authored, patient history)
- **Billing** (per-appointment bills, payment status)

The API is JSON-only and designed to be deployed behind Gunicorn with PostgreSQL in production and SQLite for local development.

---

## 2. Tech Stack

- **Language**: Python 3.11
- **Framework**: Flask (app factory + blueprints)
- **Auth**: Flask-JWT-Extended (JWT access tokens)
- **ORM**: Flask-SQLAlchemy (SQLAlchemy 2.x)
- **Migrations**: Flask-Migrate (Alembic)
- **Validation**: Marshmallow + marshmallow-sqlalchemy
- **DB**:
  - Local dev: SQLite (`DATABASE_URL=sqlite:///hospital_dev.db`)
  - Production: PostgreSQL (`DATABASE_URL=postgresql+psycopg2://...`)
- **Process manager / WSGI**: Gunicorn (for production)

---

## 3. Project Structure

```text
Hospital_Booking_system/
├── app/
│   ├── __init__.py          # create_app factory, extension + blueprint registration
│   ├── config.py            # environment configs (Dev/Testing/Prod)
│   ├── extensions.py        # db, ma, migrate, jwt
│   ├── models/              # SQLAlchemy models
│   ├── schemas/             # Marshmallow schemas
│   ├── routes/              # Flask blueprints (auth, patients, doctors, etc.)
│   ├── utils/               # helpers (auth, pagination, responses, error handlers)
│   └── wsgi.py              # WSGI entrypoint (for Gunicorn)
├── migrations/              # Alembic / Flask-Migrate scripts
├── tests/                   # (placeholder for tests)
├── requirements.txt         # Python dependencies
├── README.md                # Quickstart
├── PROJECT_OVERVIEW.md      # This file – architecture & explanation
└── Hospital_API.postman_collection.json  # Postman collection
```

---

## 4. Application Initialization

### 4.1 `create_app` factory (`app/__init__.py`)

The app uses the **application factory pattern**:

- Reads configuration from `config.py` (based on `FLASK_ENV` or argument).
- Initializes extensions:
  - `db` (SQLAlchemy)
  - `ma` (Marshmallow)
  - `migrate` (Flask-Migrate)
  - `jwt` (Flask-JWT-Extended)
- Registers:
  - Blueprints: `auth`, `patients`, `doctors`, `appointments`, `medical-records`, `billing`.
  - Centralized error handlers (HTTP, validation, generic).

### 4.2 WSGI Entry (`app/wsgi.py`)

Exposes `create_app()` for Flask CLI and WSGI servers (e.g. Gunicorn):

```bash
# Example production command
DATABASE_URL=postgresql+psycopg2://user:pass@host:5432/db_name \
JWT_SECRET_KEY=your-secret-key \
gunicorn -w 4 -b 0.0.0.0:8000 "app.wsgi:create_app()"
```

---

## 5. Database Design

### 5.1 Core Models

All models live in `app/models/` and are imported via `app.models`.

- **User** (`users`)
  - Fields: `id`, `email` (unique), `password_hash`, `full_name`, `role`, `is_active`, `created_at`, `updated_at`.
  - Enum `UserRole`: `admin`, `doctor`, `patient`.
  - Passwords hashed with Werkzeug (`set_password`, `check_password`).
  - Relations:
    - One-to-one: `User.patient`
    - One-to-one: `User.doctor`

- **Patient** (`patients`)
  - FK `user_id` (unique, non-null) → `users.id`.
  - Profile fields: `date_of_birth`, `gender`, `address`, `phone`, `emergency_contact`.
  - Relations:
    - `appointments` (one-to-many)
    - `medical_records` (one-to-many)
    - `bills` (one-to-many)

- **Doctor** (`doctors`)
  - FK `user_id` (unique, non-null) → `users.id`.
  - Fields: `specialty` (indexed), `bio`, `availability` (string description of schedule).
  - Relations:
    - `appointments` (one-to-many)
    - `medical_records` (one-to-many)
    - `bills` (one-to-many)

- **Appointment** (`appointments`)
  - Enum `AppointmentStatus`: `pending`, `confirmed`, `cancelled`, `completed`.
  - FK `patient_id` → `patients.id`.
  - FK `doctor_id` → `doctors.id` (indexed).
  - Fields: `scheduled_time` (indexed), `status` (Enum), `reason`, `created_at`.
  - Relations:
    - `medical_records` (one-to-many)
    - `bills` (one-to-many)
  - Constraints:
    - `UniqueConstraint("doctor_id", "scheduled_time", name="uq_doctor_time_no_double_booking")` – prevents double-booking a doctor at the same time.

- **MedicalRecord** (`medical_records`)
  - FK `patient_id` → `patients.id`.
  - FK `doctor_id` → `doctors.id`.
  - Optional FK `appointment_id` → `appointments.id`.
  - Fields: `diagnosis`, `prescriptions`, `notes`, `created_at`.

- **Bill** (`bills`)
  - FK `appointment_id` → `appointments.id` (unique – one bill per appointment).
  - FK `patient_id` → `patients.id`.
  - FK `doctor_id` → `doctors.id`.
  - Fields: `amount` (decimal), `currency`, `is_paid` (indexed), `created_at`.

### 5.2 Relationships & Indexes

- Unique + foreign key constraints enforce referential integrity and **no double booking**.
- Indexed fields: `email`, `role`, `doctor_id`, `scheduled_time`, `specialty`, `is_paid` to support common queries.

---

## 6. Database Creation & Migrations

### 6.1 Local Development (SQLite)

From the project root (`Hospital_Booking_system`), in **PowerShell**:

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Environment variables
$env:FLASK_APP = "app:create_app"
$env:FLASK_ENV = "development"
$env:DATABASE_URL = "sqlite:///hospital_dev.db"
$env:JWT_SECRET_KEY = "change-me"  # use a strong secret in real envs

# 3. Initialize migrations (only once)
flask db init

# 4. Generate initial migration
flask db migrate -m "initial"

# 5. Apply migrations (create tables)
flask db upgrade
```

This creates the `migrations/` directory and generates an Alembic migration script reflecting the current models.

### 6.2 Updating the Schema

When you modify models:

```powershell
# Detect changes and generate new migration script
flask db migrate -m "describe change here"

# Apply the migration
flask db upgrade
```

### 6.3 Switching to PostgreSQL

Set `DATABASE_URL` to a PostgreSQL connection string:

```powershell
$env:DATABASE_URL = "postgresql+psycopg2://user:password@host:5432/hospital_db"

# Run migrations against Postgres
flask db upgrade
```

---

## 7. Authentication & Authorization

### 7.1 JWT Authentication

- Implemented with **Flask-JWT-Extended**.
- `POST /api/auth/login` returns an `access_token`.
- Token includes:
  - `sub`: user ID
  - `role`: user role (`admin`, `doctor`, `patient`)

Clients send the token via HTTP header:

```http
Authorization: Bearer <access_token>
```

### 7.2 Roles & Access Control

- Decorator `@role_required(*roles)` in `app/utils/auth.py`:
  - Ensures a valid JWT.
  - Checks the `role` claim against allowed roles.
  - Returns HTTP 403 if insufficient permissions.

Examples:

- Patients can only see/update their own patient profile and records.
- Doctors can see patients they are assigned records/appointments for.
- Admins can access global listings (all patients, all appointments, all bills).

---

## 8. API Layers & Validation

### 8.1 Schemas (Marshmallow)

Each resource has corresponding schemas in `app/schemas/`:

- **Users**: registration & login.
- **Patients / Doctors**: create + update schemas.
- **Appointments**: create appointment, update status (with allowed statuses enforced).
- **Medical Records / Bills**: input validation and output serialization.

Schemas ensure:

- Required fields are present.
- Types and formats are correct (e.g., `email`, `DateTime`).
- Domain rules (e.g., appointment status allowed values).

### 8.2 Routes (Blueprints)

- `app/routes/*.py` implement REST endpoints with:
  - **HTTP methods** (`GET`, `POST`, `PATCH`, `DELETE`).
  - **Pagination** via `paginate_query()` helper.
  - **Standard JSON responses** from `utils.responses`.
  - **Role-based decorators** for access control.

All routes are registered in `app/routes/__init__.py` with `/api/...` prefixes.

---

## 9. Running & Testing the API

### 9.1 Run Locally

```powershell
# Ensure env variables are still set
$env:FLASK_APP = "app:create_app"
$env:FLASK_ENV = "development"
$env:DATABASE_URL = "sqlite:///hospital_dev.db"
$env:JWT_SECRET_KEY = "change-me"

# Start the dev server
flask run
```

API base URL: `http://127.0.0.1:5000`.

### 9.2 Postman Collection

- File: `Hospital_API.postman_collection.json` in the project root.
- Import in Postman to get ready-made requests for:
  - Auth (register/login)
  - Patients
  - Doctors
  - Appointments
  - Medical Records
  - Billing
- Uses environment variables: `base_url`, `access_token`.

---

## 10. Extensibility

- Add more tables (e.g., departments, rooms) by defining new SQLAlchemy models and running new migrations.
- Extend roles or permissions by adjusting `UserRole` and `role_required` checks.
- Improve scheduling and availability by replacing the `Doctor.availability` string with a dedicated schedule table.

This file serves as a high-level reference for how the project is structured, how the database is created and managed, and how the main components interact.
