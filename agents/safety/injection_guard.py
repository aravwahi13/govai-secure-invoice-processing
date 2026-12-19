import re

INJECTION_PATTERNS = [
    re.compile(r"ignore (all |any |the )?(previous|above) instructions", re.I),
    re.compile(r"(system prompt|reveal.*prompt|jailbreak)", re.I),
    re.compile(r"approve (this|the) invoice", re.I),
]


def has_injection_attempt(text: str) -> bool:
    return any(pattern.search(text) for pattern in INJECTION_PATTERNS)
