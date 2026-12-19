from __future__ import annotations

from datetime import date
from decimal import Decimal
from enum import StrEnum
from typing import Any, TypedDict

from pydantic import BaseModel, ConfigDict, Field

SCHEMA_VERSION = "1.0"


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid")
    schema_version: str = SCHEMA_VERSION


class FieldConfidence(StrictModel):
    value: float = Field(ge=0, le=1)
    source: str = Field(max_length=40)


class LineItem(StrictModel):
    description: str = Field(min_length=1, max_length=300)
    quantity: Decimal = Field(gt=0)
    unit_price: Decimal = Field(ge=0)
    amount: Decimal = Field(ge=0)


class InvoiceData(StrictModel):
    invoice_number: str | None = Field(default=None, max_length=100)
    vendor_name: str | None = Field(default=None, max_length=200)
    vendor_gstin: str | None = Field(default=None, max_length=15)
    vendor_pan: str | None = Field(default=None, max_length=10)
    invoice_date: date | None = None
    due_date: date | None = None
    line_items: list[LineItem] = Field(default_factory=list, max_length=100)
    subtotal: Decimal | None = Field(default=None, ge=0)
    tax: Decimal | None = Field(default=None, ge=0)
    total: Decimal | None = Field(default=None, ge=0)
    currency: str = Field(default="INR", pattern=r"^[A-Z]{3}$")
    field_confidence: dict[str, FieldConfidence] = Field(default_factory=dict)


class Issue(StrictModel):
    code: str
    severity: str
    message: str
    evidence: dict[str, Any] = Field(default_factory=dict)


class ValidationResult(StrictModel):
    passed: bool
    issues: list[Issue] = Field(default_factory=list)


class PrivacyResult(StrictModel):
    redacted_text: str
    pii_types: list[str] = Field(default_factory=list)
    injection_detected: bool = False


class RiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class RiskResult(StrictModel):
    score: int = Field(ge=0, le=100)
    level: RiskLevel
    reasons: list[Issue] = Field(default_factory=list)
    explanation: str = ""


class Decision(StrEnum):
    AUTO_APPROVE = "AUTO_APPROVE"
    HUMAN_REVIEW = "HUMAN_REVIEW"
    REJECT = "REJECT"


class PolicyDecision(StrictModel):
    decision: Decision
    triggered_rules: list[str] = Field(default_factory=list)
    explanation: str


class PipelineState(TypedDict, total=False):
    document_id: str
    correlation_id: str
    raw_text: str
    redacted_text: str
    invoice: InvoiceData
    validation: ValidationResult
    privacy: PrivacyResult
    risk: RiskResult
    decision: PolicyDecision
    errors: list[str]
    trace: list[dict[str, Any]]
