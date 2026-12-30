"""Service layer for Insurance Products."""
from decimal import Decimal
from products.models import InsuranceCategory, InsuranceProduct


DEFAULT_PRODUCTS = [
    {
        "code": "IF-LIFE-TERM",
        "name": "InsureFlow Term Life Shield",
        "category": InsuranceCategory.LIFE,
        "description": "Comprehensive term life protection with flexible duration and nominee security.",
        "base_rate_percent": Decimal("0.850"),
        "min_coverage": Decimal("25000.00"),
        "max_coverage": Decimal("2000000.00"),
        "min_duration_months": 12,
        "max_duration_months": 360,
        "default_deductible": Decimal("0.00"),
        "features": ["Death Benefit", "Accidental Rider Option", "Flexible Term"],
    },
    {
        "code": "IF-HLTH-PLUS",
        "name": "InsureFlow HealthCare Plus",
        "category": InsuranceCategory.HEALTH,
        "description": "Inpatient, outpatient, and emergency medical coverage for individuals and families.",
        "base_rate_percent": Decimal("3.200"),
        "min_coverage": Decimal("10000.00"),
        "max_coverage": Decimal("500000.00"),
        "min_duration_months": 12,
        "max_duration_months": 36,
        "default_deductible": Decimal("500.00"),
        "features": ["Hospitalization", "Preventive Care", "Prescription Coverage"],
    },
    {
        "code": "IF-VEH-COMP",
        "name": "InsureFlow Auto Comprehensive",
        "category": InsuranceCategory.VEHICLE,
        "description": "Collision, theft, third-party liability, and roadside assistance coverage.",
        "base_rate_percent": Decimal("2.400"),
        "min_coverage": Decimal("5000.00"),
        "max_coverage": Decimal("250000.00"),
        "min_duration_months": 6,
        "max_duration_months": 36,
        "default_deductible": Decimal("750.00"),
        "features": ["Collision & Theft", "Third-Party Liability", "Roadside Assistance"],
    },
    {
        "code": "IF-HOME-SAFE",
        "name": "InsureFlow HomeGuard Elite",
        "category": InsuranceCategory.HOME,
        "description": "Structural, contents, fire, and natural peril protection for residential properties.",
        "base_rate_percent": Decimal("1.100"),
        "min_coverage": Decimal("50000.00"),
        "max_coverage": Decimal("1500000.00"),
        "min_duration_months": 12,
        "max_duration_months": 60,
        "default_deductible": Decimal("1000.00"),
        "features": ["Dwelling Protection", "Personal Property", "Liability Coverage"],
    },
    {
        "code": "IF-TRVL-GLOB",
        "name": "InsureFlow Travel Secure",
        "category": InsuranceCategory.TRAVEL,
        "description": "Trip cancellation, baggage delay, and emergency travel medical protection.",
        "base_rate_percent": Decimal("1.750"),
        "min_coverage": Decimal("2000.00"),
        "max_coverage": Decimal("100000.00"),
        "min_duration_months": 1,
        "max_duration_months": 12,
        "default_deductible": Decimal("100.00"),
        "features": ["Trip Cancellation", "Baggage Protection", "Emergency Medical"],
    },
    {
        "code": "IF-BIZ-PRO",
        "name": "InsureFlow Commercial Pro",
        "category": InsuranceCategory.BUSINESS,
        "description": "General commercial liability, property, and business interruption insurance.",
        "base_rate_percent": Decimal("1.950"),
        "min_coverage": Decimal("50000.00"),
        "max_coverage": Decimal("5000000.00"),
        "min_duration_months": 12,
        "max_duration_months": 60,
        "default_deductible": Decimal("2500.00"),
        "features": ["General Liability", "Commercial Property", "Business Interruption"],
    },
]


def seed_default_products() -> int:
    """Create default insurance products if they do not exist."""
    created_count = 0
    for item in DEFAULT_PRODUCTS:
        _, created = InsuranceProduct.objects.get_or_create(code=item["code"], defaults=item)
        if created:
            created_count += 1
    return created_count
