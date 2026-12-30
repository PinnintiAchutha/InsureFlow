"""Customer income-tier segmentation utilities."""
from decimal import Decimal
from customers.models import Customer


def classify_customer_income_tier(customer: Customer) -> str:
    """Classify customer into local analytical income tiers."""
    inc = customer.annual_income or Decimal("0.00")
    if inc >= Decimal("150000.00"):
        return "ENTERPRISE_HIGH"
    if inc >= Decimal("75000.00"):
        return "MID_MARKET"
    return "STANDARD"
