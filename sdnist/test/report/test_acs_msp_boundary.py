from pathlib import Path
from typing import Optional

import pandas as pd
import pytest

from sdnist.metrics.inconsistency import Inconsistencies


@pytest.mark.parametrize(
    ("age", "marital_status", "expected_rule"),
    [
        (14, "N", None),
        (14, "1", "child_MSP"),
        (15, "N", "adult_N"),
        (15, "6", None),
        (15, None, None),
        (16, "N", "adult_N"),
        (16, "6", None),
    ],
)
def test_acs_msp_age_boundary(
    tmp_path: Path,
    age: int,
    marital_status: Optional[str],
    expected_rule: Optional[str],
):
    records = pd.DataFrame({"AGEP": [age], "MSP": [marital_status]})
    audit = Inconsistencies(records, tmp_path)
    audit.compute()

    violations = audit.report_data["age"]["inconsistencies"]
    expected = [] if expected_rule is None else [(expected_rule, [0])]
    assert [
        (finding["inconsistency_name"], finding["inconsistent_data_indexes"])
        for finding in violations
    ] == expected


def test_age_15_without_msp_keeps_other_age_rules(tmp_path: Path):
    records = pd.DataFrame({"AGEP": [15, 16], "DREM": ["N", "N"]})
    audit = Inconsistencies(records, tmp_path)
    audit.compute()

    assert [
        (finding["inconsistency_name"], finding["inconsistent_data_indexes"])
        for finding in audit.report_data["age"]["inconsistencies"]
    ] == [("adult_N", [1])]


def test_age_15_msp_and_existing_adult_checks_share_a_report(tmp_path: Path):
    records = pd.DataFrame(
        {"AGEP": [15, 15, 16], "MSP": ["N", "6", "N"], "DREM": ["N", "N", "N"]}
    )
    audit = Inconsistencies(records, tmp_path)
    audit.compute()

    assert [
        (finding["inconsistency_name"], finding["inconsistent_data_indexes"])
        for finding in audit.report_data["age"]["inconsistencies"]
    ] == [("adult_N", [0, 2])]
