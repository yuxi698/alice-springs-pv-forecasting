"""Command line.

    python -m pvnow prepare  --array 13 --csv 92-Site_DKA-M6_B-Phase.csv
    python -m pvnow train    --array 13 --years 2017 2018 2019
    python -m pvnow evaluate --array 13 --years 2017 2018 2019
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .cases import Fold
from .config import ARRAYS, LEAD_MINUTES, NETWORK_SEEDS, SCORED_LEADS
from .data import prepare
from .scores import headline, interval_score, mae, rmse
from .system import Year, blend, groups, intervals, recalibrate


def stored(runs, array, year, model, seed) -> Path:
    return Path(runs) / str(array) / str(year) / model / str(seed)


def train(args) -> None:
    """Trees with one seed and networks with five, for each test year. Finished fits are kept."""
    from .training import fit_network
    from .trees import fit_trees

    for year in args.years:
        fold = None
        jobs = [("trees", 11)] + [("network", seed) for seed in NETWORK_SEEDS]
        for model, seed in jobs:
            folder = stored(args.runs, args.array, year, model, seed)
            if (folder / "record.json").exists():
                continue
            fold = fold or Fold(args.array, year, args.data)
            folder.mkdir(parents=True, exist_ok=True)
            fit = fit_trees if model == "trees" else fit_network
            device = {} if args.device is None else {"device": args.device}
            val, test, record = fit(fold, seed, folder=folder, **device)
            np.save(folder / "val.npy", val)
            np.save(folder / "test.npy", test)
            measured, daytime = fold.targets(fold.test), fold.daytime(fold.test)
            record["test error W"] = 1000 * headline(test, measured, daytime)
            (folder / "record.json").write_text(json.dumps(record, indent=2))
            print(f"array {args.array}, {year}, {model} {seed}: {record}")


def evaluate_year(array, year, data, runs):
    """Errors of every step of the combined system, and its 90% intervals, for one test year."""
    fold = Fold(array, year, data)
    val_year, test_year = (Year(fold.time[o], fold.targets(o), fold.daytime(o))
                           for o in (fold.val, fold.test))
    load = lambda model, seed, part: np.load(stored(runs, array, year, model, seed) / f"{part}.npy")
    trees = {part: load("trees", 11, part).astype(float) for part in ("val", "test")}
    networks = {part: np.mean([load("network", s, part).astype(float) for s in NETWORK_SEEDS], axis=0)
                for part in ("val", "test")}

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

    state = fold.power_state
    val_state, test_state = (state.labels(fold.power_statistics[o]) for o in (fold.val, fold.test))
    rows = []
    for lead in range(len(LEAD_MINUTES)):
        v, t = val_year.daytime[:, lead], d[:, lead]
        for name, states in (("one width for all", ()),
                             ("width by weather state", (val_state[v], test_state[t]))):
            val_group, test_group = groups(system_val[v, lead], system[t, lead], *states)
            low, high = intervals(system[t, lead], test_group, system_val[v, lead], val_group,
                                  val_year.measured[v, lead])
            rows.append({"intervals": name,
                         "coverage %": 100 * ((m[t, lead] >= low) & (m[t, lead] <= high)).mean(),
                         "mean width W": 1000 * (high - low).mean(),
                         "score W": 1000 * interval_score(low, high, m[t, lead])})
    print(f"{year}: weight of the trees for 15, 30, 45, 60 minutes: {weight.round(2).tolist()}")
    return errors, pd.DataFrame(rows).groupby("intervals", sort=False).mean()


def evaluate(args) -> None:
    results = [evaluate_year(args.array, year, args.data, args.runs) for year in args.years]
    errors, interval_table = (sum(parts) / len(results) for parts in zip(*results))
    print(f"\nArray {args.array}, daytime errors in W, mean of the test years {args.years}")
    print(f"(MAE and RMSE without a time: mean of {[LEAD_MINUTES[k] for k in SCORED_LEADS]} minutes)")
    print(errors.round(1).to_string())
    print("\n90% prediction intervals of the combined system")
    print(interval_table.round(1).to_string())


def main() -> None:
    parser = argparse.ArgumentParser(prog="pvnow", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    steps = parser.add_subparsers(required=True, dest="step")
    for name, action in (("prepare", None), ("train", train), ("evaluate", evaluate)):
        step = steps.add_parser(name)
        step.add_argument("--array", type=int, choices=ARRAYS, required=True)
        step.add_argument("--data", default="data", help="folder for the prepared years")
        if name == "prepare":
            step.add_argument("--csv", required=True, help="the file downloaded from DKASC")
            step.add_argument("--first-year", type=int, default=2009)
            step.add_argument("--last-year", type=int, default=2023)
            step.set_defaults(
                action=lambda a: prepare(a.array, a.csv, a.data, a.first_year, a.last_year))
        else:
            step.add_argument("--years", type=int, nargs="+", default=[2017, 2018, 2019])
            step.add_argument("--runs", default="runs", help="folder for models and forecasts")
            step.set_defaults(action=action)
        if name == "train":
            step.add_argument("--device", help="cuda or cpu; by default the GPU")
    args = parser.parse_args()
    args.action(args)


if __name__ == "__main__":
    main()
