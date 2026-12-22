"""Requirements and tests stay tied together (REQ table in docs/REQUIREMENTS.md)."""

import re
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
ROW = re.compile(r"^\| (REQ-\d{3}) \|.*\| (done|planned) \|$", re.MULTILINE)
MARK = re.compile(r'req\("(REQ-\d{3})"\)')


def requirements() -> dict[str, str]:
    return dict(ROW.findall((ROOT / "docs/REQUIREMENTS.md").read_text()))


def covered() -> set[str]:
    text = "".join(p.read_text() for p in (ROOT / "tests").glob("test_*.py"))
    return set(MARK.findall(text))


@pytest.mark.req("REQ-010")
def test_requirements_table_parses() -> None:
    assert len(requirements()) >= 10


@pytest.mark.req("REQ-010")
def test_every_done_requirement_has_a_test() -> None:
    untested = [
        r for r, status in requirements().items() if status == "done" and r not in covered()
    ]
    assert not untested, f"done but no test: {untested}"


@pytest.mark.req("REQ-010")
def test_tests_only_name_real_requirements() -> None:
    unknown = covered() - set(requirements())
    assert not unknown, f"tests name requirements that don't exist: {unknown}"
