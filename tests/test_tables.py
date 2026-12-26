"""The tables of the repository: every file can be read, every row can be told from the others,
and tables that were computed separately agree where they overlap."""

import re
from pathlib import Path

import pandas as pd
import pytest

TABLES = sorted((Path(__file__).resolve().parents[1] / "tables").glob("*.csv"))
KEYS = {        # the columns that say what a row is
    "systems_2020_2023": ["array", "year", "model", "fits", "recalibrated_online"],
    "references_2020_2023": ["array", "year", "system"],
    "cases_by_year": ["array", "year"],
    "final_test": ["array", "test"],
    "final_tests_by_year": ["array", "test"],
    "final_tests_one_year_left_out": ["test_number", "left_out"],
    "final_tests_block_length": ["test_number", "block_days"],
    "interval_coverage_with_intervals": ["array", "years", "point_forecast", "margins_set_by"],
    "calibration_on_last_years_test_errors": ["array", "year", "minutes", "calibrated_on"],
    "time_stamps_against_the_sun": ["measure", "series", "year"],
    "time_stamps_between_channels": ["pair", "year"],
    "system_against_proposed_network_treated_alike": ["array", "minutes"],
    "final_tests_blocks_of_28_days": ["test_number", "draws", "blocks_start_days_earlier"],
    "logger_failure_2016_inputs_checked": ["inputs", "model"],
    "logger_failure_2016_inputs_checked_differences": ["inputs", "contrast"],
    "array19_2021_by_lead_time": ["quantity"],
    "weather_state_names_by_two_rules": ["array", "test_year", "state_from", "kind"],
    "coverage_and_fallback": ["year"],
    "logger_failure_2016_trees_by_fit": ["model"],
    "logger_failure_2016_package_against_research_trees": ["model", "forecasts"],
}


def test_the_tables_are_there():
    assert len(TABLES) > 70 and set(KEYS) <= {table.stem for table in TABLES}


@pytest.mark.parametrize("table", TABLES, ids=lambda table: table.stem)
def test_a_table_reads_cleanly(table):
    rows = pd.read_csv(table, dtype=str, keep_default_na=False)
    assert len(rows) > 0 and not rows.columns.duplicated().any()
    assert all(column == column.strip() and not column.startswith("Unnamed") for column in rows.columns)
    padded = rows.apply(lambda column: (column != column.str.strip()).sum()).sum()
    assert padded == 0, f"{padded} cells begin or end with a blank"
    assert not rows.duplicated().any(), "the same row twice"
    if table.stem in KEYS:
        assert not rows.duplicated(KEYS[table.stem]).any(), "two rows with the same key"


# ---------------------------------------------------------------------------------------------
# Tables that were computed separately must agree where they overlap. Each of these numbers was
# once wrong in one table and right in another, or could have been.

def table(name):
    return pd.read_csv(TABLES[0].parent / f"{name}.csv")


LEADS = (15, 30, 45, 60)


def test_the_targets_of_array_19_in_2021_are_the_same_in_three_tables():
    by_lead = table("array19_2021_by_lead_time").set_index("quantity")
    cases = table("cases_by_year").query("array == 19 and year == 2021").iloc[0]
    scores = table("interval_coverage_by_year").query(
        "array == 19 and year == 2021 and weather == 'all' and groups == 'corrected once'")
    plain, with_irradiance = (scores[scores.model == name].set_index("minutes") for name in
                              ("quantile trees, power only", "quantile trees, power + last-hour irradiance"))
    for lead in LEADS:
        targets = by_lead.loc["targets of 2021", f"minutes_{lead}"]
        assert targets == cases[f"daytime_targets_{lead}"] == plain.cases[lead] == with_irradiance.cases[lead]
        difference = with_irradiance.score[lead] - plain.score[lead]         # each score is rounded to 0.01 W
        assert abs(by_lead.loc["difference of 2021, W", f"minutes_{lead}"] - difference) < 0.016
    assert by_lead.loc["targets of 2021", "all_four"] == 56562
    days = table("array19_august_2021_by_day")
    stop = days[(days.date >= "2021-08-17") & (days.date <= "2021-08-26")]
    assert stop.targets.sum() == by_lead.loc["targets of 17 to 26 August", "all_four"] == 1456
    share = by_lead.loc["sum of the differences of the ten days, divided by the targets of 2021, W", "all_four"]
    assert abs(stop.share_of_the_year_W.sum() - share) < 0.06             # ten shares, each rounded to 0.01 W


