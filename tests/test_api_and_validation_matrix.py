"""Parameterized validation, utility, and role-permission matrix tests."""
from decimal import Decimal
import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from authentication.models import User, UserRole
from core.utils import format_currency, generate_reference_number, validate_file_extension, validate_file_size
from policies.models import PaymentFrequency
from premiums.services import calculate_premium
from products.models import InsuranceCategory, InsuranceProduct
from products.services import seed_default_products


@pytest.mark.parametrize("ext", [".pdf", ".png", ".jpg", ".jpeg", ".doc", ".docx", ".csv", ".xlsx"])
def test_allowed_file_extensions_pass(ext):
    f = SimpleUploadedFile(f"sample{ext}", b"content")
    validate_file_extension(f)


@pytest.mark.parametrize("ext", [".exe", ".bat", ".sh", ".ps1", ".dll", ".js", ".php", ".vbs"])
def test_disallowed_file_extensions_raise(ext):
    f = SimpleUploadedFile(f"malicious{ext}", b"content")
    with pytest.raises(ValidationError):
        validate_file_extension(f)


@pytest.mark.parametrize("prefix", ["IF-POL", "IF-CLM", "IF-RCP", "IF-CUS", "IF-AGT", "IF-STF"])
def test_reference_number_generation_format(prefix):
    ref1 = generate_reference_number(prefix)
    ref2 = generate_reference_number(prefix)
    assert ref1.startswith(prefix + "-")
    assert ref1 != ref2


@pytest.mark.parametrize(
    "amount,expected",
    [
        (Decimal("0.00"), "$0.00"),
        (Decimal("1234.50"), "$1,234.50"),
        (1000000, "$1,000,000.00"),
        (42.5, "$42.50"),
    ],
)
def test_format_currency_outputs(amount, expected):
    assert format_currency(amount) == expected


@pytest.mark.django_db
@pytest.mark.parametrize("category", list(InsuranceCategory.values))
@pytest.mark.parametrize("discount", [Decimal("0.00"), Decimal("5.00"), Decimal("10.00"), Decimal("15.00")])
@pytest.mark.parametrize("rider", [Decimal("0.00"), Decimal("5000.00"), Decimal("15000.00")])
def test_premium_discount_and_rider_matrix(category, discount, rider):
    seed_default_products()
    prod = InsuranceProduct.objects.get(category=category)
    calc = calculate_premium(
        product=prod,
        coverage_amount=Decimal("80000.00"),
        duration_months=12,
        applicant_age=35,
        discount_percent=discount,
        additional_coverage_amount=rider,
        installment_frequency=PaymentFrequency.QUARTERLY,
        save_record=False,
    )
    assert calc.total_premium > Decimal("0.00")
    assert calc.installment_count == 4


@pytest.mark.django_db
@pytest.mark.parametrize(
    "role,url",
    [
        (UserRole.STAFF, "/customers/"),
        (UserRole.STAFF, "/policies/"),
        (UserRole.STAFF, "/claims/"),
        (UserRole.STAFF, "/underwriting/"),
        (UserRole.STAFF, "/payments/"),
        (UserRole.STAFF, "/renewals/"),
        (UserRole.STAFF, "/analytics/"),
        (UserRole.STAFF, "/reports/"),
        (UserRole.STAFF, "/audit/"),
        (UserRole.AGENT, "/customers/"),
        (UserRole.AGENT, "/policies/"),
        (UserRole.AGENT, "/agents/"),
        (UserRole.AGENT, "/analytics/"),
        (UserRole.CUSTOMER, "/policies/"),
        (UserRole.CUSTOMER, "/claims/"),
        (UserRole.CUSTOMER, "/payments/"),
        (UserRole.CUSTOMER, "/documents/"),
        (UserRole.CUSTOMER, "/notifications/"),
        (UserRole.CUSTOMER, "/premiums/calculator/"),
        (UserRole.CUSTOMER, "/products/"),
    ],
)
def test_role_authorized_pages(client, role, url):
    u = User.objects.create_user(
        username=f"u_{role}_{url.strip('/').replace('/', '_')}",
        email=f"u_{role}_{url.strip('/').replace('/', '_')}@ex.com",
        password="Password123!",
        role=role,
    )
    client.force_login(u)
    assert client.get(url).status_code == 200
