"""Command line.

    python -m pvnow prepare  --array 13 --csv 92-Site_DKA-M6_B-Phase.csv
    python -m pvnow train    --array 13 --years 2017 2018 2019
    python -m pvnow evaluate --array 13 --years 2017 2018 2019

    python -m pvnow train    --array 13 --models quantile_trees quantile_trees_irradiance
    python -m pvnow train    --array 13 --years 2016 --models all
    python -m pvnow outage   --array 13

    python -m pvnow convert  --array yulara_sd1 --source 7-Site_SD-PV2-DB-SD-1A.csv
    python -m pvnow prepare  --array yulara_sd1 --csv yulara_sd1.csv
    python -m pvnow train    --array yulara_sd1 --years 2022 2023
    python -m pvnow evaluate --array yulara_sd1 --years 2022 2023
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from . import __version__
from .cases import FINGERPRINT_VERSION, Fold
from .config import (ARRAYS, DAYLIGHT_GHI, FIT_VERSION, HISTORY, LEAD_MINUTES, NETWORK_SEEDS, POWER_SCALE,
                     QUANTILES, SCORED_LEADS, TRAINING_YEARS, array_key)
from .data import file_hash, prepare
from .sites import SOURCES, convert
from .scores import headline, interval_score, mae, rmse
from .system import Year, blend, groups, intervals, recalibrate, widen_quantiles

STARTING = dict(state_in_feature_attention=True, state_in_temporal_attention=True, latest=False)
MODELS = {      # name: kind of model, its settings, its seeds
    # the two parts of the combined system
    "trees": ("trees", dict(latest=True), (11,)),
    "network": ("network", dict(), NETWORK_SEEDS),
    # trees that forecast quantiles, for the prediction intervals
    "quantile_trees": ("quantiles", dict(irradiance_hour=False), (11,)),
    "quantile_trees_irradiance": ("quantiles", dict(irradiance_hour=True), (11,)),
    # models that differ in how they use the weather, for the logger outage of 2016
    "trees_power_history": ("trees", dict(latest=False), (11,)),
    "trees_weather_history": ("trees", dict(latest=False, weather_history=True), (11,)),
    "starting_network": ("network", STARTING, NETWORK_SEEDS),
    "starting_network_state_at_readout": ("network", dict(latest=False), NETWORK_SEEDS),
}
OUTAGE_PAIRS = (("trees_weather_history", "trees_power_history"),
                ("starting_network", "starting_network_state_at_readout"),
                ("network", "trees"))


def stored(runs, array, year, model, seed) -> Path:
    return Path(runs) / str(array) / str(year) / model / str(seed)


def finished(runs, array, year, model) -> bool:
    return all((stored(runs, array, year, model, seed) / "record.json").exists()
               for seed in MODELS[model][2])


def made_with(model, seed) -> dict:
    """What a fit depends on beside the data: the settings of its model and the shared settings.

    `fit version` stands for the code: the way inputs are built from the data and the way a model is
    fitted (see `FIT_VERSION`). The levels of the quantile trees belong to their settings, because
    their forecasts are told apart by position only.
    """
    kind, settings, _ = MODELS[model]
    described = {"model": model, "kind": kind, "settings": settings, "seed": seed,
                 "lead minutes": LEAD_MINUTES, "history": HISTORY, "training years": TRAINING_YEARS,
                 "power scale": POWER_SCALE, "daylight": DAYLIGHT_GHI, "fit version": FIT_VERSION}
    if kind == "quantiles":
        described["quantiles"] = QUANTILES
    return json.loads(json.dumps(described))        # as it comes back from a stored record


def keep(folder, fold: Fold, model, seed, val, test, record) -> dict:
    """Stores the forecasts of one fit together with what is needed to check them later.

    The record names the data (fingerprint of the cases and hash of the download), the settings,
    and the hash of every file of the fit: the two files of forecasts and the model itself. The
    version of the package is written down too but is not compared when the fit is read, so a
    release that changes no input and no setting leaves stored fits usable.
    """
    folder = Path(folder)
    np.save(folder / "val.npy", val)
    np.save(folder / "test.npy", test)
    record = dict(record)
    record["cases"] = fold.fingerprint
    record["fingerprint version"] = FINGERPRINT_VERSION
    record["made with"] = made_with(model, seed)
    record["download"] = fold.source
    record["package"] = __version__
    record["files"] = {path.name: file_hash(path) for path in sorted(folder.iterdir())
                       if path.name != "record.json"}
    (folder / "record.json").write_text(json.dumps(record, indent=2))
    return record


def checked(runs, fold: Fold, model, seed) -> tuple:
    """Folder and record of one fit, after checking that it was made for these cases and settings.

    Forecasts are matched to cases by position. A fit that was made for other data would be scored
    against the wrong moments without any error, so everything that cannot be checked is refused:
    a fit without a record, a record without the fingerprint of the data, the download, the
    settings or the hashes of its files (as written before version 1.2), a fingerprint of another
    version, another fingerprint, another download, other settings. Nothing is deleted; such a
    folder has to be left aside by naming another one with --runs, or its models trained again.

    The code itself is not hashed. A change to the way inputs are built or a model is fitted is
    detected only if `FIT_VERSION` was raised with it.
    """
    folder = stored(runs, fold.array, fold.year, model, seed)
    record = folder / "record.json"
    if not record.exists():
        raise ValueError(f"{folder} has no record, so its forecasts cannot be checked against the data")
    known = json.loads(record.read_text())
    missing = [key for key in ("cases", "download", "made with", "files") if key not in known]
    if missing:
        raise ValueError(f"{folder} was stored without {', '.join(missing)} (before version 1.2?), so its "
                         "forecasts cannot be checked against the data: train again in another "
                         "folder (--runs)")
    if known.get("fingerprint version") != FINGERPRINT_VERSION:
        raise ValueError(f"{folder} names its data by another version of the fingerprint, so its forecasts "
                         "cannot be checked against the data: train again in another folder (--runs)")
    if known["cases"] != fold.fingerprint:
        raise ValueError(f"{folder} holds forecasts for other data: train again, or name another "
                         "folder with --runs")
    if known["download"] != fold.source:
        raise ValueError(f"{folder} holds forecasts made from another download of the data: train "
                         "again, or name another folder with --runs")
    if known["made with"] != made_with(model, seed):
        raise ValueError(f"{folder} holds forecasts made with other settings: train again, or name "
                         "another folder with --runs")
    return folder, known


def unchanged(folder, known, name) -> Path:
    """Path of one file of a fit, after checking that it is the file that was stored."""
    path = Path(folder) / name
    if not path.exists() or known["files"].get(name) != file_hash(path):
        raise ValueError(f"{path} is not the file that was stored with this fit")
    return path


def load(runs, fold: Fold, model, seed, part) -> np.ndarray:
    """Stored forecasts of one fit for the validation or the test year, checked (see `checked`).

    The file must be the one that was stored, hold exactly one row per case and one column per
    lead time (and, for quantile trees, one layer per level), and contain no missing value.
    """
    folder, known = checked(runs, fold, model, seed)
    forecast = np.load(unchanged(folder, known, f"{part}.npy")).astype(float)
    cases = fold.val if part == "val" else fold.test
    layers = (len(QUANTILES),) if MODELS[model][0] == "quantiles" else ()
    expected = (len(cases), len(LEAD_MINUTES)) + layers
    if forecast.shape != expected or not np.isfinite(forecast).all():
        raise ValueError(f"{folder}: {part}.npy does not hold one complete forecast for each case "
                         f"(its shape is {forecast.shape}, not {expected})")
    return forecast


def train(args) -> None:
    """Fits every model that was asked for, for each test year. Finished fits are kept."""
    from .training import fit_network
    from .trees import fit_quantile_trees, fit_trees

    fit = {"trees": fit_trees, "network": fit_network, "quantiles": fit_quantile_trees}
    models = list(MODELS) if "all" in args.models else args.models
    for year in args.years:
        fold = Fold(args.array, year, args.data)
        for model in models:
            kind, settings, seeds = MODELS[model]
            for seed in seeds:
                folder = stored(args.runs, args.array, year, model, seed)
                if (folder / "record.json").exists():
                    for part in ("val", "test"):                    # refuses a fit for other data
                        load(args.runs, fold, model, seed, part)
                    continue
                folder.mkdir(parents=True, exist_ok=True)
                device = {} if args.device is None else {"device": args.device}
                val, test, record = fit[kind](fold, seed, folder=folder, **settings, **device)
                scored = fold.scored(fold.test)
                measured, daytime = fold.targets(fold.test)[scored], fold.daytime(fold.test)[scored]
                point = (test[..., 2] if kind == "quantiles" else test)[scored]     # the median
                record["test error W"] = 1000 * headline(point, measured, daytime)
                record = keep(folder, fold, model, seed, val, test, record)
                shown = {key: value for key, value in record.items() if key not in ("files", "made with")}
                print(f"array {args.array}, {year}, {model} {seed}: {shown}")


def interval_table(fold: Fold, val_year: Year, test_year: Year, forecasts, runs, scored):
    """90% intervals made in several ways, each with its coverage, width and score.

    `forecasts` maps a name to the validation and the test forecasts of one point forecast. Around
    each of them: one width for all cases, a width for each level of the forecast, or a width for
    each level and each weather state, where the state comes from the irradiance sensor or from the
    array's own power. From the quantile trees, if they have been trained: as trained, widened by
    one margin, or by one margin per state from power.

    The margins come from the daytime cases of the validation year and the intervals are scored on
    daytime targets. Whether a target counts as daytime is known only afterwards, so this is a rule
    for scoring. A system in use would need a rule known beforehand, such as the height of the sun.
    Every row is the mean of the four lead times.

    The coverage is also given for the three kinds of hour that the irradiance sensor tells apart,
    because a good average can hide hours in which the intervals fail.

    `scored` says which validation and test cases count (see `Fold.scored`); the two years hold
    those cases only.
    """
    m, d = test_year.measured, test_year.daytime
    sensor, power = fold.irradiance_state, fold.power_state
    cases = (fold.val[scored["val"]], fold.test[scored["test"]])
    state = {"irradiance": [sensor.labels(fold.irradiance_statistics[o]) for o in cases],
             "power": [power.labels(fold.power_statistics[o]) for o in cases]}
    quantile_models = {"quantile trees": "quantile_trees",
                       "quantile trees with last-hour irradiance": "quantile_trees_irradiance"}
    quantiles = {label: [load(runs, fold, model, 11, part)[scored[part]] for part in ("val", "test")]
                 for label, model in quantile_models.items()
                 if finished(runs, fold.array, fold.year, model)}
    rows = []

    def add(name, lead, low, high):
        t = d[:, lead]
        inside = (m[t, lead] >= low) & (m[t, lead] <= high)
        row = {"intervals": name, "coverage %": 100 * inside.mean()}
        for kind, number in sensor.kinds.items():
            row[f"{kind} %"] = 100 * inside[state["irradiance"][1][t] == number].mean()
        row["mean width W"] = 1000 * (high - low).mean()
        row["score W"] = 1000 * interval_score(low, high, m[t, lead])
        rows.append(row)

    for lead in range(len(LEAD_MINUTES)):
        v, t = val_year.daytime[:, lead], d[:, lead]
        measured = val_year.measured[v, lead]
        ways = {"one width": (),
                "by level": (np.zeros(v.sum(), int), np.zeros(t.sum(), int)),
                "by level and state from irradiance": (state["irradiance"][0][v], state["irradiance"][1][t]),
                "by level and state from power": (state["power"][0][v], state["power"][1][t])}
        for forecast, (val, test) in forecasts.items():
            for way, states in ways.items():
                val_group, test_group = groups(val[v, lead], test[t, lead], *states)
                add(f"{forecast}, {way}", lead, *intervals(test[t, lead], test_group, val[v, lead],
                                                          val_group, measured))
        for label, (val, test) in quantiles.items():
            ends = lambda forecast, rows_: (forecast[rows_, lead, 0], forecast[rows_, lead, -1])
            add(f"{label}, as trained", lead, *ends(test, t))
            for name, val_group, test_group in (
                    ("corrected once", np.zeros(v.sum(), int), np.zeros(t.sum(), int)),
                    ("corrected per state from power", state["power"][0][v], state["power"][1][t])):
                add(f"{label}, {name}", lead, *widen_quantiles(*ends(test, t), test_group,
                                                               *ends(val, v), val_group, measured))
    return pd.DataFrame(rows).groupby("intervals", sort=False).mean()


def evaluate_year(array, year, data, runs):
    """Errors of every step of the combined system, and its 90% intervals, for one test year."""
    fold = Fold(array, year, data)
    scored = {"val": fold.scored(fold.val), "test": fold.scored(fold.test)}
    if not scored["test"].all():
        print(f"{year}: {int((~scored['test']).sum())} of {len(fold.test)} test cases are not scored, "
              "because one of their targets holds a filled record")
    val_year, test_year = (Year(fold.time[o], fold.targets(o), fold.daytime(o))
                           for o in (fold.val[scored["val"]], fold.test[scored["test"]]))
    trees = {part: load(runs, fold, "trees", 11, part)[scored[part]] for part in ("val", "test")}
    networks = {part: np.mean([load(runs, fold, "network", s, part) for s in NETWORK_SEEDS],
                              axis=0)[scored[part]] for part in ("val", "test")}

    trees_new = recalibrate(trees["test"], test_year, trees["val"], val_year)
    networks_new = recalibrate(networks["test"], test_year, networks["val"], val_year)
    system, system_val, weight = blend(trees_new[0], networks_new[0],
                                       trees_new[1], networks_new[1], val_year)

    forecasts = {"trees": trees["test"], "trees, recalibrated": trees_new[0],
                 "networks": networks["test"], "networks, recalibrated": networks_new[0],
                 "combined system": system}
    m, d = test_year.measured, test_year.daytime
    errors = pd.DataFrame({name: {**{f"MAE {minutes} min": 1000 * mae(f[:, k], m[:, k], d[:, k])
                                     for k, minutes in enumerate(LEAD_MINUTES)},
                                  "MAE": 1000 * headline(f, m, d), "RMSE": 1000 * rmse(f, m, d)}
                           for name, f in forecasts.items()}).T
    print(f"{year}: weight of the trees for 15, 30, 45, 60 minutes: {weight.round(2).tolist()}")
    point_forecasts = {"trees": (trees["val"], trees["test"]), "combined system": (system_val, system)}
    return errors, interval_table(fold, val_year, test_year, point_forecasts, runs, scored)


def evaluate(args) -> None:
    results = [evaluate_year(args.array, year, args.data, args.runs) for year in args.years]
    errors, interval_rows = (sum(parts) / len(results) for parts in zip(*results))
    print(f"\nArray {args.array}, daytime errors in W, mean of the test years {args.years}")
    if ARRAYS[args.array].other_site:
        print(f"(an array at another site: W on a rating of {POWER_SCALE} kW, so {10 * POWER_SCALE:g} W "
              "are 1% of its rating)")
    print(f"(MAE and RMSE without a time: mean of {[LEAD_MINUTES[k] for k in SCORED_LEADS]} minutes)")
    print(errors.round(1).to_string())
    print(f"\n90% prediction intervals, mean of {list(LEAD_MINUTES)} minutes; the three middle columns give "
          "the coverage in hours that the irradiance sensor calls overcast, variable or clear")
    print(interval_rows.round(1).to_string())


def outage(args) -> None:
    """The trained models of 2016 during the logger outage, against the days before and after."""
    from . import faults
    from .training import stored_network
    from .trees import stored_trees

    if ARRAYS[args.array].other_site:
        raise SystemExit("the logger outage of 2016 happened at Alice Springs: use --array 13 or 19")
    fold = Fold(args.array, faults.YEAR, args.data)
    faulty = faults.weather_reads_zero(fold)
    origins, inside = faults.outage_origins(fold, faulty)
    origins = origins[inside]
    zeroed, written = faults.zeroed_records(fold)
    unwritten = faults.reads_unwritten_zeros(fold, origins)
    reference = faults.reference_cases(fold)
    clear = faults.clear_sky_irradiance(fold.time)
    day = {"outage": faults.daytime(origins, clear), "reference": faults.daytime(reference, clear)}
    time = {"outage": fold.time[origins], "reference": fold.time[reference]}
    in_reference = np.isin(fold.test, reference)

    errors = {}
    for model, (kind, settings, seeds) in MODELS.items():
        if kind == "quantiles" or not finished(args.runs, args.array, faults.YEAR, model):
            continue
        folders = [stored(args.runs, args.array, faults.YEAR, model, seed) for seed in seeds]
        normal = [load(args.runs, fold, model, seed, "test")[in_reference] for seed in seeds]
        for seed in seeds:                              # the models themselves are read below
            folder, known = checked(args.runs, fold, model, seed)
            for name in known["files"]:
                unchanged(folder, known, name)
        if kind == "trees":
            inputs = faulty.tree_inputs(origins, **settings)
            during = [stored_trees(folder, inputs) for folder in folders]
        else:
            during = [stored_network(folder, faulty, origins, **settings) for folder in folders]
        errors[model] = {"outage": faults.absolute_errors(during, fold.targets(origins)),
                         "reference": faults.absolute_errors(normal, fold.targets(reference))}
    if not errors:
        raise SystemExit(f"no finished model for {faults.YEAR}: run `train --years {faults.YEAR}` first")

    days = {period: time[period][day[period][:, 0]].normalize().nunique() for period in time}
    print(f"Array {args.array}, logger outage of 2016: {int(day['outage'][:, 0].sum())} forecasts on "
          f"{days['outage']} days; reference: {int(day['reference'][:, 0].sum())} forecasts on "
          f"{days['reference']} days before and after")
    print(f"The weather is set to zero in {int(zeroed.sum())} five-minute records. The logger wrote three "
          f"zeros in {int(written.sum())} of them; the other {int((zeroed & ~written).sum())} lack a weather "
          f"reading for another reason. {int(unwritten.sum())} of the {len(origins)} forecasts read one of "
          "those.")
    names = [f"MAE {minutes} min" for minutes in LEAD_MINUTES] + ["MAE"]
    table = pd.concat({period: pd.DataFrame({model: faults.mean_errors(e[period], day[period])
                                             for model, e in errors.items()}, index=names).T
                       for period in ("outage", "reference")}, axis=1)
    ratio = table["outage", "MAE"] / table["reference", "MAE"]
    table = table.round(1)
    table["ratio"] = ratio.round(2)
    print("\nDaytime errors in W while the weather sensors read zero, and on normal days")
    print(table.to_string())
    print("\nChange in MAE in W, first model minus second, with 95% intervals from drawing whole days")
    for a, b in OUTAGE_PAIRS:
        if a in errors and b in errors:
            parts = []
            for period in ("outage", "reference"):
                estimate, low, high = faults.change(errors[a][period], errors[b][period],
                                                    time[period], day[period])
                parts.append(f"{period} {estimate:+.1f} [{low:.1f}, {high:.1f}]")
            print(f"  {a} - {b}: " + "; ".join(parts))
    if unwritten.any():
        rest = ~unwritten
        print(f"\nThe same without the {int(unwritten.sum())} forecasts that read a record the logger "
              "had not written as zeros")
        for model, e in errors.items():
            print(f"  {model}: MAE {faults.mean_errors(e['outage'][rest], day['outage'][rest])[-1]:.1f}")
        for a, b in OUTAGE_PAIRS:
            if a in errors and b in errors:
                estimate, low, high = faults.change(errors[a]["outage"][rest], errors[b]["outage"][rest],
                                                    time["outage"][rest], day["outage"][rest])
                print(f"  {a} - {b}: outage {estimate:+.1f} [{low:.1f}, {high:.1f}]")


def main() -> None:
    parser = argparse.ArgumentParser(prog="pvnow", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    steps = parser.add_subparsers(required=True, dest="step")
    step = steps.add_parser("convert", help="an array at another site: write its file for `prepare`")
    step.add_argument("--array", choices=SOURCES, required=True)
    step.add_argument("--source", required=True, help="the file from the DKA Solar Centre (Yulara), or the "
                      "folder with the daily files of PVDAQ system 10 (Golden)")
    step.add_argument("--out", default=".", help="folder for <array>.csv and <array>_filled.npz")
    step.set_defaults(action=lambda a: convert(a.array, a.source, a.out))
    actions = (("prepare", None), ("train", train), ("evaluate", evaluate), ("outage", outage))
    for name, action in actions:
        step = steps.add_parser(name)
        step.add_argument("--array", type=array_key, choices=ARRAYS, required=True)
        step.add_argument("--data", default="data", help="folder for the prepared years")
        if name == "prepare":
            step.add_argument("--csv", required=True, help="the file downloaded from DKASC, or the one "
                              "written by `convert`")
            step.add_argument("--first-year", type=int, help="by default the first year used for the array")
            step.add_argument("--last-year", type=int, help="by default the last year used for the array")
            step.set_defaults(
                action=lambda a: prepare(a.array, a.csv, a.data, a.first_year, a.last_year))
        else:
            step.add_argument("--runs", default="runs", help="folder for models and forecasts")
            step.set_defaults(action=action)
        if name in ("train", "evaluate"):
            step.add_argument("--years", type=int, nargs="+", default=[2017, 2018, 2019])
        if name == "train":
            step.add_argument("--models", nargs="+", default=["trees", "network"],
                              choices=[*MODELS, "all"], help="by default the combined system")
            step.add_argument("--device", help="cuda or cpu; by default the GPU")
    args = parser.parse_args()
    args.action(args)


if __name__ == "__main__":
    main()