def test_the_final_tests_agree_across_their_tables():
    by_year = table("final_tests_by_year")
    one_out = table("final_tests_one_year_left_out")
    assert len(by_year) == 11 and len(one_out) == 44
    for _, test in by_year.iterrows():
        years = [test.year_2020, test.year_2021, test.year_2022]
        assert abs(sum(years) / 3 - test.estimate) < 0.002
        rows = one_out[(one_out["array"] == test["array"]) & (one_out["test"] == test["test"])].set_index("left_out")
        assert abs(float(rows.estimate["none"]) - test.estimate) < 0.002
        for left_out, kept in (("2020", years[1:]), ("2021", years[::2]), ("2022", years[:2])):
            assert abs(sum(kept) / 2 - float(rows.estimate[left_out])) < 0.002
    full = one_out[one_out.left_out == "none"].set_index("test_number").verdict
    without = one_out[one_out.left_out != "none"]
    same = without.verdict.to_numpy() == full[without.test_number].to_numpy()
    confirmed = (without.verdict == "confirmed").to_numpy()
    assert (len(without), same.sum(), (same & confirmed).sum(), (same & ~confirmed).sum(), confirmed.sum()) \
        == (33, 31, 29, 2, 30)
    for name in ("final_tests_one_year_left_out", "final_tests_block_length", "final_tests_blocks_of_28_days"):
        rows = table(name)
        assert ((rows.upper_end_99_55 < rows.limit) == (rows.verdict == "confirmed")).all(), name
    again = table("final_tests_blocks_of_28_days")
    assert len(again) == 55 and (again.groupby("test_number").estimate.nunique() == 1).all()
    first = again[again.draws == 10000].set_index("test_number")
    blocks = table("final_tests_block_length").query("block_days == 28").set_index("test_number")
    assert (first.upper_end_99_55 - blocks.upper_end_99_55).abs().max() < 0.002


def test_issued_and_scored_forecasts_agree_with_the_table_of_cases():
    fallback = table("coverage_and_fallback").set_index("year")
    cases = table("cases_by_year").query("array == 13").set_index("year")
    for year in (2017, 2018, 2019, 2020, 2021, 2022):
        for column in ("quarter_hours", "could_be_issued", "scored"):
            assert fallback.loc[year, column] == cases.loc[year, column], (year, column)
    assert (fallback.could_be_issued <= fallback.could_be_issued_with_power).all()
    assert (fallback.scored <= fallback.could_be_issued).all()
    assert (fallback.scored_with_power <= fallback.could_be_issued_with_power).all()
    share = 100 * (1 - fallback.could_be_issued / fallback.could_be_issued_with_power)
    assert (share - fallback.without_weather_percent_of_those_with_power).abs().max() < 0.006


def test_the_outage_with_and_without_three_forecasts_agrees_with_the_other_tables():
    checked = table("logger_failure_2016_inputs_checked")
    as_run = checked[checked.inputs.str.startswith("weather set to zero")].set_index("model")
    without = checked[~checked.inputs.str.startswith("weather set to zero")].set_index("model")
    published = table("logger_failure_2016").set_index("model")
    days = table("logger_failure_2016_by_day")
    assert (as_run.forecasts == 1694).all() and (without.forecasts == 1691).all() and days.forecasts.sum() == 1694
    for lead in LEADS:
        assert (as_run[f"daytime_targets_{lead}"] == days[f"daytime_targets_{lead}"].sum()).all()
        assert (as_run[f"daytime_targets_{lead}"] - without[f"daytime_targets_{lead}"] == 3).all()
        assert (as_run[f"MAE_{lead}"] - published.loc[as_run.index, f"outage{lead}"]).abs().max() < 0.011
    assert (as_run.MAE - published.loc[as_run.index, "outage"]).abs().max() < 0.011
    assert (without.MAE - as_run.MAE).abs().max() < 0.4


def test_the_two_rules_give_the_weather_states_the_same_names():
    names = table("weather_state_names_by_two_rules")
    assert len(names) == 96 and names.same.all()
    assert (names.component_by_centres == names.component_by_validation_cases).all()
    for _, mixture in names.groupby(["array", "test_year", "state_from"]):
        assert sorted(mixture.kind) == ["clear", "overcast", "variable cloud"]
        assert sorted(mixture.component_by_centres) == [0, 1, 2]


