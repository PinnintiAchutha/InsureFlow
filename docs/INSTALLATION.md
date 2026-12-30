# InsureFlow Installation Guide

## Prerequisites
- Python 3.11+
- pip / virtualenv
- PostgreSQL 16 (optional for production; SQLite is used by default for local development)

## Local Setup
```bash
git clone https://github.com/PinnintiAchutha/InsureFlow.git
cd InsureFlow
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python scripts/seed_demo_data.py
python manage.py runserver
```

Zero external API keys are required.
