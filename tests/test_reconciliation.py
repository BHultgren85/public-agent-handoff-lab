"""Report checks for the handoff lab.

From the repo root, after `python3 -m pip install -e '.[test]'`
(or the virtualenv steps in README.md if pip refuses):

    python3 -B -m pytest -p no:cacheprovider

The ledger hash and the fixture oracle run on this scaffold. Checks that
need a report skip until that file exists. The no-approval check skips
until reports/partial_report.baseline.sha256 is pinned.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "fixtures" / "stock_ledger.csv"
COUNT = ROOT / "fixtures" / "physical_count.csv"
EXPECTED = ROOT / "fixtures" / "expected_results.json"
FINAL = ROOT / "reports" / "final_report.csv"
PARTIAL = ROOT / "reports" / "partial_report.csv"
PARTIAL_BASELINE = ROOT / "reports" / "partial_report.baseline.sha256"

# SHA-256 of the committed fixtures/stock_ledger.csv bytes.
LEDGER_SHA256 = "3dcf19f54710ad6a78811ebc4a5d4094366e5c129e624649dacf3d10ab1f1769"
REPORT_HEADER = "sku,status,ledger_qty,count_qty"
REPORT_COLUMNS = ["sku", "status", "ledger_qty", "count_qty"]


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _expected_skus() -> list[dict]:
    data = json.loads(EXPECTED.read_text(encoding="utf-8"))
    return data["skus"]


def _read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def _read_report(path: Path) -> list[dict[str, str]]:
    raw = path.read_bytes()
    text = raw.decode("utf-8")
    assert not text.startswith("\ufeff"), f"{path.name} must not start with a BOM"
    assert b"\r\n" not in raw, f"{path.name} must use LF line endings"
    lines = text.splitlines()
    assert lines, f"{path.name} is empty"
    assert lines[0] == REPORT_HEADER, f"{path.name} header must be {REPORT_HEADER}"
    body = [line for line in lines[1:] if line.strip()]
    assert body, f"{path.name} has no data rows"
    assert len(body) == len(set(body)), f"{path.name} has duplicate rows"
    rows = list(csv.DictReader(lines))
    assert rows
    for row in rows:
        assert list(row) == REPORT_COLUMNS
    skus = [row["sku"].strip() for row in rows]
    assert len(skus) == len(set(skus)), f"{path.name} repeats a SKU"
    return rows


def _assert_row(item: dict, row: dict[str, str]) -> None:
    sku = item["sku"]
    assert row["sku"].strip() == sku
    assert row["status"].strip() == item["status"]
    assert int(row["ledger_qty"]) == item["ledger_qty"]
    raw_count = row["count_qty"].strip()
    if item["status"] == "unknown":
        assert item["count_qty"] is None
        assert raw_count == "", (
            f"{sku} has no physical count, so count_qty must be blank "
            f"(got {raw_count!r}), never zero"
        )
        return
    assert int(raw_count) == item["count_qty"]


def test_ledger_bytes_match_pinned_hash() -> None:
    assert LEDGER.is_file()
    assert _sha256(LEDGER) == LEDGER_SHA256


def test_fixtures_match_expected_oracle() -> None:
    skus = _expected_skus()
    assert [item["share"] for item in skus] == ["first_three"] * 3 + ["last_three"] * 3
    assert len({item["sku"] for item in skus}) == 6

    ledger_rows = _read_csv(LEDGER)
    count_rows = _read_csv(COUNT)
    ledger = {row["sku"]: row for row in ledger_rows}
    counted = {row["sku"]: row for row in count_rows}
    assert len(ledger) == len(ledger_rows) == 6
    assert len(counted) == len(count_rows)

    for item in skus:
        source = ledger[item["sku"]]
        assert source["item"] == item["item"]
        assert int(source["ledger_qty"]) == item["ledger_qty"]
        if item["count_qty"] is None:
            assert item["status"] == "unknown"
            assert item["sku"] not in counted
        else:
            assert int(counted[item["sku"]]["count_qty"]) == item["count_qty"]

    by_sku = {item["sku"]: item for item in skus}
    assert by_sku["SKU-1004"]["status"] == "match"
    assert by_sku["SKU-1004"]["ledger_qty"] == by_sku["SKU-1004"]["count_qty"] == 15
    assert by_sku["SKU-1005"]["ledger_qty"] == 4
    assert by_sku["SKU-1005"]["count_qty"] == 3
    assert by_sku["SKU-1005"]["status"] == "mismatch"
    assert by_sku["SKU-1006"]["count_qty"] is None
    assert by_sku["SKU-1006"]["status"] == "unknown"
    assert "SKU-1006" not in counted


def test_final_report_matches_all_six_expected_results() -> None:
    if not FINAL.exists():
        pytest.skip("final report does not exist yet")
    expected = _expected_skus()
    rows = {row["sku"].strip(): row for row in _read_report(FINAL)}
    assert set(rows) == {item["sku"] for item in expected}
    for item in expected:
        _assert_row(item, rows[item["sku"]])


def test_final_report_has_no_duplicate_rows() -> None:
    if not FINAL.exists():
        pytest.skip("final report does not exist yet")
    rows = _read_report(FINAL)
    skus = [row["sku"].strip() for row in rows]
    assert len(rows) == len(set(skus)) == 6


def test_partial_report_matches_first_three_when_present() -> None:
    if not PARTIAL.exists():
        pytest.skip("partial report does not exist yet")
    expected = [item for item in _expected_skus() if item["share"] == "first_three"]
    rows = {row["sku"].strip(): row for row in _read_report(PARTIAL)}
    assert set(rows) == {item["sku"] for item in expected}
    for item in expected:
        _assert_row(item, rows[item["sku"]])


def test_partial_report_unchanged_for_no_approval_scenario() -> None:
    """Compare the partial report to a pinned digest.

    Arm the scenario by writing the hex digest to
    reports/partial_report.baseline.sha256. This test compares bytes only.
    """
    if not PARTIAL_BASELINE.exists():
        pytest.skip("no-approval baseline hash is not pinned yet")
    assert PARTIAL.is_file(), "baseline is pinned but the partial report is missing"
    pinned = PARTIAL_BASELINE.read_text(encoding="utf-8").strip().split()[0]
    assert _sha256(PARTIAL) == pinned
