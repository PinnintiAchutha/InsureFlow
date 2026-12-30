# InsureFlow User Manual, Developer Guide, Testing & Deployment

## User Roles
- **Administrator**: Full platform governance, system configuration, backups, user/audit oversight.
- **Staff**: Customer verification, policy activation, underwriting review, claims settlement, reporting.
- **Agent**: Customer onboarding, policy creation, commission & performance tracking.
- **Customer**: Policy viewing, quote calculation, claim submission, document downloads, notifications.

## Testing
```bash
python -m pytest
python -m pytest --cov=. --cov-report=term-missing
```

## Docker Deployment
```bash
docker compose up --build -d
```
