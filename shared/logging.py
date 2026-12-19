import logging
import re


class PIIRedactingFilter(logging.Filter):
    patterns = [re.compile(r"\b[A-Z]{5}[0-9]{4}[A-Z]\b"), re.compile(r"\b\d{12}\b")]

    def filter(self, record: logging.LogRecord) -> bool:
        message = record.getMessage()
        for pattern in self.patterns:
            message = pattern.sub("[REDACTED]", message)
        record.msg, record.args = message, ()
        return True
