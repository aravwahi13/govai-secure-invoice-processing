class GovAIError(Exception):
    code = "GOVAI_ERROR"
    status_code = 400


class ValidationError(GovAIError):
    code, status_code = "VALIDATION_ERROR", 422


class ExtractionError(GovAIError):
    code, status_code = "EXTRACTION_ERROR", 422


class ProviderError(GovAIError):
    code, status_code = "PROVIDER_ERROR", 503


class PolicyError(GovAIError):
    code, status_code = "POLICY_ERROR", 422


class SecurityError(GovAIError):
    code, status_code = "SECURITY_ERROR", 403
