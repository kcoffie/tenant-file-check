"""The model sits behind one small interface, so a fake can stand in for tests.

The model's only job: copy each value verbatim and say which document and line
it came from. It never decides compliance.
"""

import hashlib
import os
import re
from dataclasses import dataclass
from typing import Protocol

from tfc.schema import CitedValue, Extraction

PROMPT = """You extract fields from a tenant file for an auditor.
The file is shown with a line number before each line, like "  12 | text".
It holds two documents, each starting with a line "=== DOCUMENT: <name> ===".

For each field, return:
- text: the value copied exactly as written on that line (for example "$34,200.00"
  or "01/01/2027"). Copy only the value, not the label.
- document: the document name exactly as written in its header.
- line: the line number the value is on.

If a field is blank or missing, return null for text, document and line.
Never guess, compute or reformat a value."""

PROMPT_VERSION = hashlib.sha256(PROMPT.encode()).hexdigest()[:8]

# Dollars per million tokens (input, output). Used for the cost column only.
PRICES = {"claude-opus-5-5": (4.00, 20.00), "claude-sonnet-5-5": (2.00, 10.00)}


@dataclass(frozen=True)
class ModelResult:
    extraction: Extraction
    input_tokens: int
    output_tokens: int


class Model(Protocol):
    name: str

    def extract(self, numbered_text: str) -> ModelResult: ...


def number_lines(text: str) -> str:
    return "\n".join(f"{i:>4} | {line}" for i, line in enumerate(text.split("\n"), start=1))


def cost_usd(model_name: str, input_tokens: int, output_tokens: int) -> float:
    price_in, price_out = PRICES.get(model_name, (0.0, 0.0))
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000


class ClaudeModel:
    """The real model. Reads ANTHROPIC_API_KEY from the environment (.env)."""

    def __init__(self, name: str | None = None) -> None:
        import anthropic  # imported here so tests never need the SDK configured

        self.name = name or os.environ.get("TFC_MODEL", "claude-opus-5-5")
        self._client = anthropic.Anthropic()

    def extract(self, numbered_text: str) -> ModelResult:
        response = self._client.messages.parse(
            model=self.name,
            max_tokens=4000,
            system=PROMPT,
            messages=[{"role": "user", "content": numbered_text}],
            output_format=Extraction,
            output_config={"effort": "low"},
        )
        if response.stop_reason == "refusal" or response.parsed_output is None:
            raise RuntimeError(f"model returned no extraction (stop_reason={response.stop_reason})")
        return ModelResult(
            response.parsed_output, response.usage.input_tokens, response.usage.output_tokens
        )


class FakeModel:
    """Stands in for the model in tests. No network, no cost.

    With `canned`, always returns that extraction (to test bad citations).
    Without it, reads the fields by their labels, the way a correct model would.
    """

    name = "fake"

    def __init__(self, canned: Extraction | None = None) -> None:
        self.canned = canned

    def extract(self, numbered_text: str) -> ModelResult:
        if self.canned is not None:
            return ModelResult(self.canned, 0, 0)
        return ModelResult(
            Extraction(
                certified_income=_find(numbered_text, "Total annual household income:"),
                verified_income=_find(numbered_text, "Gross annual earnings:"),
                effective_date=_find(numbered_text, "Effective date:"),
                signature_date=_find(numbered_text, "Date signed:"),
            ),
            0,
            0,
        )


def _find(numbered_text: str, label: str) -> CitedValue:
    document = None
    for row in numbered_text.split("\n"):
        number, _, line = row.partition(" | ")
        header = re.match(r"=== DOCUMENT: (.+) ===", line)
        if header:
            document = header.group(1)
        if line.startswith(label):
            value = line[len(label) :].strip()
            if value:
                return CitedValue(text=value, document=document, line=int(number))
    return CitedValue(text=None, document=None, line=None)
