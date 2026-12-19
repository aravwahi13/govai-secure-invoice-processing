from pathlib import Path

import yaml
from shared.schemas import Decision, PolicyDecision, RiskResult, ValidationResult


DEFAULT_POLICY = Path(__file__).parent / "policies" / "default.yaml"


def load_policy(policy_path: Path | None = None) -> dict[str, int]:
    """Load and validate the small, human-editable decision threshold policy."""
    raw = yaml.safe_load((policy_path or DEFAULT_POLICY).read_text()) or {}
    thresholds = raw.get("thresholds")
    if not isinstance(thresholds, dict):
        raise ValueError("Policy requires a thresholds mapping")
    review = thresholds.get("human_review")
    reject = thresholds.get("reject")
    if not isinstance(review, int) or not isinstance(reject, int) or not 0 <= review <= reject <= 100:
        raise ValueError("Policy thresholds must be ascending integers from 0 to 100")
    return {"human_review": review, "reject": reject}


def decide(risk: RiskResult, validation: ValidationResult, policy_path: Path | None = None) -> PolicyDecision:
    thresholds = load_policy(policy_path)
    if any(issue.severity == "critical" for issue in validation.issues):
        return PolicyDecision(decision=Decision.REJECT, triggered_rules=["critical_validation"], explanation="A critical deterministic validation check failed.")
    if risk.score >= thresholds["reject"]:
        return PolicyDecision(decision=Decision.REJECT, triggered_rules=[reason.code for reason in risk.reasons], explanation="Risk score exceeds the configured rejection threshold.")
    if risk.score >= thresholds["human_review"] or not validation.passed:
        return PolicyDecision(decision=Decision.HUMAN_REVIEW, triggered_rules=[reason.code for reason in risk.reasons], explanation="Risk signals require a reviewer.")
    return PolicyDecision(decision=Decision.AUTO_APPROVE, triggered_rules=[], explanation="All deterministic checks passed and risk is low.")
