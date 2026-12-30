# InsureFlow – Enterprise Insurance Management Platform

InsureFlow is a complete, locally-operable, enterprise-grade Insurance Management Platform built with Python, Django, Django REST Framework, Bootstrap 5, Chart.js, Pandas, NumPy, Scikit-learn, and Pytest.

## Key Principles
- **100% Local Operation**: Zero external API keys, zero paid API dependencies.
- **Simulated Local Payment Ledger**: All billing, receipts, installments, and refunds use an internal local ledger (no real money transfers).
- **Internal Rule-Based Underwriting & Premium Engine**: Clearly documented local rules and statistical models, not actual insurer-approved quotations or professional underwriting decisions.
- **Full Lifecycle Coverage**: Policy creation, customers, premium calculation, claims, underwriting, payments, renewals, agents, documents, notifications, analytics, financial reporting, and administration.

## Quick Start
```bash
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Running Tests
```bash
pytest
```
