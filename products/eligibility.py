"""Product applicant age eligibility checker."""
from products.models import InsuranceProduct


def is_applicant_eligible_by_age(product: InsuranceProduct, age: int) -> bool:
    """Check if applicant age is within product min_age and max_age."""
    return product.min_age <= age <= product.max_age
