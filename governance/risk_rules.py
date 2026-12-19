from decimal import Decimal
from shared.schemas import InvoiceData, Issue, PrivacyResult, RiskLevel, RiskResult, ValidationResult


def score_risk(invoice: InvoiceData, validation: ValidationResult, privacy: PrivacyResult, high_amount: Decimal = Decimal("100000")) -> RiskResult:
    reasons: list[Issue] = []
    if invoice.total and invoice.total >= high_amount:
        reasons.append(Issue(code="HIGH_AMOUNT", severity="high", message="Amount exceeds configured threshold", evidence={"total": str(invoice.total)}))
    if invoice.total and invoice.total % 10000 == 0:
        reasons.append(Issue(code="ROUND_AMOUNT", severity="low", message="Invoice total is unusually round"))
    if not invoice.vendor_gstin:
        reasons.append(Issue(code="MISSING_GSTIN", severity="medium", message="Vendor GSTIN is missing"))
    reasons.extend(issue for issue in validation.issues if issue.severity in {"critical", "high"})
    if privacy.injection_detected:
        reasons.append(Issue(code="PROMPT_INJECTION", severity="critical", message="Untrusted document includes instruction-like content"))
    weights = {"critical": 35, "high": 20, "medium": 10, "low": 5}
    score = min(100, sum(weights.get(reason.severity, 0) for reason in reasons))
    level = RiskLevel.CRITICAL if score >= 70 else RiskLevel.HIGH if score >= 40 else RiskLevel.MEDIUM if score >= 15 else RiskLevel.LOW
    return RiskResult(score=score, level=level, reasons=reasons, explanation="; ".join(reason.message for reason in reasons) or "No material risk signals found")
