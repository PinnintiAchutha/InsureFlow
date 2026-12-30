"""Customer KYC completeness checker."""
from customers.models import Customer


def check_customer_kyc_completeness(customer: Customer) -> dict:
    """Verify whether essential KYC fields (email, phone, address, nominee) are populated."""
    missing = []
    if not customer.email:
        missing.append("email")
    if not customer.phone:
        missing.append("phone")
    if not customer.address_line1:
        missing.append("address_line1")
    if not customer.nominee_name:
        missing.append("nominee_name")
    return {"is_complete": len(missing) == 0, "missing_fields": missing}
