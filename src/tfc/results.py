"""The results format. The CLI writes it; the dashboard reads it. One contract."""

from pydantic import BaseModel


class FieldResult(BaseModel):
    text: str | None
    document: str | None
    line: int | None
    citation_ok: bool
    citation_reason: str = ""
    source_line: str | None


class RuleOut(BaseModel):
    rule: str
    status: str
    reason: str


class FileResult(BaseModel):
    id: str
    unit: str
    head_of_household: str
    fields: dict[str, FieldResult]
    rules: list[RuleOut]
    overall: str
    input_tokens: int
    output_tokens: int
    seconds: float
    cost_usd: float
    document_text: str


class Engagement(BaseModel):
    property: str
    scope: str
    source: str
    model: str
    prompt_version: str
    generated_at: str
    income_tolerance: float


class Results(BaseModel):
    engagement: Engagement
    files: list[FileResult]
