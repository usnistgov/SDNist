import tempfile
from pathlib import Path

import pandas as pd

from sdnist.report.score.utility.interfaces.kmarginal import KMarginalReport


class _CapturingReportData:
    def __init__(self):
        self.data = {}

    def add(self, key, value):
        self.data[key] = value


def _synopsys(subsample_equivalent_percent):
    report = KMarginalReport.__new__(KMarginalReport)
    report.stable_feature_worst_scores = []
    report.kmarginal_score = 0
    report.rd = _CapturingReportData()
    with tempfile.TemporaryDirectory() as output_directory:
        report.add_report_data(
            pd.DataFrame({"Sub-Sample Size": ["20%"]}),
            subsample_equivalent_percent,
            Path(output_directory),
        )
    return report.rd.data["k_marginal"]["k_marginal_synopsys"]


def test_sub_sampling_percent_equivalent_is_a_percent():
    # add_report_data receives the equivalent already as a percent
    # (20 for a 20% subsample); report.json must not multiply it by 100.
    for percent in (1, 20, 30, 90):
        synopsys = _synopsys(percent)
        assert synopsys["sub_sampling_percent_equivalent"] == percent


def test_sub_sampling_equivalent_alias_is_kept():
    # Pre-2.5.0 consumers read sub_sampling_equivalent; keep writing it
    # alongside the percent name, with the same value.
    synopsys = _synopsys(20)
    assert synopsys["sub_sampling_equivalent"] == 20
    assert synopsys["sub_sampling_equivalent"] == \
        synopsys["sub_sampling_percent_equivalent"]
