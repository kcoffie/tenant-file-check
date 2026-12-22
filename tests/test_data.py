import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
TENANTS = sorted((ROOT / "data/tenants").glob("*.txt"))
EXPECTED = json.loads((ROOT / "data/expected.json").read_text())


@pytest.mark.req("REQ-001")
def test_five_tenant_files_each_with_both_documents() -> None:
    assert len(TENANTS) == 5
    for path in TENANTS:
        text = path.read_text()
        assert "=== DOCUMENT: HUD-50059" in text, path.name
        assert "=== DOCUMENT: Verification of Employment ===" in text, path.name


@pytest.mark.req("REQ-001")
def test_labels_cover_every_file_and_two_are_planted_defects() -> None:
    labelled = {k: v for k, v in EXPECTED.items() if not k.startswith("_")}
    assert set(labelled) == {p.stem for p in TENANTS}
    defects = [k for k, rules in labelled.items() if "Not met" in rules.values()]
    assert len(defects) == 2


@pytest.mark.req("REQ-010")
def test_env_is_git_ignored_and_data_is_marked_synthetic() -> None:
    assert ".env" in (ROOT / ".gitignore").read_text().splitlines()
    for path in TENANTS:
        assert path.read_text().startswith("SYNTHETIC TEST DATA"), path.name
