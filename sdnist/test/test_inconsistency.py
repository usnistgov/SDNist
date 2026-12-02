import pandas as pd

from sdnist.metrics.inconsistency import Inconsistencies


def violations(rows, out_dir):
    """Counts per work-based inconsistency for records given as PINCP, POVPIP, PINCP_DECILE."""
    df = pd.DataFrame(rows, columns=["PINCP", "POVPIP", "PINCP_DECILE"], dtype=str)
    ic = Inconsistencies(df, out_dir)
    ic.compute()
    return {d["inconsistency_name"]: d["inconsistency_violations"]
            for d in ic.report_data["work"]["inconsistencies"]}


def test_wealthy_in_poverty_and_lowest_decile(tmp_path):
    # income over $300K, below the poverty line and in the lowest decile
    assert violations([["500000", "50", "0"]], tmp_path) == {
        "wealthy_poor_POVPIP": 1,
        "wealthy_poor_DECILE": 1,
    }


def test_wealthy_in_lowest_decile_only(tmp_path):
    assert violations([["500000", "501", "1"]], tmp_path) == {"wealthy_poor_DECILE": 1}


def test_consistent_records(tmp_path):
    # wealthy and well above the poverty line; and a record at or under $300K
    assert violations([["500000", "501", "9"], ["300000", "50", "0"]], tmp_path) == {}