def test_the_trees_of_the_outage_fit_by_fit_agree_with_the_table_of_the_outage():
    """The table of the outage is the mean of three fits of each kind of tree; the package reads one."""
    fits = table("logger_failure_2016_trees_by_fit").set_index("model")
    trees = ["HF0", "HF1", "HF2"]
    published = table("logger_failure_2016").set_index("model").outage
    assert (fits.loc[trees, "mean_of_three_fits"] - published[trees]).abs().max() < 0.011
    seeds = fits.loc[trees, ["seed_11", "seed_22", "seed_33"]]
    assert (seeds.mean(axis=1) - fits.loc[trees, "mean_of_three_fits"]).abs().max() < 0.011
    assert (fits.loc["HF2"] - fits.loc["HF0"] - fits.loc["HF2 - HF0"]).abs().max() < 0.011
    differences = table("logger_failure_2016_inputs_checked_differences")
    as_run = differences[differences.inputs.str.startswith("weather set to zero")].set_index("contrast")
    assert abs(as_run.loc["HF2 - HF0"].iloc[1] - fits.loc["HF2 - HF0", "mean_of_three_fits"]) < 0.011
    against = table("logger_failure_2016_package_against_research_trees")
    scored = against[against.forecasts == "in the outage, daytime targets"].set_index("model")
    assert (scored.mae_research_code_W - fits.loc[trees, "seed_11"]).abs().max() < 0.011
    assert (scored.mae_package_W - fits.loc[trees, "seed_11_read_by_the_package"]).abs().max() < 0.011


def test_the_package_against_the_research_trees_counts_the_outage_and_the_day_after_apart():
    against = table("logger_failure_2016_package_against_research_trees")
    checked = table("logger_failure_2016_inputs_checked")
    as_run = checked[checked.inputs.str.startswith("weather set to zero")].set_index("model")
    for model, rows in against.groupby("model"):
        rows = rows.set_index("forecasts")
        everything, inside, after, scored = (rows.loc[name] for name in (
            "all 1789 moments", "in the outage (1694 moments)", "in the day after the outage (95 moments)",
            "in the outage, daytime targets"))
        assert (everything.number, inside.number, after.number) == (4 * 1789, 4 * 1694, 4 * 95)
        assert inside.number + after.number == everything.number
        assert inside.differ + after.differ == everything.differ and scored.differ <= inside.differ
        assert scored.number == sum(as_run.loc[model, f"daytime_targets_{lead}"] for lead in LEADS)
        for row in (everything, inside, after, scored):
            assert abs(100 * row.differ / row.number - row.percent) < 0.006
            total, again = row.mean_difference_W * row.number, row.mean_of_those_that_differ_W * row.differ
            assert abs(total - again) < 0.0051 * (row.number + row.differ)      # both means are rounded to 0.01 W


def test_what_the_readme_says_about_the_research_trees_is_what_the_tables_hold():
    """The README is written by hand. This paragraph of it was wrong twice, so its numbers are tied to the tables."""
    text = (TABLES[0].parents[1] / "README.md").read_text(encoding="utf8")
    against = table("logger_failure_2016_package_against_research_trees").set_index("forecasts")
    inside, scored = against.loc["in the outage (1694 moments)"], against.loc["in the outage, daytime targets"]
    fits = table("logger_failure_2016_trees_by_fit").set_index("model")
    higher = (fits.seed_11_read_by_the_package - fits.seed_11)[["HF0", "HF1", "HF2"]]
    said = re.search(r"Of the ([\d,]+) forecasts of the outage \(([\d,]+) moments, four lead times\), (\d+) to (\d+)% then "
                     r"differ for the three kinds of trees, by (\d+) to (\d+) W on average\. Of the ([\d,]+) for a daytime "
                     r"target, the ones that are scored, (\d+) to (\d+)% differ, by (\d+) to (\d+) W on average, and the "
                     r"error of the fit comes out ([\d.]+) to ([\d.]+) W higher", text)
    assert said, "the sentence about the forecasts that differ has changed"
    said = [float(number.replace(",", "")) for number in said.groups()]
    held = [inside.number.iloc[0], inside.number.iloc[0] / 4, inside.percent.min(), inside.percent.max(),
            inside.mean_difference_W.min(), inside.mean_difference_W.max(), scored.number.iloc[0],
            scored.percent.min(), scored.percent.max(), scored.mean_difference_W.min(),
            scored.mean_difference_W.max(), higher.min(), higher.max()]
    for position, (a, b) in enumerate(zip(said, held)):
        assert abs(a - b) <= (0.051 if position >= 11 else 0.5), (position, a, b)
    rise = fits.loc["HF2 - HF0"]
    said = re.search(r"is (\d+) W as the mean of the three fits \((\d+), (\d+) and (\d+) W fit by fit\), and for the fit with "
                     r"seed 11 it is (\d+) W with the research code and (\d+) W when the package reads it", text)
    assert said, "the sentence about one fit and three has changed"
    held = [rise.mean_of_three_fits, rise.seed_11, rise.seed_22, rise.seed_33, rise.seed_11, rise.seed_11_read_by_the_package]
    assert all(abs(float(a) - b) <= 0.5 for a, b in zip(said.groups(), held)), (said.groups(), held)


