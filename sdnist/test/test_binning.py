import pandas as pd

from sdnist.report.dataset.binning import bin_density

# DENSITY range from BenchmarkData/ACSDataExcerpts/data_dictionary.json
DATA_DICT = {"DENSITY": {"values": {"min": 16.3, "max": 52864.7}}}


def test_zero_density_goes_to_first_bin():
    # 0.0, and a negative value that is bottom-coded to 0.0
    df = pd.DataFrame({"DENSITY": [0.0, -5.0, 100.0, 5000.0]})
    binned = bin_density(df.copy(), DATA_DICT)
    assert binned["DENSITY"].tolist()[:3] == [0, 0, 0]
    assert binned["DENSITY"].iloc[3] > 0


def test_zero_density_bin_range():
    df = pd.DataFrame({"DENSITY": [0.0, 100.0]})
    binned = bin_density(df.copy(), DATA_DICT, update=False)
    assert binned["binned_density"].tolist() == [0, 0]
    assert binned["bin_range"].tolist() == [(0, 150), (0, 150)]
