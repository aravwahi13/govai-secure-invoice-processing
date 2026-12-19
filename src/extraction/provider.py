import json
import os
from typing import Protocol

from src.extraction.prompt import EXTRACTION_PROMPT
from src.schemas import Invoice


class InvoiceExtractor(Protocol):
    def extract(self, document_text: str) -> Invoice: ...


class OpenAIExtractor:
    """Optional provider adapter; keys remain outside source code."""
    def __init__(self) -> None:
        from openai import OpenAI
        self.client = OpenAI(api_key=os.environ["OPENAI_API_KEY"])
        self.model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")

    def extract(self, document_text: str) -> Invoice:
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": EXTRACTION_PROMPT.format(document_text=document_text)}],
            response_format={"type": "json_object"},
            temperature=0,
        )
        return Invoice.model_validate(json.loads(response.choices[0].message.content or "{}"))
