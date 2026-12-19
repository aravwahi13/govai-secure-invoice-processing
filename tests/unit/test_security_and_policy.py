import logging
import sys
from decimal import Decimal

import pytest
from cryptography.fernet import Fernet

from app.security.auth import create_token, decode_token, hash_password, verify_password
from app.security.rbac import current_user, require_roles
from app.security.upload_guard import validate_upload
from governance import policy_cli
from governance.crypto import decrypt, encrypt
from governance.policy_engine import decide, load_policy
from governance.risk_rules import score_risk
from shared.config import get_settings
from shared.constants import ALLOWED_UPLOAD_TYPES, ROLES
from shared.errors import SecurityError
from shared.ids import new_correlation_id
from shared.logging import PIIRedactingFilter
from shared.schemas import InvoiceData, PrivacyResult, RiskLevel, RiskResult, ValidationResult


def test_password_and_token_round_trip():
    hashed = hash_password("a-very-long-demo-password")
    assert verify_password("a-very-long-demo-password", hashed)
    assert not verify_password("wrong-password", hashed)
    token = create_token("user-1", "analyst")
    claims = decode_token(token)
    assert claims["sub"] == "user-1"
    assert claims["role"] == "analyst"
    assert claims["type"] == "access"


def test_encryption_round_trip():
    key = Fernet.generate_key().decode()
    encrypted = encrypt("ABCDE1234F", key)
    assert encrypted != "ABCDE1234F"
    assert decrypt(encrypted, key) == "ABCDE1234F"


def test_log_filter_hides_pan_and_aadhaar():
    record = logging.LogRecord("govai", logging.INFO, "", 0, "PAN ABCDE1234F Aadhaar 123456789012", (), None)
    assert PIIRedactingFilter().filter(record)
    assert "ABCDE1234F" not in record.msg
    assert "123456789012" not in record.msg


def test_risk_and_policy_paths():
    invoice = InvoiceData(invoice_number="X", vendor_name="Demo", total=Decimal("250000"))
    risk = score_risk(invoice, ValidationResult(passed=True), PrivacyResult(redacted_text=""))
    assert risk.score >= 20
    assert decide(risk, ValidationResult(passed=True)).decision.value == "HUMAN_REVIEW"
    critical = ValidationResult(passed=False, issues=[{"code": "TOTAL_MISMATCH", "severity": "critical", "message": "bad"}])
    assert decide(RiskResult(score=0, level=RiskLevel.LOW), critical).decision.value == "REJECT"


def test_policy_loader_rejects_invalid_thresholds(tmp_path):
    path = tmp_path / "policy.yaml"
    path.write_text("thresholds:\n  human_review: 80\n  reject: 20\n")
    with pytest.raises(ValueError):
        load_policy(path)


def test_development_settings_are_cached_and_valid():
    settings = get_settings()
    assert settings.provider == "mock"
    assert settings.max_upload_bytes > 0


class FakeDatabase:
    def __init__(self, user):
        self.user = user

    def get(self, _, user_id):
        return self.user if self.user.id == user_id else None


class FakeUser:
    id = "user-1"
    role = "analyst"


def test_rbac_accepts_valid_owner_and_blocks_role():
    user = FakeUser()
    token = create_token(user.id, user.role)
    assert current_user(f"Bearer {token}", FakeDatabase(user)) is user
    with pytest.raises(SecurityError):
        current_user("Token not-bearer", FakeDatabase(user))
    with pytest.raises(SecurityError):
        require_roles("admin")(user)
    assert require_roles("analyst")(user) is user


def test_upload_guard_supports_known_file_signatures():
    assert validate_upload(b"%PDF-1.7 content", 100) == "pdf"
    assert validate_upload(b"\x89PNG\r\n\x1a\ncontent", 100) == "png"
    assert validate_upload(b"\xff\xd8\xffcontent", 100) == "jpg"
    with pytest.raises(SecurityError):
        validate_upload(b"", 100)
    with pytest.raises(SecurityError):
        validate_upload(b"x" * 101, 100)


def test_policy_cli_reports_each_band(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["policy_cli.py", "--score", "1"])
    policy_cli.main()
    assert "AUTO_APPROVE" in capsys.readouterr().out
    monkeypatch.setattr(sys, "argv", ["policy_cli.py", "--score", "80"])
    policy_cli.main()
    assert "REJECT" in capsys.readouterr().out


def test_constants_and_ids_are_defined():
    assert "admin" in ROLES and "application/pdf" in ALLOWED_UPLOAD_TYPES
    assert len(new_correlation_id()) == 36
