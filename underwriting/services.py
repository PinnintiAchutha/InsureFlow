"""Rule-based risk assessment and underwriting workflow services."""
from decimal import Decimal
from django.db import transaction
from django.utils import timezone
from audit.models import AuditAction
from audit.services import log_audit_event
from policies.models import InsurancePolicy, PolicyHistory, PolicyStatus
from policies.services import activate_policy
from underwriting.models import (
    INTERNAL_ASSESSMENT_DISCLAIMER,
    RiskAssessment,
    RiskCategory,
    UnderwritingDecision,
    UnderwritingRecord,
)


def classify_risk_score(score: int) -> str:
    """Map 0-100 risk score to RiskCategory."""
    if score < 25:
        return RiskCategory.LOW
    if score < 55:
        return RiskCategory.MODERATE
    if score < 80:
        return RiskCategory.HIGH
    return RiskCategory.CRITICAL


@transaction.atomic
def evaluate_policy_risk(
    policy: InsurancePolicy,
    *,
    questionnaire_responses: dict | None = None,
    assessed_by=None,
) -> tuple[RiskAssessment, UnderwritingRecord]:
    """Compute rule-based internal risk score and open an underwriting record."""
    customer = policy.customer
    q_resp = questionnaire_responses or {}

    # 1. Age score (0-30)
    age_score = 10
    if customer.date_of_birth:
        age = (timezone.now().date() - customer.date_of_birth).days // 365
        if age < 25:
            age_score = 15
        elif age <= 45:
            age_score = 5
        elif age <= 60:
            age_score = 20
        else:
            age_score = 28

    # 2. Coverage-to-income ratio score (0-30)
    cov_score = 10
    if customer.annual_income and customer.annual_income > Decimal("0"):
        ratio = policy.coverage_amount / customer.annual_income
        if ratio > Decimal("15"):
            cov_score = 28
        elif ratio > Decimal("8"):
            cov_score = 18
        else:
            cov_score = 6

    # 3. Prior claims history score (0-25)
    prior_claims = customer.claims.count() if hasattr(customer, "claims") else 0
    claims_score = min(25, prior_claims * 8)

    # 4. Questionnaire flags (0-15)
    q_score = 0
    if q_resp.get("high_risk_occupation"):
        q_score += 7
    if q_resp.get("pre_existing_conditions"):
        q_score += 8

    total_score = min(100, age_score + cov_score + claims_score + q_score)
    category = classify_risk_score(total_score)

    assessment = RiskAssessment.objects.create(
        policy=policy,
        customer=customer,
        assessed_by=assessed_by,
        age_score=age_score,
        coverage_ratio_score=cov_score,
        claims_history_score=claims_score,
        questionnaire_score=q_score,
        total_risk_score=total_score,
        risk_category=category,
        questionnaire_responses=q_resp,
        assessment_notes=f"Rule-based internal assessment generated with score {total_score}/100.",
        disclaimer=INTERNAL_ASSESSMENT_DISCLAIMER,
    )

    policy.status = PolicyStatus.PENDING_UNDERWRITING
    policy.save(update_fields=["status", "updated_at"])
    PolicyHistory.objects.create(
        policy=policy,
        changed_by=assessed_by,
        previous_status=PolicyStatus.DRAFT,
        new_status=PolicyStatus.PENDING_UNDERWRITING,
        change_summary=f"Submitted to underwriting (Risk Score: {total_score}/100 - {category}).",
    )

    record = UnderwritingRecord.objects.create(
        policy=policy,
        risk_assessment=assessment,
        decision=UnderwritingDecision.PENDING,
    )
    return assessment, record


@transaction.atomic
def decide_underwriting(
    record: UnderwritingRecord,
    *,
    decision: str,
    reviewer,
    decision_notes: str = "",
    conditions: str = "",
) -> UnderwritingRecord:
    """Approve, reject, or refer an underwriting record."""
    if decision not in UnderwritingDecision.values:
        raise ValueError(f"Invalid decision: {decision}")

    record.decision = decision
    record.reviewer = reviewer
    record.decision_notes = decision_notes
    record.conditions = conditions
    record.reviewed_at = timezone.now()
    record.save()

    if decision == UnderwritingDecision.APPROVED:
        activate_policy(record.policy, actor=reviewer, notes=f"Underwriting approved: {decision_notes}")
    elif decision == UnderwritingDecision.REJECTED:
        record.policy.status = PolicyStatus.CANCELLED
        record.policy.cancellation_reason = f"Underwriting rejected: {decision_notes}"
        record.policy.save(update_fields=["status", "cancellation_reason", "updated_at"])
        PolicyHistory.objects.create(
            policy=record.policy,
            changed_by=reviewer,
            previous_status=PolicyStatus.PENDING_UNDERWRITING,
            new_status=PolicyStatus.CANCELLED,
            change_summary=f"Underwriting rejected: {decision_notes}",
        )

    log_audit_event(
        actor=reviewer,
        action=AuditAction.APPROVE if decision == UnderwritingDecision.APPROVED else AuditAction.REJECT,
        model_name="UnderwritingRecord",
        object_id=record.pk,
        object_repr=str(record),
        changes={"decision": decision},
        notes=decision_notes,
    )
    return record
