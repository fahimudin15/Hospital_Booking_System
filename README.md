# Hospital Management Backend API

Production-ready RESTful API for managing hospital operations (patients, doctors, appointments, medical records, and billing) built with Flask.

## Tech Stack
- Python 3.11
- Flask
- Flask-RESTful / Blueprints
- Flask-JWT-Extended
- SQLAlchemy ORM
- PostgreSQL (SQLite for local dev)
- Marshmallow
- Flask-Migrate
- Gunicorn

## Quick Start

```bash
# Create virtualenv and install dependencies
pip install -r requirements.txt

# Set environment variables (example)
set FLASK_APP=app.wsgi:create_app
set FLASK_ENV=development
set DATABASE_URL=sqlite:///hospital.db  # for local dev
set JWT_SECRET_KEY=change-me

# Initialize DB
flask db init
flask db migrate -m "Initial migration"
flask db upgrade

# Run server
flask run
```

For production, configure `DATABASE_URL`, `JWT_SECRET_KEY`, and run via Gunicorn, e.g.:

```bash
gunicorn -w 4 -b 0.0.0.0:8000 "app.wsgi:create_app()"
```