# ---------------------------------------------------------------------------------------------
# The arrays at other sites. Their tables are in percent of the rating of each array.

OTHER_SITES = ("yulara_sd1", "yulara_ca", "golden")


def test_the_rows_of_the_other_sites_can_be_told_apart():
    keys = {"errors": ["array", "years", "model"], "tests": ["array", "test", "kind", "years"],
            "intervals": ["array", "year", "around", "intervals"], "cases_and_settings": ["array", "year"],
            "by_month": ["array", "model", "month"], "data_by_year": ["array", "year"], "arrays": ["array"],
            "and_alice_springs": ["array", "model"]}
    for name, key in keys.items():
        rows = table(f"other_sites_{name}")
        assert not rows.duplicated(key).any(), name
        assert set(OTHER_SITES) <= set(rows.array.astype(str)), name


def test_the_verdicts_at_the_other_sites_follow_from_their_intervals():
    tests = table("other_sites_tests")
    tests = tests[tests.kind == "test"]
    assert len(tests) == 15 and set(tests.array) == set(OTHER_SITES)
    for row in tests.itertuples():
        for low, high, verdict in ((row.low, row.high, row.verdict),
                                   (row.low_if_15_tests, row.high_if_15_tests, row.verdict_if_15_tests)):
            if row.test == "Y2":            # no practical difference: the whole interval inside the limit
                expected = ("reproduced" if -row.margin < low and high < row.margin
                            else "opposite" if low > row.margin or high < -row.margin else "undecided")
            else:
                expected = "reproduced" if high < 0 else "opposite" if low > 0 else "undecided"
            assert verdict == expected, (row.array, row.test)
        assert row.low_if_15_tests <= row.low and row.high <= row.high_if_15_tests      # a higher level
        assert row.level_pct == (99.0 if row.array == "golden" else 99.5)


def test_the_table_of_all_five_arrays_agrees_with_its_sources():
    five = table("other_sites_and_alice_springs")
    five["array"] = five.array.astype(str)
    published = table("systems_2017_2019")
    names = {"SP": "clear-sky persistence", "A3": "proposed dual-attention GRU, single fit (mean of five)",
             "HF0": "boosted trees, power history", "HF1": "boosted trees, power history and latest reading",
             "SYS": "combined system: both recalibrated online, then blended"}
    for array, rating_kw in (("13", 5.25), ("19", 5.04)):
        for model, name in names.items():
            watts = published[(published.array == int(array)) & (published.system == name)].mean_15_30_60.iloc[0]
            share = five[(five.array == array) & (five.model == model)].mae_pct_of_rating.iloc[0]
            assert abs(share - watts / (10 * rating_kw)) < 1e-6
    errors = table("other_sites_errors")
    errors = errors[errors.years.str.startswith("mean")]
    for array in OTHER_SITES:
        for model in names:
            here = five[(five.array == array) & (five.model == model)].mae_pct_of_rating.iloc[0]
            there = errors[(errors.array == array) & (errors.model == model)].mae.iloc[0]
            assert abs(here - there) < 1e-6
    reference = five[five.model == "SP"].set_index("array").mae_pct_of_rating
    below = 100 * (1 - five.mae_pct_of_rating / five.array.map(reference))
    assert (below - five.skill_pct).abs().max() < 1e-4


def test_what_the_readme_says_about_the_other_sites_is_what_the_tables_hold():
    text = (TABLES[0].parents[1] / "README.md").read_text(encoding="utf8")
    tests = table("other_sites_tests")
    verdicts = tests[tests.kind == "test"].verdict.value_counts()
    said = re.search(r"Fifteen tests were written down first: (\d+) were reproduced, (\d+) undecided, (\w+) went the "
                     r"other way", text)
    assert said, "the sentence about the fifteen tests has changed"
    reproduced, undecided, opposite = said.groups()
    assert int(reproduced) == verdicts.get("reproduced", 0) and int(undecided) == verdicts.get("undecided", 0)
    assert (0 if opposite == "none" else int(opposite)) == verdicts.get("opposite", 0)
    five = table("other_sites_and_alice_springs")
    five = five[five.model == "SYS"].set_index(five[five.model == "SYS"].array.astype(str)).skill_pct
    said = re.search(r"The combined system is (\d+)%, (\d+)% and (\d+)% below clear-sky persistence there, against "
                     r"(\d+)% and (\d+)% at Alice Springs", text)
    assert said, "the sentence about clear-sky persistence has changed"
    held = [five[array] for array in (*OTHER_SITES, "13", "19")]
    assert all(abs(float(a) - b) <= 0.5 for a, b in zip(said.groups(), held)), (said.groups(), held)
