"""Policy payment schedule generator based on payment_frequency."""
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
from policies.models import InsurancePolicy, PaymentFrequency


FREQUENCY_MONTHS = {
    PaymentFrequency.MONTHLY: 1,
    PaymentFrequency.QUARTERLY: 3,
    PaymentFrequency.SEMI_ANNUAL: 6,
    PaymentFrequency.ANNUAL: 12,
}


def build_policy_billing_schedule(policy: InsurancePolicy) -> list[dict]:
    """Generate due dates and installment amounts for a policy's duration."""
    step_months = FREQUENCY_MONTHS.get(policy.payment_frequency, 12)
    count = max(1, policy.duration_months // step_months)
    amount = (policy.total_premium / Decimal(count)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return [
        {
            "installment": i + 1,
            "due_date": policy.start_date + timedelta(days=i * step_months * 30),
            "amount": amount,
        }
        for i in range(count)
    ]
